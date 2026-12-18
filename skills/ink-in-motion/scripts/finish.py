# /// script
# requires-python = ">=3.10"
# dependencies = ["Pillow>=10"]
# ///
"""Overlay only type and logo on an already finished, 45 s moving master."""
import argparse
from pathlib import Path
import json, subprocess as sp, tempfile
from PIL import Image, ImageDraw, ImageFont

def font(name,size,letters):
    if Path(name).is_file():
        path,index=name,0
    else:
        path,index=sp.check_output(['fc-match','-f','%{file}|%{index}',name],text=True).split('|')
    f=ImageFont.truetype(path,round(size*3),int(index))
    missing=bytes(f.getmask('\U0010ffff'))
    if any(not f.getmask(c).getbbox() or bytes(f.getmask(c))==missing for c in set(letters) if c.strip()):
        raise SystemExit('缺字，请指定包含所需字符的字体 '+name)
    return f

def word(s,name,size,box=False):
    f=font(name,size,s)
    x,y,r,b=f.getbbox(s)
    im=Image.new('L',(r-x+12,b-y+12))
    ImageDraw.Draw(im).text((6-x,6-y),s,255,font=f,stroke_width=int(box))
    im=im.crop(im.getbbox())
    scale=size/max(im.size) if box else 1/3
    return im.resize(tuple(max(1,round(n*scale)) for n in im.size),Image.Resampling.LANCZOS)

def paint(im,mask,x,y,ink):
    x,y=round(x-mask.width/2),round(y-mask.height/2)
    if min(x,y)<0 or x+mask.width>im.width or y+mask.height>im.height:
        raise SystemExit('排字超出画面，请换版式或移动署名')
    im.paste(ink,(x,y,x+mask.width,y+mask.height),mask)

def panel(a,w,h,layer):
    # Title and blessing share one empty field. Set credit position separately.
    x=w*a.panel_x
    y=h*a.panel_y
    bright=a.ending=='new-year' and a.light
    tint='#ffda86' if bright else ('#fff8e7' if a.light else '#392021')
    body='#fff1c8' if bright else tint
    limit=w*a.panel_width
    both=bool(a.greeting)
    for j,line in enumerate([a.title,a.greeting]):
        if not line: continue
        name=a.font if not j else a.body_font
        size=min(h*(.16 if not j else .071),limit/max(1,len(line))*(1 if not j else .94))
        if size<h*.038:
            raise SystemExit('文案超过当前留白，请重新分行、调整排版或增加留白')
        mask=word(line,name,size)
        if mask.width>limit:
            ratio=limit/mask.width
            if size*ratio<h*.038: raise SystemExit('请缩短超长题字或改用更宽的排版')
            mask=mask.resize((round(limit),round(mask.height*ratio)),Image.Resampling.LANCZOS)
        if not j and bright:
            paint(layer,mask,x+1,y-(.096*h if both else 0)+h*.004,'#721710')
        paint(layer,mask,x,y+((-.096 if not j else .108)*h if both else 0),tint if not j else body)
    if both and a.ending=='new-year':
        dr=ImageDraw.Draw(layer)
        yy=y+.024*h
        for sign in [-1,1]:
            dr.line((x+sign*h*.021,yy,x+sign*limit*.32,yy),fill=tint,width=max(1,round(h/650)))
        r=.008*h
        dr.polygon([(x,yy-r),(x+r,yy),(x,yy+r),(x-r,yy)],fill=tint)

def layers(a,w,h):
    ink='#fff9ec' if a.light else '#30251f'
    t=Image.new('RGBA',(w,h))
    c=t.copy()
    if a.title and getattr(a,'ending','classic')!='classic':
        panel(a,w,h,t)
    elif a.title:
        lines=[a.title,a.greeting]
        for j,line in enumerate(lines):
            n=len(line)
            if a.layout in ['left','right']:
                step=min(w*.083,h*.65/n)
                x=w*(.842 if a.layout=='right' else .263)-step*1.21*j
                y=h*(.44+.07*j)
                dx,dy=0,step*(1-.15*j)
            elif a.layout=='split':
                step=min(w*.36/n,h*.135)
                x,y=w*(.254+.492*j),h*.195
                dx,dy=step,0
            else:
                step=min(w*.78/n,h*.116)
                x,y=w*.5,h*(.142+.139*j)
                dx,dy=step*(1-.20*j),0
            for k,ch in enumerate(line):
                u=k-(n-1)/2
                paint(t,word(ch,a.font,step*(.87-.16*j),True),x+u*dx,y+u*dy,ink)
    if not a.no_credit:
        s=min(w/1920,h/1080) if w>=h else w/1320
        by=word('ByBerryxia',a.latin,34*s)
        via=word('With',a.latin,27*s)
        parts=[(by,0,2),(via,24,1)]
        if not a.no_logo and a.logo.is_file():
            with Image.open(a.logo) as src:
                if 'A' not in src.getbands(): raise SystemExit('请使用透明底横版字标 PNG')
                m=src.getchannel('A')
                if not m.getbbox() or m.getextrema()[0]!=0: raise SystemExit('字标透明通道异常')
                m=m.crop(m.getbbox())
                m=m.resize((round(39*s*m.width/m.height),round(39*s)),Image.Resampling.LANCZOS)
            parts.extend([(m,16,-1),(word('AI',a.latin,32*s),9,1)])
        else:
            if not a.no_logo: print('缺少字标，降级为文字署名')
            parts.append((word('Renoise AI',a.latin,32*s),16,1))
        x=a.credit_x*w-sum(m.width+gap*s for m,gap,_ in parts)/2
        for m,gap,off in parts:
            x+=gap*s
            paint(c,m,x+m.width/2,a.credit_y*h+off*s,ink)
            x+=m.width
    if t.getbbox() and c.getbbox():
        l,b,r,d=t.getbbox()
        if c.crop((l,b,r,d)).getbbox(): raise SystemExit('署名和题字重叠，请移动署名')
    return t,c

def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(path)]))['streams'][0]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--ending',choices=['classic','new-year','custom'],default='classic',
                   help='classic 保留旧版竖排等布局。new-year 或 custom 在留白中横排一至两行')
    p.add_argument('--panel-x',type=float,default=.76)
    p.add_argument('--panel-y',type=float,default=.46)
    p.add_argument('--panel-width',type=float,default=.36)
    p.add_argument('--body-font',default='Songti SC,Noto Serif CJK SC:style=Bold')
    p.add_argument('--title')
    p.add_argument('--greeting')
    p.add_argument('--layout',choices=['right','left','split','top'],default='right')
    p.add_argument('--font',default='Xingkai SC,Kaiti SC,Noto Serif CJK SC:lang=zh-cn')
    p.add_argument('--latin',default='Helvetica Neue:style=Medium')
    p.add_argument('--no-credit',action='store_true')
    p.add_argument('--no-logo',action='store_true')
    p.add_argument('--light',action='store_true')
    p.add_argument('--logo',type=Path,default=Path(__file__).resolve().parents[1]/'assets/renoise.png')
    p.add_argument('--credit-x',type=float)
    p.add_argument('--credit-y',type=float,default=.91)
    p.add_argument('--start',type=float,default=42.3)
    p.add_argument('--by',type=float,default=43)
    p.add_argument('--preview',action='store_true',help='write a final frame PNG only')
    a=p.parse_args()
    if a.credit_x is None: a.credit_x=.5 if a.ending=='classic' else a.panel_x
    if a.ending=='classic':
        if bool(a.title)!=bool(a.greeting) or (a.no_credit and not a.title): p.error('需成对提供题词和贺语，或只加署名')
    else:
        if a.ending=='new-year':
            if a.title is None: a.title='新春纳福'
            if a.greeting is None: a.greeting='祝大家新年快乐'
        if not (a.title or '').strip(): p.error('请提供主标题，只有一行时用 --title')
        if any('\n' in s or not s.strip() for s in [a.title,a.greeting] if s): p.error('每行请提供有效的单行文案')
        if not 0<a.panel_width<=1 or not a.panel_width/2<=a.panel_x<=1-a.panel_width/2:
            p.error('标题留白超出画面，请检查 --panel-width 和 --panel-x')

    if not 0<=a.start<=a.by<=43.25: p.error('请留足阅读时间')
    if a.output.exists() or a.output.suffix.lower()!=('.png' if a.preview else '.mp4'): p.error('使用新的 .mp4 路径，预览用新的 .png')
    v=probe(a.source)
    if abs(float(v['duration'])-45)>.003 or int(v['nb_frames'])!=1080: p.error('需要 45 秒 1080 帧母片')
    tt,cc=layers(a,v['width'],v['height'])
    with tempfile.TemporaryDirectory() as folder:
        args=['ffmpeg','-nostdin','-loglevel','error','-n']
        if a.preview: args+=['-ss','44.9']
        args+=['-i',str(a.source)]
        filters=[]
        last='0:v'
        for i,(lay,start) in enumerate([(tt,a.start),(cc,a.by)],1):
            if not lay.getbbox(): continue
            path=Path(folder)/f'{i}.png'
            lay.save(path)
            args+=['-framerate','24','-loop','1','-i',str(path)]
            index=args.count('-i')-1
            fade='' if a.preview else f',fade=t=in:st={start}:d=0.28:alpha=1'
            filters+=[f'[{index}:v]format=rgba{fade}[a{i}]',f'[{last}][a{i}]overlay=shortest=1[v{i}]']
            last=f'v{i}'
        args+=['-filter_complex',';'.join(filters),'-map',f'[{last}]']
        if a.preview: args+=['-frames:v','1']
        else: args+=['-map','0:a:0?','-c:a','copy','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-threads','7','-crf','15','-movflags','+faststart','-t','45']
        sp.run(args+[str(a.output)],check=True)
    if not a.preview:
        v=probe(a.output)
        if int(v['nb_frames'])!=1080 or abs(float(v['duration'])-45)>.003: raise SystemExit('成片时长异常')
if __name__=='__main__': main()
