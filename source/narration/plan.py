import json,subprocess
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
CFG={1:dict(f=1.02,gap=.4,anchors=[0.2,4.8,12.0,19.6,25.4],oend=28.5,n=5),
     2:dict(f=1.0,gap=.6,anchors=[0.3,3.6,13.8,17.2,24.8],oend=28.5,n=5),
     3:dict(f=1.0,gap=.5,anchors=[0.3,3.4,8.6,12.2,19.4,25.4],oend=29.5,n=6),
     4:dict(f=1.06,gap=.35,anchors=[0.3,3.2,10.2,17.2,21.8,25.4],oend=29.5,n=6)}
plan={}
for v,c in CFG.items():
    t=0.4;starts=[];
    for i in range(1,c['n']+1):
        d=dur(f'v{v}_{i}.wav')/c['f']
        starts.append(round(t,3));t+=d+c['gap']
    end=round(t-c['gap']+1.2,2)
    warp=[[0,0]]+[[s,a] for s,a in zip(starts,c['anchors'])]+[[end,c['oend']]]
    plan[v]=dict(starts=starts,end=end,warp=warp,f=c['f'])
    print(v,end,starts)
json.dump(plan,open('plan.json','w'))
