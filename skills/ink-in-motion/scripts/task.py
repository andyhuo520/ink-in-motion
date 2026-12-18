"""One Renoise job. Default: local plan only. --quote: read only. --run: real generation."""
import argparse, hashlib, json, subprocess as sp, time, uuid
from pathlib import Path

MODELS={'happywan':'happywan','premium':'kling-4.5-preview','wan':'wan3.0-video','magi':'magi-2','mj':'mj-v8.2','gpt':'gpt-image-2.6-sunburst','kling':'kling-4.5-preview'}
def api(*args):
    r=sp.run(['renoise',*args,'--json'],capture_output=True,text=True,timeout=240)
    if r.returncode:
        raise SystemExit(f'renoise {args[0]} {args[1] if args[0]=="task" else ""} 失败，先查登录、网络和任务历史。')
    return json.loads(r.stdout)

def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()

def save(file,data):
    tmp=file.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    tmp.replace(file)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=MODELS,nargs='?',default='happywan',help='default: happywan 720p. premium: Kling 4.5 Preview 1080p')
    p.add_argument('directory',type=Path)
    p.add_argument('prompt',type=Path)
    p.add_argument('--ref',action='append',default=[],type=Path)
    p.add_argument('--style',action='append',default=[],type=Path)
    p.add_argument('--first',type=Path)
    p.add_argument('--last',type=Path)
    p.add_argument('--seconds',type=int)
    p.add_argument('--ratio',default='16:9')
    p.add_argument('--resolution',choices=['720p','1080p'],help='video only, 720p by default, 1080p for premium')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--quote',action='store_true')
    mode.add_argument('--run',action='store_true')
    a=p.parse_args()
    video=a.kind in ('happywan','premium','wan','kling','magi')
    model=MODELS[a.kind]
    if not a.prompt.read_text().strip(): p.error('空提示词')
    if not video and a.resolution: p.error('--resolution 仅适用于视频')
    res=a.resolution or ('1080p' if a.kind=='premium' else '720p')
    if a.kind in ('premium','kling','magi') and res=='720p':
        p.error('此适配器的该模型不支持 720p，请选 happywan 或经用户同意后显式传 --resolution 1080p')
    cost=['--resolution',res if video else '2k']
    mats=[]
    if a.kind=='magi':
        if a.seconds not in range(4,31) or a.first or a.last or a.style or len(a.ref)>10:
            p.error('MAGI-2 需 4–30 整秒，使用至多 10 张 --ref 图片，不接受首尾帧或风格参数')
        if a.ratio not in ('16:9','21:9','4:3','1:1','3:4','9:16'):
            p.error('MAGI-2 不支持此画幅')
        import re
        prompt=a.prompt.read_text()
        tokens=set(re.findall(r'\{ref(\d+)\}',prompt))
        if tokens!={str(i+1) for i in range(len(a.ref))} or len(prompt)>15000:
            p.error('提示词至多 15000 字符，用 {ref1}、{ref2} 等按顺序说明每张参考图的用途')
        cost+=['--duration',str(a.seconds)]
        opts=['--type','video','--ratio',a.ratio]
        mats=[(path,f'reference_image:{i}') for i,path in enumerate(a.ref)]
    elif video:
        limits={'happywan':range(2,46), 'wan':range(2,31)}.get(a.kind,range(3,46))
        if a.kind=='happywan' and len(a.prompt.read_text().strip())>20000:
            p.error('HappyWan 提示词不能超过 20000 字符')
        if a.seconds not in limits or a.ref or a.style or (a.last and not a.first):
            p.error(f'{model} 需 {limits.start}–{limits.stop-1} 整秒。此脚本支持文生视频或 --first 搭配可选 --last，不接普通图片参考')
        if a.first: mats.append((a.first,'first_frame'))
        if a.last: mats.append((a.last,'last_frame'))
        cost+=['--duration',str(a.seconds)]
        opts=[] if a.first else ['--ratio',a.ratio]
    else:
        if a.first or a.last or a.seconds is not None or (a.style and a.kind!='mj'): p.error('图片参数错误')
        if len(a.ref)+len(a.style)>(4 if a.kind=='mj' else 16): p.error('超出参考数量')
        opts=['--type','image','--ratio',a.ratio]
        for refs,role in [(a.ref,'reference_image'),(a.style,'style_reference')]:
            mats.extend((path,f'{role}:{i}') for i,path in enumerate(refs))
    plan={'model':model,'flags':cost+opts,'prompt':digest(a.prompt),'materials':[(role,digest(path)) for path,role in mats]}
    if not a.run:
        if a.quote:
            result=api('task','cost',model,*cost)
            print(json.dumps({k:result.get(k) for k in ['estimatedCredit','sufficient']}))
        else: print(json.dumps(plan))
        return
    directory=a.directory
    directory.mkdir(parents=True,exist_ok=True)
    file=directory/'job.json'
    signature=hashlib.sha256(json.dumps(plan).encode()).hexdigest()
    if not file.exists():
        if any(directory.iterdir()): p.error('请使用空任务目录')
        with file.open('x') as fp:
            json.dump({'signature':signature,'operation':str(uuid.uuid4()),'model':model},fp)
    job=json.loads(file.read_text())
    if job['signature']!=signature: p.error('任务内容已改变，另建任务目录')
    if job.get('state')=='saved' and all((directory/f).is_file() for f in job['files']):
        print(*[directory/f for f in job['files']])
        return
    if 'id' not in job:
        if job.get('state')=='submitting':
            raise SystemExit('上次提交结果未知。按 operation 查历史，核对任务后将 id 记回 job.json，禁止盲重投。')
        refs=[str(api('upload',str(path))['material']['id'])+':'+role for path,role in mats]
        prompt_path=a.prompt
        if a.kind=='magi' and refs:
            for i,ref in enumerate(refs,1):
                prompt=prompt.replace('{ref'+str(i)+'}', '@material:'+ref.split(':')[0])
            if len(prompt)>15000: p.error('替换参考编号后提示词过长')
            prompt_path=directory/'inputs.txt'
            prompt_path.write_text(prompt)
        args=cost+opts+['--prompt-file',str(prompt_path),'--operation-id',job['operation']]
        if refs: args+=['--materials',','.join(refs)]
        job['state']='submitting'
        save(file,job)
        task=api('task','create',model,*args)['task']
        job.update(id=str(task['id']),state='submitted')
        save(file,job)
    deadline=time.monotonic()+1800
    while True:
        task=api('task','get',job['id'])['task']
        status=task['status']
        job.update(state=status,errorCode=task.get('errorCode'),settledCredit=task.get('settledCredit'))
        save(file,job)
        print(job['id'],status,flush=True)
        if status=='completed': break
        if status not in {'submitted','pending','queued','running','processing'}:
            raise SystemExit('查询任务详情及结算，本脚本未自动重投')
        if time.monotonic()>deadline: raise SystemExit('任务仍在运行，原命令继续查同一 ID')
        time.sleep(18)
    result=api('task','result',job['id'])
    urls=[result['videoUrl']] if video else result['imageUrls']
    if not urls: raise SystemExit('无结果，核查原任务')
    files=[]
    for i,url in enumerate(urls):
        if not url.startswith('https://'): raise SystemExit('检查结果地址')
        tmp=directory/f'{i}.part'
        ret=sp.run(['curl','--proto','=https','-fsL','--retry','2','--max-time','600','-o',str(tmp),url])
        if ret.returncode: raise SystemExit('下载失败，原命令恢复')
        codec=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name','-of','csv=p=0',str(tmp)],text=True).strip()
        if not codec: raise SystemExit('媒体无视频或图像')
        ext='mp4' if video else {'png':'png','mjpeg':'jpg','webp':'webp'}.get(codec,'original')
        name=f'{i}.{ext}'
        tmp.replace(directory/name)
        files.append(name)
        print(directory/name)
    job.update(state='saved',files=files)
    save(file,job)

if __name__=='__main__': main()
