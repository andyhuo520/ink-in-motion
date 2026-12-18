"""Join selected 24 fps shots. No motion synthesis, time stretch or video padding."""
import argparse,json,subprocess as sp
from pathlib import Path
from fractions import Fraction

def streams(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('shots',nargs='+',help='seconds=clip.mp4, in story order')
    p.add_argument('--music',type=Path)
    p.add_argument('--music-db',type=float,default=-9)
    p.add_argument('--no-native',action='store_true')
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    clips=[(int(s.split('=',1)[0]),Path(s.split('=',1)[1])) for s in a.shots]
    if sum(d for d,f in clips)!=45 or min(d for d,f in clips)<1: p.error('剪后长度之和须为 45 秒')
    if a.output.suffix.lower()!='.mp4' or a.output.exists(): p.error('使用新的 MP4 文件名')
    args=['ffmpeg','-nostdin','-v','error','-n']
    filters=[]
    size=None
    n=len(clips)
    available=False
    for i,(sec,path) in enumerate(clips):
        info=streams(path)
        vid=next(s for s in info if s['codec_type']=='video')
        wh=(vid['width'],vid['height'])
        count=int(vid.get('nb_frames',0))
        if size and size!=wh: p.error('不同尺寸的镜头，先校正画幅')
        size=wh
        if Fraction(vid['r_frame_rate'])!=24 or count not in [sec*24,sec*24+1]:
            p.error(f'{path} 帧数或帧率不符，先人工选好剪点并规范至 24 fps')
        # Drop duplicated handoff frames. On the last shot keep the decisive final pose.
        start=count-sec*24 if i==n-1 else 0
        args+=['-i',str(path)]
        filters.append(f'[{i}:v]trim=start_frame={start}:end_frame={start+sec*24},setsar=1,setpts=N/(24*TB),format=yuv420p[v{i}]')
        if not a.no_native and any(s['codec_type']=='audio' for s in info):
            sound=f'[{i}:a:0]aresample=48000,atrim=start={start/24},asetpts=PTS-STARTPTS,apad'
            available=True
        else:
            sound='anullsrc=r=48000:cl=stereo'
            if not a.no_native: print(f'缺少同期声 {path}，注意补拟音')
        filters.append(f'{sound},aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=end={sec},asetpts=N/SR/TB,afade=in:d=0.025,afade=out:st={sec-.05}:d=0.05[a{i}]')
    if a.music and not any(s['codec_type']=='audio' for s in streams(a.music)): p.error('配乐中没有音轨')
    print(n,'shots',size,'45s / 1080 frames')
    if a.check: return
    filters.append(''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0[v]')
    filters.append(''.join(f'[a{i}]' for i in range(n))+f'concat=n={n}:a=1:v=0[fx]')
    mix='[fx]'
    if a.music:
        args+=['-i',str(a.music)]
        filters.append(f'[{n}:a:0]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,volume={a.music_db}dB[score]')
        mix+='[score]amix=inputs=2:duration=first:normalize=0,'
    filters.append(mix+'alimiter=limit=0.87:level=false:latency=1,apad,atrim=end=45,afade=out:st=44.75:d=0.25[a]')
    if not available and not a.music: print('输出为静音母片')
    sp.run(args+['-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-c:v','libx264','-threads','7','-preset','fast','-crf','15','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart','-t','45',str(a.output)],check=True)
    result=streams(a.output)
    if int(result[0]['nb_frames'])!=1080 or any(abs(float(s['duration'])-45)>.01 for s in result): raise SystemExit('复核音画时长')
if __name__=='__main__': main()
