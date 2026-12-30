import bpy, bmesh, sys, os, math, json, re, numpy as np
import scipy.sparse as sp, scipy.sparse.linalg as spl
from load import *
from muscles_map import *
SRC='../../src/ecorche/model/ecorche.glb'
# bulk in mm
BULK=dict(pec_up=5,pec_mid=13,pec_low=9,delt_front=7,delt_side=11,delt_rear=9,bic_long=9,bic_short=8,brachialis=4,tri_long=8,tri_lat=8,tri_med=4,brachiorad=5,fore_flex=2.5,fore_ext=2.5,
 lats=8,trap_up=5,trap_mid=6,trap_low=5,teres_major=6,infra=5,abs=7,obl_ext=1.5,serratus=3,glute_max=8,glute_med=5,rec_fem=8,vas_lat=9,vas_med=9,bf_long=7,semiten=5,semimem=4,adduct=4,sartor=2,gas_med=7,gas_lat=7,soleus=3,tib_ant=3,scm=2,tfl=3)
# fan muscles: direction (L side) towards which the fibres converge; ('pt',dir) insertion = extreme vertices, ('dir',vec) constant
FAN={'bf_long':('dir',(.12,0,-1)),'semiten':('dir',(-.05,0,-1)),'semimem':('dir',(0,0,-1)),'gas_med':('dir',(.18,0,-1)),'gas_lat':('dir',(-.18,0,-1)),'pec_up':('pt',(1,0,0)),'pec_mid':('pt',(1,0,0)),'pec_low':('pt',(1,0,.6)),'delt_front':('pt',(0,0,-1)),'delt_side':('pt',(0,0,-1)),'delt_rear':('pt',(0,0,-1)),
 'lats':('pt',(.7,-.3,1)),'trap_low':('pt',(1,0,.5)),'glute_med':('pt',(.3,0,-1)),'glute_max':('dir',(.8,0,-.75)),'trap_mid':('dir',(1,0,.05)),
 'infra':('pt',(1,0,.5)),'obl_ext':('dir',(-.75,0,-.8)),'obl_int':('dir',(-.75,0,.6)),'transv':('dir',(1,0,0)),'abs':('dir',(0,0,1)),'rhomb':('dir',(.8,0,-.6)),'serratus':('dir',(-.8,0,-.45)),'glute_min':('pt',(.3,0,-1)),'subscap':('pt',(1,0,.5)),'supra':('pt',(1,0,0))}
IDS=None
def arr(col,attr,n,dt=np.float32):
    a=np.empty(n,dt); col.foreach_get(attr,a); return a
def prepare():
    obs=load(SRC); parts=[]
    for k,o in enumerate(obs):
        name=o.name.split('.')[0]; name=o.get('name',name); layer=o.get('layer','')
        o['mid']=mid(name,layer); o['side']=side(name); o['nm']=name
        me=o.data
        me.transform(o.matrix_world); o.parent=None; o.matrix_world.identity()
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bm.to_mesh(me); bm.free()
        me.shade_smooth() if hasattr(me,'shade_smooth') else None
        if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
        n=len(me.vertices); co=arr(me.vertices,'co',n*3).reshape(-1,3)
        ca=me.color_attributes[0]; m=len(ca.data)
        c=arr(ca.data,'color',m*4).reshape(-1,4)
        if ca.domain=='CORNER':
            li=arr(me.loops,'vertex_index',len(me.loops),np.int32); cc=np.zeros((n,4),np.float32); cc[li]=c; c=cc
        t=np.clip((c[:,1]/np.maximum(c[:,0],1e-4)-.25)/.5,0,1)
        if o['mid'] in('bone','fascia'): t[:]=1
        u=np.full(n,.5); d=np.tile([0,0,1.],(n,1)); sx=1 if o['side']!='R' else -1
        if o['mid']!='bone' and n>8:
            e=arr(me.edges,'vertices',len(me.edges)*2,np.int32).reshape(-1,2)
            p=co-co.mean(0); _,_,V=np.linalg.svd(p[::max(1,n//4000)],full_matrices=False); s=p@V[0]
            lo,hi=np.quantile(s,[.03,.97])
            w=np.r_[np.ones(len(e)*2)]; A=sp.coo_matrix((w,(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr()
            L=sp.diags(np.asarray(A.sum(1)).ravel()+1e-6)-A
            D=np.where((s<lo)|(s>hi),1e6,0); u=spl.spsolve((L+sp.diags(D)).tocsc(),D*(s>hi)+1e-6*.5); u=np.clip(u,0,1)
            # gradient per vertex from edges
            dv=co[e[:,1]]-co[e[:,0]]; du=(u[e[:,1]]-u[e[:,0]])[:,None]; g=np.zeros((n,3)); q=dv*du/(np.sum(dv**2,1,keepdims=True)+1e-9)
            np.add.at(g,e[:,0],q); np.add.at(g,e[:,1],q)
            for _ in range(6): g=A@g+g; g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
            d=g
            f=FAN.get(o['mid'])
            if f:
                v=np.array(f[1],float); v[0]*=sx; v/=np.linalg.norm(v)
                if f[0]=='dir': d=np.tile(v,(n,1))
                else:
                    pr=co@v; tgt=co[pr>=np.quantile(pr,.985)].mean(0)+v*.015; d=tgt-co; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
            b=BULK.get(o['mid'],0)/1000
            if b:
                N=arr(me.vertices,'normal',n*3).reshape(-1,3).copy()
                for _ in range(8): N=A@N+N; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
                wv=(np.sin(np.pi*u)**.8)*(1-t)
                if o['mid']=='abs': wv=np.ones(n)
                for _ in range(12): wv=(A@wv+wv)/(np.asarray(A.sum(1)).ravel()+1)
                co=co+N*(wv*b)[:,None]; me.vertices.foreach_set('co',co.astype(np.float32).ravel())
        for nm,val in(('fib',d),('ten',np.c_[t,t,t])):
            a=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',val.astype(np.float32).ravel())
        if o['mid']=='abs':
            zz=co[:,2]; x=np.abs(co[:,0]); tt=np.zeros(n)
            for z0 in(1.160,1.096,1.027): tt=np.maximum(tt,np.exp(-((zz-z0-.10*x*np.sin(x*60))/.0035)**2)*.9)
            me.attributes['ten'].data.foreach_set('vector',np.c_[tt,tt,tt].astype(np.float32).ravel())
        if o['mid']=='obl_ext':
            ts=t.copy()
            for _ in range(60): ts=(A@ts+ts)/(np.asarray(A.sum(1)).ravel()+1)
            bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
            kill=[f for f in bm.faces if f.calc_center_median().y<0.03 and abs(f.calc_center_median().x)<.115 and np.mean([ts[v.index] for v in f.verts])>.42]
            ks=set(f.index for f in kill); m2=me.copy(); b2=bmesh.new(); b2.from_mesh(m2)
            bmesh.ops.delete(b2,geom=[f for f in b2.faces if f.index not in ks],context='FACES')
            for v in b2.verts: v.co.y+=.011
            tl=b2.verts.layers.float_vector['ten']
            for v in b2.verts: v[tl]=(1,1,1)
            b2.to_mesh(m2); b2.free(); o2=bpy.data.objects.new('apo',m2); bpy.context.scene.collection.objects.link(o2); o2['mid']='fascia'; o2['side']=o['side']; o2['nm']='Linea semilunaris'; parts.append(o2)
            bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(me); bm.free()
        if o['mid']=='pec_mid': # lowest sternocostal fibres belong to the lower part
            pr=co@np.array([sx,0,0]); tg=co[pr>=np.quantile(pr,.985)].mean(0)
            def low(c): 
                return math.atan2(tg[2]-c[2],abs(tg[0]-c[0])+1e-6)>math.radians(30)
            m2=me.copy(); keep={}
            for mm,flag in((me,False),(m2,True)):
                b2=bmesh.new(); b2.from_mesh(mm); bmesh.ops.delete(b2,geom=[f for f in b2.faces if low(f.calc_center_median())!=flag],context='FACES'); b2.to_mesh(mm); b2.free()
            o2=bpy.data.objects.new('peclow',m2); bpy.context.scene.collection.objects.link(o2); o2['mid']='pec_low'; o2['side']=o['side']; o2['nm']='Abdominal part (lower fibres)'; parts.append(o2)
        me.update(); parts.append(o)
    pts=np.concatenate([arr(o.data.vertices,'co',len(o.data.vertices)*3).reshape(-1,3) for o in parts if o['mid'] in('lats','trap_low','erector','fascia')]); pts=pts[np.abs(pts[:,0])<.02]
    zs=np.arange(.93,1.24,.01); ys=[pts[(np.abs(pts[:,2]-z)<.012)&(pts[:,1]>0)][:,1].max(initial=0)-.009 for z in zs]
    V=[(x,y,z) for z,y in zip(zs,ys) for x in(-.007,.007)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(zs)-1)]
    me=bpy.data.meshes.new('mid'); me.from_pydata(V,[],F); o=bpy.data.objects.new('mid',me); bpy.context.scene.collection.objects.link(o); o['mid']='fascia'; o['side']='M'; o['nm']='Thoracolumbar midline'
    for nm in('fib','ten'):
        a=me.attributes.new(nm,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.tile([0,0,1] if nm=='fib' else [1,1,1],len(V)).astype(np.float32))
    parts.append(o)
    return parts
def mats():
    M={}
    m=bpy.data.materials.new('clay'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.62,.62,.62,1); b.inputs['Roughness'].default_value=.42; b.inputs['Specular IOR Level'].default_value=.35; M['clay']=m
    def em(nm,build):
        m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0],out.inputs[0]); nt.links.new(build(nt),e.inputs[0]); M[nm]=m
    def at(n):
        def f(nt):
            a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name=n; 
            v=nt.nodes.new('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(.5,.5,.5); v.inputs[2].default_value=(.5,.5,.5); nt.links.new(a.outputs['Vector'],v.inputs[0]); return v.outputs[0]
        return f
    em('fib',at('fib')); em('ten',at('ten'))
    def oid(nt):
        a=nt.nodes.new('ShaderNodeObjectInfo'); return a.outputs['Color']
    em('id',oid)
    return M
def grab(path):
    im=bpy.data.images.load(path); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1]
def render(parts,M,name,samples=48,which=('clay','id','fib','ten')):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.render.film_transparent=True; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='32'
    s.view_settings.view_transform='Raw'; out={}
    s.cycles.use_adaptive_sampling=True
    for i,o in enumerate(parts): o.color=(((i+1)%256)/255,((i+1)//256)/255,0,1)
    for w in which:
        for o in parts: o.data.materials.clear(); o.data.materials.append(M[w])
        fl=w!='clay'; s.cycles.samples=1 if fl else samples; s.cycles.use_denoising=not fl; s.cycles.filter_width=.01 if fl else 1.4; s.cycles.max_bounces=0 if fl else 3
        p=f'/tmp/{name}_{w}.exr'; s.render.filepath=p; bpy.ops.render.render(write_still=True); out[w]=grab(p)
    idx=np.rint(out['id'][...,0]*255).astype(int)+256*np.rint(out['id'][...,1]*255).astype(int); idx[out['id'][...,3]<.5]=0
    return dict(lum=out['clay'][...,:3].mean(-1),a=out['clay'][...,3],obj=idx,fib=out['fib'][...,:3]*2-1,ten=out['ten'][...,0]*2-1)
def lights(sg):
    light((-1.7,sg*2.4,2.9),95,1.0); light((2.2,sg*1.8,1.4),26,1.6); light((0,-sg*2.0,2.4),60,1.2)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.28; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
