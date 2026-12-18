"""Create a local-only end card design tool for 16:9 films using a JPEG still and a list of options."""
from pathlib import Path
import argparse,base64,html,json,re,subprocess

def generate():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('still',type=Path)
    a.add_argument('themes',type=Path)
    a.add_argument('output',type=Path)
    a.add_argument('--name',required=True)
    a.add_argument('--subject',default='贺岁短片')
    a.add_argument('--pos',choices=['L','R','C'],default='L')
    p=a.parse_args()
    if p.output.suffix.lower()!='.html' or p.output.exists():a.error('用新的 HTML 文件名')
    probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height','-of','json',str(p.still)])
    image=json.loads(probe)['streams'][0]
    if image['codec_name']!='mjpeg' or (image['width'],image['height']) not in ((1280,720),(1920,1080)):a.error('需要 720p 或 1080p 的横版 JPEG 静帧')
    items=json.loads(p.themes.read_text(encoding='utf-8'))
    if not isinstance(items,list) or not items:a.error('至少一组主题')
    for t in items:
        if not isinstance(t,list) or len(t)!=6 or not all(isinstance(v,str) for v in t):a.error('每组依次写标签、标题、祝福语、颜色、说明小标题、说明文字')
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',t[3]) or len(t[1])>10 or len(t[2])>18:a.error('标题最多 10 字，祝福最多 18 字，颜色格式 #ffda87')
    values={'NAME':html.escape(p.name),'SUBJECT':html.escape(p.subject),'POS':p.pos,
            'DATA':json.dumps(items,ensure_ascii=True).replace('<',r'\u003c'),
            'FRAME':base64.b64encode(p.still.read_bytes()).decode('ascii')}
    page=re.sub(r'__(NAME|SUBJECT|POS|DATA|FRAME)__',lambda m:values[m[1]],TEMPLATE)
    if image['width']==1280:
        page=page.replace('width="1920" height="1080"', 'width="1280" height="720"').replace('1920 × 1080','1280 × 720').replace('ctx.drawImage(frame,','ctx.setTransform(2/3,0,0,2/3,0,0);ctx.drawImage(frame,')
    with p.output.open('x',encoding='utf-8') as f:f.write(page)

TEMPLATE=r"""
<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>__NAME__ · 品牌试稿</title>
<style>
*{box-sizing:border-box}body{background:#f6f2e9;color:#143537;margin:0;font:15px/1.55 "PingFang SC","Noto Sans SC",sans-serif}main,header{max-width:1480px;margin:auto;padding:0 4vw}
header{display:flex;justify-content:space-between;align-items:center;margin:27px auto 34px}header i{display:inline-block;width:14px;height:14px;border-radius:50%;background:#b33b23;box-shadow:inset 0 0 0 3px #b33b23,inset 0 0 0 4px #f5be7b;margin-right:11px}header b{font:600 19px Georgia,serif;letter-spacing:.3px}small{font-size:12px;color:#64716a;letter-spacing:1px}h1{font:600 clamp(33px,4vw,56px)/1.15 "Songti SC",serif;margin:0 0 16px}h2{font-size:17px;margin:0 0 13px}nav,.row{display:flex;gap:9px;align-items:center;flex-wrap:wrap}nav{padding:5px 0 24px}button,input,select{font:inherit;color:inherit;border:1px solid #cecbbf;border-radius:6px;background:#fffdf7;padding:8px 12px;max-width:100%}button{cursor:pointer}button:hover,button:focus-visible{border-color:#aa4027}button.on,#save{background:#154442;color:#fffbf3;border-color:transparent}nav button{border-radius:30px;padding:7px 18px}section{display:grid;grid-template-columns:minmax(0,1fr) 315px;align-items:start;gap:clamp(20px,3vw,48px)}canvas{width:100%;display:block;aspect-ratio:16/9;background:#12373a;border-radius:8px}aside{padding:17px 21px;background:#fffcf5;border:1px solid #e3dece;border-radius:10px}label{display:block;font-size:13px;color:#53665e;margin:10px 0 5px}input[type=text]{width:100%;font-size:15px}input[type=color]{height:41px;width:52px;padding:2px}input[type=file]{font-size:12px;padding:8px;width:100%}#save{width:100%;padding:11px;margin-top:17px}.foot{font-size:12px;color:#63615c;margin:10px 0}#idea{font-size:16px;color:#384b46;line-height:1.82;margin:8px 0 0}article{border-left:2px solid #b33b23;margin:23px 0 42px;padding:0 18px}article b{color:#a33825;font-size:14px}#error{font-size:13px;color:#b33723}#reset{font-size:12px;padding:3px 10px;background:transparent}select{flex:1}#remove{font-size:12px;padding:4px 9px}#mark{margin-top:7px}#mark:empty{display:none}@media(max-width:850px){section{display:block}article{margin-bottom:20px}aside{margin-bottom:25px}nav button{font-size:14px;padding:6px 12px}header small{display:none}}
</style>
<header><b><i></i>片尾设计</b><small>生肖贺岁　·　__SUBJECT__　　/　　片尾试稿</small></header>
<main><h1>__NAME__</h1>
<nav id="tabs"></nav>
<section><div><canvas id="poster" width="1920" height="1080" aria-label="片尾预览"></canvas>
<div class="foot">用无字画面试排。下方说明仅供参考，题图的修改不会自动应用到影片。</div>
<article><b id="kind"></b><p id="idea"></p></article></div>
<aside><div class="row" style="justify-content:space-between"><h2 style="margin:0">定制片尾</h2><button id="reset">恢复本主题</button></div>
<label for="title">主标题</label><input id="title" type="text" maxlength="10">
<label for="wish">祝福语</label><input id="wish" type="text" maxlength="18">
<label for="brand">品牌落款（选填）</label><input id="brand" type="text" maxlength="20" placeholder="输入品牌或团队名称">
<label for="pos">题字位置与主色</label><div class="row"><select id="pos"><option value="L">左侧</option><option value="R">右侧</option><option value="C">上方居中</option></select><input id="color" type="color" aria-label="标题色"></div>
<label for="logo">自有标志（可选 PNG、JPG）</label><input id="logo" type="file" accept="image/png,image/jpeg"><div id="mark"></div>
<div id="error" role="status"></div><button id="save">保存 1920 × 1080 题图</button>
<div class="foot">图片仅在本机浏览器中处理。保存的是一张 PNG，不会修改原视频。</div></aside></section></main>
<script>
const $=id=>document.getElementById(id), c=$('poster'), ctx=c.getContext('2d'), frame=new Image();
const themes=__DATA__;
let idx=0,logo=null;$('pos').value='__POS__';
function draw(){
 if(!frame.naturalWidth)return;
 const pos=$('pos').value,top=pos==='C',x=top?960:pos==='L'?475:1445,y=top?135:554;
 ctx.drawImage(frame,0,0,1920,1080);
 ctx.save();ctx.translate(x,y);ctx.scale(1.75,1);
 const veil=ctx.createRadialGradient(0,68,0,0,68,380);
 veil.addColorStop(0,'rgba(29,12,5,.50)');veil.addColorStop(1,'rgba(29,12,5,0)');ctx.fillStyle=veil;
 if(['title','wish','brand'].some(k=>$(k).value.trim())||logo)ctx.fillRect(-385,-320,770,770);
 ctx.restore();
 function line(id,dy,size,clr,font,max=790){
 const t=$(id).value.trim();if(!t)return;
 ctx.save();ctx.textAlign='center';ctx.textBaseline='middle';ctx.shadowBlur=14;ctx.shadowOffsetY=4;ctx.shadowColor='#281408';
 do {ctx.font='600 '+(size--)+'px '+font+',serif'}while(ctx.measureText(t).width>max&&size>20);
 ctx.fillStyle=clr;ctx.fillText(t,x,y+dy,max);ctx.restore()
 }
 line('title',0,top?128:151,$('color').value,'"Xingkai SC","STKaiti","KaiTi","Songti SC"');
 line('wish',top?113:142,59,'#fff9ea','"HanziPen SC","STKaiti","KaiTi","Songti SC"');
 line('brand',top?199:238,42,'#fff9ea','"PingFang SC","Microsoft YaHei",sans-serif');
 if(logo){
 const s=Math.min(300/logo.width,103/logo.height),w=logo.width*s,h=logo.height*s;
 ctx.save();ctx.shadowColor='#1b090a88';ctx.shadowBlur=12;
 ctx.drawImage(logo,x-w/2,y+(top?298:344)-h/2,w,h);ctx.restore()
 }
}
function theme(i){
 idx=i;const [n,t,w,h,k,s]=themes[i];
 $('title').value=t;$('wish').value=w;$('color').value=h;$('kind').textContent=k;$('idea').textContent=s;
 Array.from($('tabs').children).forEach((b,j)=>{b.classList.toggle('on',i===j);b.setAttribute('aria-pressed',i===j)});
 draw()
}
themes.forEach(([name],i)=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>theme(i);$('tabs').append(b)});
for(const k of ['title','wish','brand','color','pos'])$(k).oninput=draw;
function clearLogo(){logo=null;$('logo').value='';$('mark').replaceChildren();$('error').textContent='';draw()}
$('logo').onchange=async function(){
 const f=this.files[0]; if(!f)return;
 const img=new Image(),url=URL.createObjectURL(f);
 try{if(!['image/jpeg','image/png'].includes(f.type))throw Error();img.src=url;await img.decode();
 if(this.files[0]!==f)return;logo=img;
 const b=document.createElement('button');b.id='remove';b.textContent='移除标志';b.onclick=clearLogo;$('mark').replaceChildren(b);$('error').textContent='';draw()
 }catch{clearLogo();$('error').textContent='请选择可读取的 PNG 或 JPG 图片。'}finally{URL.revokeObjectURL(url)}
};
$('reset').onclick=()=>{$('brand').value='';$('pos').value='__POS__';clearLogo();theme(idx)};
$('save').onclick=()=>{draw();const a=document.createElement('a');a.download=($('title').value.trim()||'题图')+'-题图.png';a.href=c.toDataURL('image/png');a.click()};
$('save').disabled=true;frame.onload=()=>{draw();$('save').disabled=false};frame.src='data:image/jpeg;base64,__FRAME__';theme(0);
</script></html>
"""
if __name__=="__main__":generate()
