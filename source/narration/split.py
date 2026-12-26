import numpy as np,wave,json,subprocess
L=json.load(open('lines.json',encoding='utf-8'))
def load(f):
    w=wave.open(f);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768;return x,sr
def runs(x,sr,thr=0.012,minlen=0.18):
    hop=int(sr*0.01);n=len(x)//hop
    rms=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1));q=rms<thr
    out=[];i=0
    while i<n:
        if q[i]:
            j=i
            while j<n and q[j]:j+=1
            if (j-i)*0.01>=minlen:out.append((i*0.01,j*0.01))
            i=j
        else:i+=1
    return out
def save(f,x,sr):
    w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
for v,d in L.items():
    x,sr=load(f'g_{v}.wav')
    lines=d['lines'];n=len(lines)
    S=runs(x,sr);T=len(x)/sr
    first=next(i for i in range(len(x)) if abs(x[i])>0.02)/sr;last=max(i for i in range(0,len(x),100) if abs(x[i])>0.02)/sr
    S=[s for s in S if s[0]>first+0.2 and s[1]<last-0.2]
    w=np.array([len(l) for l in lines],float);cum=np.cumsum(w)[:-1]/w.sum()
    exp=first+cum*(last-first)
    # DP choose n-1 ordered silences
    m=len(S);INF=1e9
    cost=lambda k,j: abs((S[j][0]+S[j][1])/2-exp[k])-2.5*(S[j][1]-S[j][0])
    dp=np.full((n-1,m),INF);bp=np.zeros((n-1,m),int)
    for j in range(m):dp[0,j]=cost(0,j)
    for k in range(1,n-1):
        for j in range(m):
            best=INF
            for i in range(j):
                if dp[k-1,i]<best:best=dp[k-1,i];bp[k,j]=i
            dp[k,j]=best+cost(k,j)
    j=int(np.argmin(dp[n-2]));sel=[j]
    for k in range(n-2,0,-1):j=bp[k,j];sel.append(j)
    sel=sel[::-1];cuts=[0]+[(S[j][0]+S[j][1])/2 for j in sel]+[T]
    parts=[]
    for i in range(n):
        seg=x[int(cuts[i]*sr):int(cuts[i+1]*sr)]
        # trim edges
        nz=np.where(np.abs(seg)>0.02)[0];seg=seg[max(0,nz[0]-int(.03*sr)):nz[-1]+int(.06*sr)]
        # cap internal silences at 0.22s
        out=[];prev=0
        for a,b in runs(seg,sr):
            out.append(seg[prev:int(a*sr)]);out.append(seg[int(a*sr):int(a*sr)+int(0.22*sr)]);prev=int(b*sr)
        out.append(seg[prev:]);seg=np.concatenate(out)
        save(f'{v}_{i+1}.wav',seg,sr);parts.append(round(len(seg)/sr,2))
    print(v,'parts',parts,'sum',round(sum(parts),1),'exp chars',[int(c) for c in w])
