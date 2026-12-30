import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
def lic(obj,vx,vy,L=16,seed=1,scale=1.0):
    h,w=obj.shape; rng=np.random.default_rng(seed); n=rng.random((h,w)).astype(np.float32)
    if scale>1: n=nd.gaussian_filter(n,scale*.45); 
    n=(n-n.mean())/n.std()
    Y,X=np.mgrid[0:h,0:w].astype(np.float32); acc=n.copy(); cnt=np.ones_like(n)
    for sg in(1,-1):
        x,y=X.copy(),Y.copy(); ok=obj>0; pv=(vx,vy)
        for k in range(L):
            xi=np.clip(x.round().astype(int),0,w-1); yi=np.clip(y.round().astype(int),0,h-1)
            x=x+sg*vx[yi,xi]; y=y+sg*vy[yi,xi]
            xi=np.clip(x.round().astype(int),0,w-1); yi=np.clip(y.round().astype(int),0,h-1)
            ok=ok&(obj[yi,xi]==obj); acc+=np.where(ok,n[yi,xi],0); cnt+=ok
    return acc/np.sqrt(cnt)
def shade(z,view):
    obj=z['obj']; names=np.array(z['names']); lum=np.nan_to_num(z['lum']); a=z['a']; ten=np.clip(z['ten'],0,1)
    H=obj.shape[0]; k=H/2400
    f=z['fib']; vx=f[...,0]*(1 if view=='front' else -1); vy=-f[...,2]; m=np.hypot(vx,vy); m[m<1e-3]=1; vx=vx/m; vy=vy/m; fore=np.clip(np.hypot(f[...,0],f[...,2])*1.6,0,1)
    mus=~np.isin(names,['','bone'])[obj]
    s=lic(obj,vx,vy,int(26*k),1,1.6*k)*.65+lic(obj,vx,vy,int(40*k),2,3.2*k)*.5
    s=np.clip(s,-2.2,2.2)
    L=lum/np.quantile(lum[a>.9],.985); L=np.clip(L,0,1.25)**.8
    amp=.105*mus*fore*(1-.45*ten)
    L=L*(1+amp*s)
    # ink lines
    e=np.zeros(obj.shape)
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        d=obj!=np.roll(obj,(dy,dx),(0,1)); e=np.maximum(e,d)
    ink=np.clip(nd.gaussian_filter(e,1.0*k)*1.9,0,1)
    L=L*(1-.72*ink)
    return np.clip(L,0,1.2),ten,a,s
def color(L,ten,a,obj,names,hl=None,base=(.60,.17,.13)):
    n=np.array(names); bone=(n=='bone')[obj]; fas=(n=='fascia')[obj]
    mu=np.array(base); iv=np.array([.93,.87,.76])
    c=mu*(1-ten[...,None])+iv*ten[...,None]; c[bone]=(.90,.85,.74); c[fas]=(.86,.80,.72)
    if hl:
        for k,col in hl.items():
            q=(n==k)[obj]; c[q]=np.array(col)*(1-.35*ten[q][:,None])+iv*.35*ten[q][:,None]
    g=L[...,None]; o=np.where(g<.8,c*g/.8,c+(1-c)*(g-.8)*.9)
    return np.clip(o,0,1)
if __name__=='__main__':
    ims=[]
    for v,l in(('front','sup'),('back','sup'),('front','deep'),('back','deep')):
        try: z=np.load(f'r_{v}_{l}.npz')
        except FileNotFoundError: continue
        L,t,a,s=shade(z,v); c=color(L,t,a,z['obj'],z['names']); bg=np.array([.055,.06,.075]); c=c*a[...,None]+bg*(1-a[...,None]); ims.append((c*255).astype('uint8'))
    Image.fromarray(np.hstack(ims)).save('p.png')
