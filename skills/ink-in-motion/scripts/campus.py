# /// script
# requires-python = ">=3.10"
# dependencies = ["Pillow>=10"]
# ///
"""Render selected campus titles on an existing 16:9, 24 fps film. No network."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess as sp
import tempfile
from PIL import Image, ImageColor, ImageDraw, ImageFilter
from finish import paint, probe, word

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
ICONS = {f.stem[3:]: f for f in (ASSETS/'campus').glob('??-*.png')}
W,H = 1920,1080

def need(condition, why):
    if not condition:
        raise ValueError(why)

def legible(rgb):
    def linear(a):
        a /= 255
        return a/12.92 if a <= .04045 else ((a+.055)/1.055)**2.4
    lum = sum(k*linear(x) for k,x in zip((.2126,.7152,.0722),rgb))
    return '#150f13' if lum > .18 else '#fffdf8'

def put(im, text, face, size, center, ink, limit, minimum=27):
    if not text:
        return
    need(text.strip() and '\n' not in text, '请用非空单行文字')
    mask = word(text, face, size)
    if mask.width > limit:
        size = int(size*limit/mask.width)
        need(size >= minimum, f'文字过长，请精简或分行排版 {text}')
        mask = word(text,face,size)
    need(mask.width <= limit+2 and mask.height <= size*1.28, f'核对字形 {text}')
    paint(im,mask,*center,ink)

def optional_image(path, name):
    try:
        with Image.open(path) as src:
            img=src.convert('RGBA')
            bounds=img.getbbox()
            if bounds:
                return img.crop(bounds)
    except OSError:
        pass
    print(f'{name}缺失或不可用，跳过图片 {path}')
    return None

def center_image(im,img,center,box):
    ratio=min(a/b for a,b in zip(box,img.size))
    dims=tuple(max(1,round(x*ratio)) for x in img.size)
    im.alpha_composite(img.resize(dims, Image.Resampling.LANCZOS),
                       tuple(round(c-v/2) for c,v in zip(center,dims)))

def caption(e,style,folder):
    place=e['kind']=='place'
    pos=e.get('corner','br')
    need(pos in ('tl','tr','bl','br'),'未知的字幕位置')
    zh,en=e.get('zh',''),e.get('en','')
    need(zh or en,'需要地点名或短句')
    icon=None
    if e.get('icon') and not style.get('no_icons'):
        name=e['icon']
        icon=optional_image(ICONS.get(name,folder/name),'涂鸦')
    author=e.get('author')
    plain=e.get('plain',False)
    left=pos[1]=='l'
    ink=('#231816' if e.get('dark') else '#fffdf8') if plain else legible(style['rgb'])
    items=[]
    if zh: items.append((zh,style['font'],60 if place else 52))
    if en: items.append((en,style['latin'],44))
    if author: items.append(('— '+author,style['font'],32))
    widths=[word(s,f,n).width for s,f,n in items]
    area=min(670 if place else 920,max([285 if place else 410]+widths))
    height=44+sum(n+9 for _,_,n in items)
    gap=110 if icon is not None else 38
    width=area+gap+92
    x=0 if left else W-width
    y=78 if pos[0]=='t' else H-height-78
    cx=x+(92 if left else gap)+area//2
    im=Image.new('RGBA',(W,H))
    if not plain:
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((x-19*left,y,x+width+19*(not left),y+height),16,fill=style['rgb'])
        edge=x+width if left else x
        for yy in (y+10,y+height-10):
            for xx in range(x+8,x+width-8,15):
                d.line((xx,yy,xx+8,yy-1),fill=ink,width=2)
        for yy in range(y+19,y+height-15,15):
            d.line((edge+(-10 if left else 10),yy,edge+(-10 if left else 10),yy+8),ink,2)
    base=y+22
    for s,f,n in items:
        put(im,s,f,n,(cx,base+(n+9)//2),ink,area,33 if n>40 else 26)
        base+=n+9
    if icon is not None:
        center_image(im,icon,(x+width+6 if left else x-6,y+height//2),(158,158))
    shadow=Image.new('RGBA',im.size,'#000000')
    shadow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(4 if plain else 8)).point(lambda a:a*.62))
    result=Image.new('RGBA',im.size)
    result.alpha_composite(shadow,(0,4))
    result.alpha_composite(im)
    return result

def ending(e,style,folder):
    im=Image.new('RGBA',(W,H))
    side=e.get('side','right')
    need(side in ('left','right'),'片尾 side 只接受 left 或 right')
    cx=452 if side=='left' else 1468
    dark=e.get('dark',False)
    ink,gold=('#251910','#662b12') if dark else ('#fff7e7','#ffe1a3')
    cn,latin=style['font'],style['latin']
    lines=e.get('lines',[])
    need(isinstance(lines,list) and len(lines)<=2 and all(s.strip() for s in lines),'片尾题句最多两行')
    show_credit=e.get('credit') and not style.get('no_credit')
    logo=None
    if e.get('logo') and not style.get('no_logo'):
        logo=optional_image(folder/e['logo'],'校标')
    school=bool(e.get('school') or e.get('school_en') or logo is not None)
    middle=540-72*bool(show_credit)
    cy=middle-91*bool(school)
    if e.get('author'):
        cy-=32
    for j,s in enumerate(lines):
        put(im,s,cn,128,(cx,cy+160*(j-(len(lines)-1)/2)),gold,720,48)
    if e.get('author'):
        put(im,'— '+e['author'],cn,36,(cx,cy+80*len(lines)+25),ink,720)
    sy=middle+(224 if len(lines)==2 else 140 if lines else 0)
    if logo is not None:
        plate=e.get('plate','#fffcf4')
        ImageDraw.Draw(im).rounded_rectangle((cx-261,sy-83,cx+261,sy+83),16,fill=plate,outline=style['rgb'],width=6)
        center_image(im,logo,(cx,sy),(410,106))
    elif school:
        both=bool(e.get('school') and e.get('school_en'))
        put(im,e.get('school'),cn,54,(cx,sy-28*both),ink,740)
        put(im,e.get('school_en'),latin,37,(cx,sy+34*both),gold,740)
    if show_credit:
        y=918 if school or lines else 540
        ImageDraw.Draw(im).line((cx-25,y-36,cx-25,y+38),fill=gold,width=1)
        for dx,zh in [(-165,'创  作'),(135,'协  作')]:
            put(im,zh,cn,28,(cx+dx,y-30),gold,195)
        put(im,'ByBerryxia',latin,40,(cx-165,y+24),ink,234)
        mark=None if style.get('no_logo') else optional_image(ASSETS/'renoise.png','Renoise')
        if mark is None:
            put(im,'With Renoise AI',latin,36,(cx+135,y+24),ink,326)
        else:
            mask=mark.getchannel('A')
            mask=mask.resize((round(mask.width*35/mask.height),35),Image.Resampling.LANCZOS)
            put(im,'With',latin,32,(cx+24,y+24),ink,90)
            paint(im,mask,cx+158,y+24,ink)
            put(im,'AI',latin,32,(cx+272,y+24),ink,56)
    return im

def plan(config,v):
    style=json.loads(config.read_text(encoding='utf8'))
    style.setdefault('font','Songti SC,Noto Serif CJK SC:style=Bold')
    style.setdefault('latin','Baskerville,Georgia:style=SemiBold Italic')
    style['rgb']=ImageColor.getrgb(style.get('color','#49372d'))
    need(len(style['rgb'])==3,'色值须为不透明 RGB')
    w,h=v['width'],v['height']
    total=int(v['nb_frames'])
    need(9*w==16*h and Fraction(v['r_frame_rate'])==24 and abs(float(v['duration'])-total/24)<.01,
         '此模板只用于 16:9、24 fps 恒定帧率母片')
    last=0
    events=style.get('events',[])
    need(events,'没有排字任务，请直接沿用母片')
    for i,e in enumerate(events):
        kind=e['kind']
        need(kind in ('place','line','end'),'未知事件')
        a,b=round(e['start']*24),round(e['end']*24)
        tail=kind=='end'
        need(last<=a<b<=total and b-a>=48,f'第 {i+1} 项时间冲突、越界或不足两秒')
        need(not tail or b==total,'片尾应到最后一帧')
        last=b
        if kind=='line' or (tail and e.get('lines')):
            typ=e.get('type')
            need(typ in ('original','supplied','motto','quote'),'请标注句子性质')
            if typ in ('motto','quote'):
                need(isinstance(e.get('source'),str) and e['source'].strip(),'请先核对校训或引语来源')
            if typ=='quote':
                need((e.get('author') or '').strip(),'请核对并填写作者')
            else:
                need(not e.get('author'),'只有核实过的名言才可署名')
        else:
            need(not e.get('author'),'没有名言不能标注作者')
        img=(ending if tail else caption)(e,style,config.parent)
        if (w,h)!=img.size:
            img=img.resize((w,h),Image.Resampling.LANCZOS)
        box=img.getbbox()
        need(box,f'第 {i+1} 项无可显示元素，删除该事件')
        x,y,r,d=box
        x-=x%2
        y-=y%2
        yield a,b,tail,x,y,img.crop((x,y,r+r%2,d+d%2))

def render(src,output,events,preview):
    if preview:
        output.mkdir()
        for i,(a,b,tail,x,y,layer) in enumerate(events,1):
            png=output/f'{i:02d}-layer.png'
            layer.save(png)
            sp.run(['ffmpeg','-nostdin','-v','error','-n','-ss',str((a+b)/48),'-i',str(src),
                    '-i',str(png),'-filter_complex',f'overlay={x}:{y}','-frames:v','1',
                    str(output/f'{i:02d}-proof.png')],check=True)
        return
    with tempfile.TemporaryDirectory() as temp:
        args=['ffmpeg','-nostdin','-v','error','-n','-i',str(src)]
        filters=['[0:v]setpts=PTS-STARTPTS[v0]']
        for i,(a,b,tail,x,y,layer) in enumerate(events,1):
            png=Path(temp)/f'{i}.png'
            layer.save(png)
            args+=['-loop','1','-framerate','24','-i',str(png)]
            fade='' if tail else f',fade=t=out:s={b-a-7}:n=6:alpha=1'
            filters.append(f'[{i}:v]trim=end_frame={b-a},format=rgba,fade=t=in:s=0:n=6:alpha=1{fade},setpts=PTS-STARTPTS+{a}/24/TB[c{i}]')
            # Subtle slide from the nearest edge. Keep the final mark still.
            shift=round(layer.width*.32)*(1 if x else -1)
            xx=str(x) if tail else f"{x}+({shift})*pow(max(0,1-(t*24-{a})/8),3)"
            filters.append(f"[v{i-1}][c{i}]overlay=x='{xx}':y={y}:eof_action=pass:enable='between(n,{a+1},{b})'[v{i}]")
        args+=['-filter_complex',';'.join(filters),'-map',f'[v{len(events)}]','-map','0:a:0?',
               '-c:a','copy','-c:v','libx264','-crf','15','-threads','7','-preset','fast',
               '-pix_fmt','yuv420p','-movflags','+faststart',str(output)]
        sp.run(args,check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('config',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--preview',action='store_true')
    a=p.parse_args()
    if a.output.exists() or not (a.preview or a.output.suffix.lower()=='.mp4'):
        p.error('预览用新目录，成片用新 MP4 文件名')
    try:
        v=probe(a.source)
        events=list(plan(a.config,v))
        render(a.source,a.output,events,a.preview)
        if not a.preview:
            dest=probe(a.output)
            need(dest['nb_frames']==v['nb_frames'] and abs(float(dest['duration'])-float(v['duration']))<.003,'请复查成片帧数与时长')
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.error(str(exc))

if __name__=='__main__':
    main()
