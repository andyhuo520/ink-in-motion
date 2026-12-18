"""Single vertical ink title on a clean CFR master, with font-specific pen paths."""
import argparse
import json
import math
import subprocess as sp
from fractions import Fraction
from pathlib import Path
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw
from finish import word, probe

BANK = Path(__file__).resolve().parents[1] / 'assets/ink/xingkai.json'
FF = ['ffmpeg', '-v', 'error', '-nostdin', '-n']


def arrival(mask, strokes):
    """Map each ink pixel to the first brush pass near it, or the nearest pass."""
    w, h = mask.size
    lines = [np.asarray(p, dtype=float) for p in strokes]
    if not lines or any(p.ndim != 2 or p.shape[1] != 2 or len(p) < 2
                        or not np.isfinite(p).all() or p.min() < 0 or p.max() > 100 for p in lines):
        raise SystemExit('笔路须为 0–100 范围的坐标对，每笔至少两点')
    lines = [p * [(w-1)/100, (h-1)/100] for p in lines]
    y, x = np.nonzero(np.asarray(mask))
    best = np.full(x.shape, np.inf)
    times = np.zeros_like(best)
    clock = 0.
    for line in lines:
        begin = clock
        for (a,b),(c,d) in zip(line, line[1:]):
            length = math.hypot(c-a, d-b)
            if not length:
                continue
            k = np.clip(((x-a)*(c-a)+(y-b)*(d-b))/length**2, 0, 1)
            gap = np.hypot(x-a-k*(c-a), y-b-k*(d-b))
            use = (gap < best) & (best > max(w,h)*.045)
            times[use] = clock + k[use]*length + .25*gap[use]
            best[use] = gap[use]
            clock += length
        if clock == begin:
            raise SystemExit('笔路不能是单点')
        clock += max(w,h)*.08
    out = np.zeros((h,w))
    out[y,x] = times / max(1, times.max())
    return out


def grid(masks):
    pic = Image.new('RGB', (240*len(masks),240), 'white')
    pen = ImageDraw.Draw(pic)
    for j,m in enumerate(masks):
        x = j*240+10
        pic.paste('black',(x,10,x+220,230),m.resize((220,220)))
        for i in range(11):
            pen.line((x+22*i,10,x+22*i,230),'#8cc3d0')
            pen.line((x,10+22*i,x+220,10+22*i),'#8cc3d0')
    return pic


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--title', required=True)
    p.add_argument('--font', default='Xingkai SC')
    p.add_argument('--start', type=float, help='first stroke in seconds')
    p.add_argument('--write', type=float, default=1.36, help='total writing time')
    p.add_argument('--x', type=float, default=.89)
    p.add_argument('--y', type=float, default=.324)
    p.add_argument('--size', type=float, default=.114)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--grid', action='store_true')
    mode.add_argument('--preview', action='store_true')
    pen = p.add_mutually_exclusive_group()
    pen.add_argument('--by-character', action='store_true')
    pen.add_argument('--paths', type=Path)
    a = p.parse_args()
    n = len(a.title)
    if a.output.exists() or a.output.is_symlink():
        p.error('请使用新路径')
    if not 1 <= n <= 8 or any(ch.isspace() for ch in a.title):
        p.error('单列短题限 1–8 字，不含空格')
    if a.output.suffix.lower() != ('.png' if a.grid or a.preview else '.mp4'):
        p.error('预览和笔路网格输出 PNG，成片输出 MP4')
    if a.grid:
        grid([word(ch,a.font,300,True) for ch in a.title]).save(a.output)
        return
    v = probe(a.source)
    w,h = v['width'],v['height']
    rate = Fraction(v['r_frame_rate'])
    if (rate <= 0 or rate != Fraction(v['avg_frame_rate']) or 'nb_frames' not in v
            or any(s.get('rotation',0) for s in v.get('side_data_list',[]))):
        p.error('请先校正方向并提供恒定帧率母片')
    fps = float(rate)
    total = int(v['nb_frames'])
    if a.start is None or not (0 <= a.start and .16*n <= a.write and
                               a.start+a.write+1 <= total/fps):
        p.error('请在动作后设置 --start，留出书写时间和至少一秒定题')
    if not (.04 <= a.size <= .2 and 0 < a.x < 1 and 0 < a.y < 1):
        p.error('请按留白调整字号或中心位置')
    paths = {}
    if not a.by_character:
        if a.font == 'Xingkai SC' and BANK.is_file():
            paths.update(json.loads(BANK.read_text()))
        if a.paths:
            paths.update(json.loads(a.paths.read_text()))
        missing = set(a.title)-paths.keys()
        if missing:
            p.error('需先用 --grid 看字形，再用 --paths 补笔路 '+''.join(sorted(missing)))
    size = min(w,h)*a.size
    pieces = []
    for j,ch in enumerate(a.title):
        mask = word(ch,a.font,size,True)
        x = round(w*a.x-mask.width/2)
        y = round(h*a.y+(j-(n-1)/2)*1.1*size-mask.height/2)
        if min(x,y) < 0 or x+mask.width > w or y+mask.height > h:
            p.error('题字越界，请调整留白')
        t = 0 if a.by_character else arrival(mask,paths[ch])*.91
        ink = np.asarray(mask)*.96
        pieces.append((x,y,ink,t))
    left = min(k[0] for k in pieces)//2*2
    top = min(k[1] for k in pieces)//2*2
    right = max(x+m.shape[1] for x,y,m,t in pieces)
    bottom = max(y+m.shape[0] for x,y,m,t in pieces)
    plane = np.zeros((bottom-top,right-left,4),dtype=np.uint8)
    plane[:,:,:3] = (24,22,20)

    def draw(seconds):
        u = (seconds-a.start)*n/a.write
        for i,(x,y,alpha,passed) in enumerate(pieces):
            yy,xx = y-top,x-left
            amount = np.clip((u-i-passed)* (2 if a.by_character else 12),0,1)
            plane[yy:yy+alpha.shape[0],xx:xx+alpha.shape[1],3] = alpha*amount
        return Image.fromarray(plane)

    if a.preview:
        cmd = FF+['-ss',str((total-1.5)/fps),'-i',str(a.source),'-frames:v','1',
                  '-c:v','png','-f','image2pipe','-']
        frame = Image.open(BytesIO(sp.check_output(cmd))).convert('RGBA')
        frame.alpha_composite(draw(total/fps),(left,top))
        frame.convert('RGB').save(a.output)
        return
    first = math.floor(a.start*fps)
    graph = (f'[1:v]setpts=PTS-STARTPTS+{first}[t];'
             f'[0:v][t]overlay={left}:{top}:eof_action=repeat:enable=gte(n\\,{first})[v]')
    cmd = FF+['-i',str(a.source),'-f','rawvideo','-pix_fmt','rgba','-video_size',
              f'{right-left}x{bottom-top}','-framerate',str(rate),'-i','pipe:0',
              '-filter_complex',graph,'-map','[v]','-map','0:a?','-c:a','copy',
              '-c:v','libx264','-crf','15','-preset','veryfast','-threads','6',
              '-pix_fmt','yuv420p','-movflags','+faststart',str(a.output)]
    with sp.Popen(cmd,stdin=sp.PIPE) as process:
        for i in range(first,math.ceil((a.start+a.write)*fps)+2):
            process.stdin.write(draw(i/fps).tobytes())
        process.stdin.close()
        if process.wait():
            raise SystemExit('排字失败，检查输出路径与输入流')
    got = probe(a.output)
    if got['nb_frames'] != v['nb_frames'] or abs(float(got['duration'])-float(v['duration'])) > .006:
        raise SystemExit('帧数或时长改变，请检查输出')


if __name__ == '__main__':
    main()
