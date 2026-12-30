# export: python export.py fin m   /  fz z
import sys,json,numpy as np
from PIL import Image
sys.path.insert(0,'.'); import comp
src,sex=sys.argv[1:3]; only=sys.argv[3:] ; out='../site/img/telo'; import os; os.makedirs(out,exist_ok=True)
IDS=['','bone','fascia','other']+[l.strip() for l in open('./ids.txt')]
for v in('front','back'):
  for l in('sup','deep'):
    if only and f'{v}_{l}' not in only: continue
    z=np.load(f'{src}/r_{v}_{l}.npz'); L,t,a,s=comp.shade(z,v); ob=z['obj']; nm=[str(x) for x in z['names']]
    lut=np.array([IDS.index(n) if n in IDS else 3 for n in nm]); bad=sorted({n for n in nm if n not in IDS})
    ident=lut[ob]; ident[a<.35]=0
    H,W=ob.shape; h,w=2400,int(round(W*2400/H/16))*16
    g=lambda x,s:np.asarray(Image.fromarray(np.clip(x*255,0,255).astype('uint8')).resize(s,Image.LANCZOS))
    A=np.zeros((h+h//2,w),'uint8'); A[:h]=g(L/1.2,(w,h)); A[h:,:w//2]=g(t,(w//2,h//2)); A[h:,w//2:]=g(a,(w//2,h//2))
    Image.fromarray(A).save(f'{out}/{sex}-{v}-{l}.webp',quality=86,method=6)
    I=np.asarray(Image.fromarray(ident.astype('uint8')).resize((w,h),Image.NEAREST)); Image.fromarray(I*4).save(f'{out}/{sex}-{v}-{l}-id.png',optimize=True)
    print(sex,v,l,w,h,'neznámé',bad,'chybí', [i for i in IDS[4:] if (I==IDS.index(i)).sum()<60] if l=='deep' else '',os.path.getsize(f'{out}/{sex}-{v}-{l}.webp')//1000,os.path.getsize(f'{out}/{sex}-{v}-{l}-id.png')//1000)
