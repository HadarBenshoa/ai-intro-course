import numpy as np,wave,json,sys
SR=44100
def note(f):return 440*2**((f-69)/12)
def pad(freqs,dur):
    t=np.arange(int(dur*SR))/SR
    s=np.zeros_like(t)
    for f in freqs:
        for det in (-0.12,0.12):
            ff=note(f+det)
            s+=np.sin(2*np.pi*ff*t)*0.6+np.sin(2*np.pi*2*ff*t)*0.12
    env=np.minimum(1,t/1.2)*np.minimum(1,(dur-t)/1.2)
    return s*env/len(freqs)
def bell(f,dur):
    t=np.arange(int(dur*SR))/SR
    return (np.sin(2*np.pi*note(f)*t)+0.3*np.sin(2*np.pi*note(f)*2.01*t))*np.exp(-t*2.2)
def track(total,seed):
    rng=np.random.default_rng(seed)
    chords=[[48,55,60,64,67],[45,52,57,60,64],[41,48,53,57,64],[43,50,55,59,62]]  # Cmaj, Am, Fmaj7, G
    out=np.zeros(int((total+4)*SR))
    T=4.0;i=0;t0=0
    while t0<total+1:
        c=chords[i%4];seg=pad(c[1:],T+1.2)
        a=int(t0*SR);out[a:a+len(seg)]+=seg[:len(out)-a]*0.5
        for k in range(4):
            if rng.random()<0.8:
                n=c[rng.integers(2,5)]+12
                b=bell(n,2.5);p=int((t0+k*1.0+0.02)*SR)
                out[p:p+len(b)]+=b[:max(0,len(out)-p)]*0.18
        t0+=T;i+=1
    out=out[:int(total*SR)]
    tt=np.arange(len(out))/SR
    out*=np.minimum(1,tt/1.5)*np.minimum(1,(total-tt)/2.0)
    out/=np.max(np.abs(out))+1e-9
    return out
plan=json.load(open('plan.json'))
for v,p in plan.items():
    m=track(p['end'],int(v))
    st=np.stack([m,np.roll(m,int(0.012*SR))],1)
    with wave.open(f'music{v}.wav','wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
        w.writeframes((st*32767*0.9).astype('<i2').tobytes())
print('ok')
