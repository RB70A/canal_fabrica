import parselmouth as P,numpy as np,glob
for f in sorted(glob.glob('v_E*.wav')):
    s=P.Sound(f);p=s.to_pitch(0.01,50,300);t=p.xs();h=p.selected_array['frequency'];I=s.to_intensity(50,0.01)
    med=np.median(h[h>0]);v=np.array([(I.get_value(x) or -99) for x in t]);sil=v<np.nanmax(v)-32
    # frases: separadas por silencio >0.25s
    seg=[];a=None;q=0
    for i in range(len(t)):
        if not sil[i]:
            if a is None:a=i
            e=i;q=0
        elif a is not None:
            q+=1
            if q>25: seg.append((a,e));a=None
    if a is not None: seg.append((a,e))
    st=lambda x:12*np.log2(x/med);out=[]
    for a,e in seg:
        x=h[a:e+1];x=x[x>0]
        if len(x)<30: continue
        out.append(round(float(np.median(st(x[-12:]))-np.median(st(x))),1))
    vo=st(h[h>0]);print(f,'dur',round(s.duration,1),'F0',round(med),'var st',round(float(np.percentile(vo,90)-np.percentile(vo,10)),1),'finales',out)
