"""Build a manual generation pack offline. No account, API or third-party libraries.

Example plan.json (UTF-8, zero-based frame indexes, optional anchors)
{"title":"墨虾","seconds":6,"frames":["纸上的虾","水中的虾"],
 "shots":[{"seconds":6,"first":0,"last":1,"prompt":"虾须触水，微距跟随，水滴声"}],
 "ending":"最后两秒留白，不加字"}
"""
import argparse
import json
from pathlib import Path

def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('请补全标题、提示词或片尾说明')
    return value.strip()

def build(plan):
    title = text(plan['title'])
    ratio = text(plan.get('ratio', '16:9'))
    frames = plan.get('frames', [])
    shots = plan.get('shots', [])
    if not isinstance(frames, list) or not isinstance(shots, list) or not (frames or shots):
        raise ValueError('至少提供一张底图提示词或一个镜头')
    files = {f'k{i}.txt': text(frame) for i, frame in enumerate(frames)}
    readme = [f'# {title}', '', f'画幅 {ratio}。底图按 K 编号准备，有可用图片时直接复用。']
    if frames:
        readme += ['', ' · '.join(f'[K{i}](k{i}.txt)' for i in range(len(frames)))]
    if 'reuse_tail' in plan and not shots:
        raise ValueError('复用片尾需要提供新增镜头')
    if shots:
        tier = plan.get('tier', 'standard')
        if tier not in ('standard', 'premium'):
            raise ValueError('tier 请选择 standard 或 premium')
        model = text(plan.get('model', 'kling-4.5-preview' if tier == 'premium' else 'happywan'))
        if model.lower() in ('kling-4.5-preview', 'kling 4.5 preview', 'kling 4.5', '可灵 4.5', 'kling', 'premium'):
            model = 'kling-4.5-preview'
        elif model.lower() == 'happywan':
            model = 'happywan'
        if tier == 'premium' and model != 'kling-4.5-preview':
            raise ValueError('精品版与指定模型冲突，请明确保留哪一项')
        resolution = text(plan.get('resolution', '1080p' if model=='kling-4.5-preview' else '720p')).lower()
        if model=='kling-4.5-preview' and resolution=='720p':
            raise ValueError('可灵 4.5 Preview 不支持 720p，请先确认模型和分辨率')
        plan = dict(plan, model=model, resolution=resolution)
        display = {'happywan':'HappyWan', 'kling-4.5-preview':'可灵 4.5 Preview'}.get(model,model)
        readme += ['', f'视频选 {display} {resolution}，逐段复制 V 文件内容，按表配图。平台只支持首帧时可用上一段末帧续拍。选用文生视频时直接使用镜头描述。', '',
                   '| 秒 | 视频提示词 | 首帧 | 尾帧 |', '|---|---|---|---|']
        start = 0
        for i, shot in enumerate(shots):
            duration = shot['seconds']
            if type(duration) is not int or duration < 1:
                raise ValueError('每段需要正整数秒')
            def anchor(key):
                index = shot.get(key)
                if index is None:
                    return '—'
                if type(index) is not int or not 0 <= index < len(frames):
                    raise ValueError('首尾帧编号超出底图范围')
                return f'K{index}'
            files[f'v{i}.txt'] = text(shot['prompt'])
            readme.append(f"| {start}–{start+duration} | [V{i}](v{i}.txt) | {anchor('first')} | {anchor('last')} |")
            start += duration
        seconds = plan.get('seconds', 45)
        if 'reuse_tail' in plan:
            tail = plan['reuse_tail']
            if not isinstance(tail, dict):
                raise ValueError('reuse_tail 应指定片源、帧率、起帧和帧数')
            source = text(tail['source'])
            fps, first, count = tail['fps'], tail['start'], tail['frames']
            if (any(type(x) is not int for x in (fps, first, count, seconds))
                    or fps < 1 or first < 0 or count < 1 or not 0 < count < seconds * fps):
                raise ValueError('请检查原片起帧、保留帧数、整数帧率及成片秒数')
            target = seconds * fps - count
            readme += ['', f'上表按生成时间排列，共 {start} 秒。保留的片尾无需生成。', '',
                       '## 合片', '', text(plan['ending']), '',
                       f'按 {fps} fps 将新镜头剪至 {target} 帧，再接入「{source}」的第 '
                       f'{first}–{first + count - 1} 帧（从 0 计，含首尾，共 {count} 帧）。'
                       f'检查交界动作与原声。成片 {seconds} 秒，共 {seconds * fps} 帧。']
        else:
            if start != seconds:
                raise ValueError('各段合计须等于成片秒数，片尾已包含在内')
            readme += ['', '## 合片', '', text(plan['ending']), '',
                       '按表拼接，先核对动作方向和声音，再去掉接缝处的重复帧。片尾留在最后一段内。默认导出 24 fps、H.264 MP4，有声时使用 AAC。']
    files['README.md'] = '\n'.join(readme)
    files['plan.json'] = json.dumps(plan, ensure_ascii=False, indent=2)
    return files

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        files = build(json.loads(args.plan.read_text(encoding='utf-8')))
        args.output.mkdir(parents=True, exist_ok=False)
        for name, data in files.items():
            (args.output/name).write_text(data+'\n', encoding='utf-8')
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        parser.error(str(exc))
