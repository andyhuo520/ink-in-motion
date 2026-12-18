"""Extract a contact interval from a local film. Inspect each frame in playback order.
Usage: python3 material_review.py film.mp4 new_directory 3.8 5.2
Times are seconds from the first video frame. The interval is [start, end).
"""
import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def review(movie, output, start, end):
    if not all(t.is_finite() for t in (start, end)) or not 0 <= start < end:
        raise ValueError('请按时间顺序填写非负的起止秒数')
    if output.exists():
        raise ValueError('请使用新目录')
    movie = movie.resolve(strict=True)
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_frames',
        '-show_entries', 'frame=best_effort_timestamp_time,pkt_duration_time,duration_time',
        '-of', 'json', str(movie)]))
    frames = info.get('frames', [])
    if not frames:
        raise ValueError('没有可读取的视频帧')
    pts = [Decimal(f['best_effort_timestamp_time']) for f in frames]
    times = [t - pts[0] for t in pts]
    duration = frames[-1].get('duration_time') or frames[-1].get('pkt_duration_time')
    if duration and end > times[-1] + Decimal(duration) + Decimal('0.000002'):
        raise ValueError('结束时间超出视频长度')
    ids = [i for i, t in enumerate(times) if start <= t < end]
    if not ids or ids[-1] - ids[0] + 1 != len(ids):
        raise ValueError('区间无画面或时间戳不连续，请检查原片')
    with TemporaryDirectory() as tmp:
        # Use source frame numbers, never resample at an assumed frame rate.
        subprocess.run([
            'ffmpeg', '-v', 'error', '-nostdin', '-xerror', '-i', str(movie),
            '-map', '0:v:0', '-an', '-vf', f"select='between(n,{ids[0]},{ids[-1]})'",
            '-fps_mode', 'passthrough', '-frames:v', str(len(ids)), '-q:v', '2',
            '-start_number', str(ids[0]), str(Path(tmp) / 'f%06d.jpg')], check=True)
        paths = [Path(tmp) / f'f{i:06}.jpg' for i in ids]
        if not all(p.is_file() for p in paths):
            raise ValueError('有帧未能解码，请检查源文件')
        output.mkdir(parents=True, exist_ok=False)
        with (output / 'frames.csv').open('w', newline='', encoding='utf-8') as fp:
            table = csv.writer(fp)
            table.writerow(['frame_0based', 'seconds', 'sheet', 'row', 'column', 'image'])
            for k, (i, img) in enumerate(zip(ids, paths)):
                sheet = f'sheet-{k//12+1:03}.jpg'
                table.writerow([i, times[i], sheet, (k%12)//4+1, k%4+1, img.name])
                if k % 12 == 0:
                    count = min(12, len(ids)-k)
                    subprocess.run([
                        'ffmpeg', '-nostdin', '-v', 'error', '-start_number', str(i),
                        '-i', str(Path(tmp) / 'f%06d.jpg'), '-vf',
                        f'trim=end_frame={count},scale=320:-2,tile=4x{(count+3)//4}:nb_frames={count}:padding=2',
                        '-frames:v', '1', '-q:v', '2', '-update', '1', str(output / sheet)], check=True)
        for img in paths:
            (output / img.name).write_bytes(img.read_bytes())
    print(f'已提取 {len(ids)} 帧，源帧 {ids[0]}–{ids[-1]}。按行看 sheet，再按 frames.csv 核对原帧和秒数。')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movie', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('start')
    parser.add_argument('end')
    args = parser.parse_args()
    try:
        review(args.movie, args.output, Decimal(args.start), Decimal(args.end))
    except (OSError, ValueError, KeyError, InvalidOperation, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
