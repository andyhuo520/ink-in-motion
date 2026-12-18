"""Optional vertical chapter titles on clean masters. Pillow, FFmpeg and sibling finish.py."""
import argparse, math, json, subprocess as sp, tempfile
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw
from finish import paint, word, probe

def chapter(e,w,h,brush,serif):
    label=e.get('title','')
    sub=e.get('caption','')
    seal=e.get('seal','')
    if not all(isinstance(s,str) and not any(c.isspace() for c in s) for s in (label,sub,seal)) or not 1<=len(label)<=4 or len(sub)>8 or len(seal)>1:
        raise SystemExit('片名 1–4 字，旁题至多 8 字，小印至多 1 字，均不含空白')
    dark=e.get('ink','light')
    if dark not in ('light','dark'):raise SystemExit('ink 可选 light / dark')
    ink='#fff9e9' if dark=='light' else '#221b18'
    s=min(h,w)*float(e.get('size',.083))
    if not .042<=s/min(h,w)<=.16:raise SystemExit('标题字号超出范围')
    x=w*float(e.get('x',.117)); y=h*float(e.get('y',.74))
    layer=Image.new('RGBA',(w,h))
    for k,c in enumerate(label):
        paint(layer,word(c,brush,s,True),x+(.06 if k%2 else -.04)*s,y+(k-(len(label)-1)/2)*s*1.085,ink)
    if sub:
        for k,c in enumerate(sub):
            paint(layer,word(c,serif,s*.402,True),x-s*.85,y+s*(.12+.529*(k-(len(sub)-1)/2)),ink)
    if seal:
        side=round(s*.488)
        xc=x+s*.74; yc=y+s*((len(label)-1)*.54+.22)
        box=Image.new('RGBA',(side,side))
        pen=ImageDraw.Draw(box)
        pen.rounded_rectangle((0,0,side-1,side-1),radius=max(2,side//10),fill='#b52a16')
        pen.rounded_rectangle((2,2,side-3,side-3),radius=max(1,side//14),outline='#ffdbb0',width=max(1,side//43))
        paint(box,word(seal,serif,side*.71,True),side/2,side/2,'#fff1d5')
        u,v=round(xc-side/2),round(yc-side/2)
        if min(u,v)<0 or u+side>w or v+side>h:raise SystemExit('小印超出画幅')
        layer.alpha_composite(box,(u,v))
    if dark=='light':
        shadow=Image.new('RGBA',(w,h),(31,8,3,0))
        mask=layer.getchannel('A')
        shadow.putalpha(mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(s*.04)).point(lambda v:v*.82))
        layer=Image.alpha_composite(shadow,layer)
    return layer

def plan(events,v,brush,serif):
    if not isinstance(events,list) or not events:raise SystemExit('没有题签时直接跳过此脚本')
    if int(v.get('rotation',0)) or any(i.get('rotation',0) for i in v.get('side_data_list',[])):raise SystemExit('先校正视频旋转')
    limit=float(v['duration'])
    last=0
    for e in events:
        if not isinstance(e,dict) or set(e)-{'title','caption','seal','ink','x','y','start','end','size'}:raise SystemExit('题签参数错误')
        a,b=float(e['start']),float(e['end'])
        if not (last<=a<b<=limit and b-a>=1.2):raise SystemExit('检查事件顺序、阅读时长、越界或重叠')
        yield a,b,chapter(e,v['width'],v['height'],brush,serif)
        last=b

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('source','events','out'):p.add_argument(k,type=Path)
    p.add_argument('--preview',action='store_true',help='use new directory, samples center of each event')
    p.add_argument('--brush',default='Xingkai SC,Kaiti SC,Noto Serif CJK SC:lang=zh-cn:style=Bold')
    p.add_argument('--serif',default='Songti SC,Noto Serif CJK SC:style=Bold')
    a=p.parse_args()
    if a.out.exists():p.error('请用新路径')
    v=probe(a.source)
    seq=list(plan(json.loads(a.events.read_text()),v,a.brush,a.serif))
    cmd=['ffmpeg','-v','error','-nostdin','-n']
    if a.preview:
        a.out.mkdir()
        for j,(s,t,img) in enumerate(seq):
            tmp=a.out/f'{j:02d}.png'
            sp.run(cmd+['-ss',str((s+t)/2),'-i',str(a.source),'-frames:v','1',str(tmp)],check=True)
            with Image.open(tmp) as source:pic=source.convert('RGBA')
            Image.alpha_composite(pic,img).convert('RGB').save(tmp)
        return
    if a.out.suffix.lower()!='.mp4':p.error('请用 .mp4 输出')
    with tempfile.TemporaryDirectory() as d:
        cmd+=['-i',str(a.source)]
        graph=[]
        prev='0:v'
        for j,(s,t,img) in enumerate(seq,1):
            u,vv,r,b=img.getbbox()
            u-=u%2;vv-=vv%2
            file=Path(d)/f'{j}.png'
            img.crop((u,vv,r,b)).save(file)
            cmd+=['-framerate',v['r_frame_rate'],'-loop','1','-i',str(file)]
            graph+=[f'[{j}:v]format=rgba,fade=in:st={s}:d=0.16:alpha=1,fade=out:st={t-.16}:d=0.16:alpha=1[i{j}]',
                    f'[{prev}][i{j}]overlay={u}:{vv}:shortest=1[o{j}]']
            prev='o'+str(j)
        sp.run(cmd+['-filter_complex',';'.join(graph),'-map',f'[{prev}]','-map','0:a:0?','-c:a','copy','-c:v','libx264','-pix_fmt','yuv420p','-threads','7','-crf','15','-preset','fast','-movflags','+faststart',str(a.out)],check=True)
    got=probe(a.out)
    if got.get('nb_frames')!=v.get('nb_frames') or abs(float(got['duration'])-float(v['duration']))>.006:raise SystemExit('请检查成片帧数与时长')
if __name__=='__main__':main()
