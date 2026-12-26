import json,subprocess
plan=json.load(open('plan.json'))
for v,p in plan.items():
    ins=[];fl=[]
    for i,s in enumerate(p['starts']):
        ins+=['-i',f'v{v}_{i+1}.wav']
        ms=int(s*1000)
        fl.append(f"[{i}:a]atempo={p['f']},adelay={ms}|{ms},aformat=channel_layouts=stereo[a{i}]")
    n=len(p['starts'])
    ins+=['-i',f'music{v}.wav']
    fl.append(''.join(f'[a{i}]' for i in range(n))+f"amix=inputs={n}:normalize=0,volume=1.0[vo]")
    fl.append(f"[{n}:a]volume=0.11[mu]")
    fl.append(f"[vo][mu]amix=inputs=2:normalize=0:duration=longest,atrim=0:{p['end']},loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    subprocess.run(['ffmpeg','-loglevel','error','-y',*ins,'-filter_complex',';'.join(fl),'-map','[out]','-ar','44100','-c:a','aac','-b:a','128k',f'mix{v}.m4a'],check=True)
    print(v,'mixed')
