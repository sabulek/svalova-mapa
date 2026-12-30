import atlas, json
from atlas import *
B='../../dl/relf/human-muscle-rig-female-head-muscles-1.2.0/human-muscle-rig.female'
RM=json.loads(open('../src/rigmap.js').read().split('RIGMAP = ')[1].rstrip(';\n'))
def prepare_f():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=B+'.complete.glb')
    meta=json.load(open(B+'.json')); cells={s['cell']:s for s in meta['structures']}
    for p in meta['patches']: cells[p['cell']]=next(s for s in meta['structures'] if s['id']==p['covering'])
    for o in bpy.data.objects:
        if o.type=='ARMATURE': o.data.pose_position='REST'
    bpy.context.view_layer.update(); V=[];F={};off=0
    src=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>200]
    for o in src:
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n=len(ev.vertices); co=arr(ev.vertices,'co',n*3).reshape(-1,3); mw=np.array(o.matrix_world); co=co@mw[:3,:3].T+mw[:3,3]
        ev.calc_loop_triangles(); tr=np.array([t.vertices[:] for t in ev.loop_triangles]); lo=np.array([t.loops[0] for t in ev.loop_triangles]); uv=arr(ev.uv_layers[0].data,'uv',len(ev.loops)*2).reshape(-1,2)
        c=np.floor(uv[lo,0]*512).astype(int); print(o.name,n,len(tr),co.min(0),co.max(0))
        for k in np.unique(c): F.setdefault(cells[k]['id'],[]).append((co,tr[c==k]))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    parts=[]
    for id,l in F.items():
        s=next(x for x in meta['structures'] if x['id']==id); vs=[];fs=[];n=0
        for co,t in l:
            u,inv=np.unique(t,return_inverse=True); vs.append(co[u]); fs.append(inv.reshape(-1,3)+n); n+=len(u)
        me=bpy.data.meshes.new(id); me.from_pydata(np.concatenate(vs).tolist(),[],np.concatenate(fs).tolist())
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(me); bm.free()
        o=bpy.data.objects.new(id,me); bpy.context.scene.collection.objects.link(o)
        m=RM.get(s['base']); lay=s['layer']; o['mid']='bone' if lay in('bones','shell') or 'galea' in id or 'auricle' in id or 'nasal' in id else 'fascia' if lay=='connective' else m or 'other'; o['side']={'left':'L','right':'R'}.get(s['side'],'M'); o['nm']=id
        n=len(me.vertices); co=arr(me.vertices,'co',n*3).reshape(-1,3).astype(float); sx=1 if o['side']!='R' else -1; t=np.zeros(n); d=np.tile([0,0,1.],(n,1))
        if o['mid'] in('bone','fascia'): t[:]=1
        elif n>20:
            e=arr(me.edges,'vertices',len(me.edges)*2,np.int32).reshape(-1,2); p=co-co.mean(0); _,_,Vv=np.linalg.svd(p[::max(1,n//4000)],full_matrices=False); q=p@Vv[0]; lo,hi=np.quantile(q,[.03,.97])
            A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); deg=np.asarray(A.sum(1)).ravel(); L=sp.diags(deg+1e-6)-A; D=np.where((q<lo)|(q>hi),1e6,0); u=np.clip(spl.spsolve((L+sp.diags(D)).tocsc(),D*(q>hi)+5e-7),0,1)
            dv=co[e[:,1]]-co[e[:,0]]; du=(u[e[:,1]]-u[e[:,0]])[:,None]; g=np.zeros((n,3)); w=dv*du/(np.sum(dv**2,1,keepdims=True)+1e-9); np.add.at(g,e[:,0],w); np.add.at(g,e[:,1],w)
            for _ in range(4): g=A@g+g; g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9
            d=g; f=FAN.get(o['mid'])
            if f:
                v=np.array(f[1],float); v[0]*=sx; v/=np.linalg.norm(v)
                if f[0]=='dir': d=np.tile(v,(n,1))
                else: pr=co@v; tg=co[pr>=np.quantile(pr,.985)].mean(0)+v*.015; d=tg-co; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
            if o['mid'] not in('abs','obl_ext','obl_int','transv','pec_up','pec_mid','pec_low','other','erector','serratus','rhomb','trap_up','trap_mid','trap_low','glute_max','delt_front','delt_side','delt_rear','neck'): sn=np.clip((q-q.min())/(np.ptp(q)+1e-9),0,1); t=np.clip(1-np.minimum(sn,1-sn)/.13,0,1)*.75
            if o['mid']=='abs':
                for z0 in(1.069,1.010,.947): t=np.maximum(t,np.exp(-((co[:,2]-z0-.10*np.abs(co[:,0])*np.sin(np.abs(co[:,0])*60))/.0035)**2)*.9)
            if o['mid']=='lats': t=np.clip((.085-np.abs(co[:,0]))/.03,0,1)*(co[:,2]<np.quantile(co[:,2],.62))
            b=BULK.get(o['mid'],0)/1000*.55
            if o['mid'].startswith('glute'): b*=1.6
            N=arr(me.vertices,'normal',n*3).reshape(-1,3).astype(float)
            for _ in range(5): N=A@N+N; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
            wv=np.sin(np.pi*u)**.8 if o['mid']!='abs' else np.ones(n)
            for _ in range(8): wv=(A@wv+wv)/(deg+1)
            N=np.nan_to_num(N); wv=np.nan_to_num(wv); bad=(~np.isfinite(u)).sum(); 
            if bad: print('nan',id,bad)
            co=co+N*(wv*b)[:,None]; me.vertices.foreach_set('co',co.astype(np.float32).ravel())
        for nm,val in(('fib',np.nan_to_num(d)),('ten',np.nan_to_num(np.c_[t,t,t]))): me.attributes.new(nm,'FLOAT_VECTOR','POINT').data.foreach_set('vector',val.astype(np.float32).ravel())
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
        if len(me.polygons)>50 and os.environ.get('SUB'): md=o.modifiers.new('s','SUBSURF'); md.levels=md.render_levels=1
        parts.append(o)
    return parts
