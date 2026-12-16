# Synthetic Layer I streams with joint stereo, written from ISO 11172-3 (the corpus has no real joint-stereo MP1).
# usage: gen_mp1_joint.py <outdir>   -> j_<rate>_ext<0-3>_crc<0|1>.mp1 (joint) and t_*.mp1 (same audio as plain
# stereo, used to check with an independent decoder that both decode alike).
# Layer I CRC = header bits 16-31 + the bit allocations, as in the ISO reference decoder (jsbound-aware).
import random,sys
BR=[0,32,64,96,128,160,192,224,256,288,320,352,384,416,448]; SR=[44100,48000,32000]
class W:
    def __init__(s): s.b=[]
    def put(s,v,n):
        for i in range(n-1,-1,-1): s.b.append((v>>i)&1)
    def bytes(s,total):
        b=s.b+[0]*(total*8-len(s.b)); assert len(s.b)<=total*8
        return bytes(int(''.join(map(str,b[i:i+8])),2) for i in range(0,len(b),8))
def crc(bits):  # CRC-16 0x8005 init 0xFFFF over a bit list
    c=0xFFFF
    for bit in bits:
        top=(c>>15)&1; c=(c<<1)&0xFFFF
        if top^bit: c^=0x8005
    return c
def frame(rng,sri,bri,pad,mode,ext,prot,shared_as_stereo=False,seed_state=None):
    sr=SR[sri]; br=BR[bri]; slots=12*br*1000//sr+pad; size=slots*4
    bound=32 if mode==0 else (ext+1)*4
    # content decided once (seed_state) so the stereo twin carries the same audio
    alloc=[[0,0] for _ in range(32)]; scf=[[0,0] for _ in range(32)]; smp=[[[0,0] for _ in range(32)] for _ in range(12)]
    budget=size*8-32-(16 if prot else 0)-4*(bound*2+(32-bound))-6*64-8
    used=0
    for sb in range(32):
        a=rng.choice([0,0,1,2,3,4]) if sb<22 else rng.choice([0,0,0,1])
        a0=a; a1=a if sb>=bound else rng.choice([0,1,2,3,4])
        alloc[sb]=[a0,a1]
        for ch in (0,1):
            if alloc[sb][ch]:
                scf[sb][ch]=rng.randrange(0,63)
        for q in range(12):
            for ch in (0,1):
                if alloc[sb][ch]:
                    nb=alloc[sb][ch]+1
                    smp[q][sb][ch]=rng.randrange(0,(1<<nb)-1)
            if sb>=bound: smp[q][sb][1]=smp[q][sb][0]
    def build(mo):
        w=W(); hb=W()
        hb.put(0xFFF,12); hb.put(1,1); hb.put(3,2); hb.put(0 if prot else 1,1)
        hb.put(bri,4); hb.put(sri,2); hb.put(pad,1); hb.put(0,1); hb.put(mo,2); hb.put(ext if mo==1 else 0,2); hb.put(0,1); hb.put(1,1); hb.put(0,2)
        w.b+=hb.b
        bd=32 if mo==0 else bound
        ab=W()
        for sb in range(32):
            for ch in ((0,1) if sb<bd else (0,)): ab.put(alloc[sb][ch],4)
        if prot: w.put(crc(hb.b[16:32]+ab.b),16)
        w.b+=ab.b
        for sb in range(32):
            for ch in (0,1):
                if alloc[sb][ch]: w.put(scf[sb][ch],6)
        for q in range(12):
            for sb in range(32):
                for ch in ((0,1) if sb<bd else (0,)):
                    if alloc[sb][ch]: w.put(smp[q][sb][ch],alloc[sb][ch]+1)
        return w.bytes(size)
    return build(mode), build(0)   # (as asked, stereo twin)
def make(path_joint,path_twin,sri,bri,ext,prot,n,seed):
    rng=random.Random(seed); j=bytearray(); t=bytearray()
    for i in range(n):
        pad=0 if (sri!=0 or i%7) else 1   # 44.1 kHz needs padding on some frames
        a,b=frame(rng,sri,bri,pad,1,ext,prot); j+=a; t+=b
    open(path_joint,'wb').write(j); open(path_twin,'wb').write(t)
if __name__=='__main__':
    import os; os.makedirs(sys.argv[1],exist_ok=True); os.chdir(sys.argv[1]); n=0
    for sri in range(3):
        for ext in range(4):
            for prot in (0,1):
                bri=14
                make(f'j_{SR[sri]}_ext{ext}_crc{prot}.mp1',f't_{SR[sri]}_ext{ext}_crc{prot}.mp1',sri,bri,ext,prot,120,1000*sri+10*ext+prot); n+=1
    print(n,'pairs')
