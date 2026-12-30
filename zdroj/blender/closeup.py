from atlas import *
import comp
from PIL import Image
# id: (azimuth deg [0=front,180=back, + = from body's left], elevation, layer, pad)
C=dict(pec_up=(12,0,'s'),pec_mid=(12,0,'s'),pec_low=(12,-5,'s'),pec_minor=(15,0,'d'),delt_front=(25,8,'s'),delt_side=(88,8,'s'),delt_rear=(160,8,'s'),
trap_up=(180,12,'s'),trap_mid=(180,5,'s'),trap_low=(180,0,'s'),bic_long=(15,0,'s'),bic_short=(0,0,'s'),brachialis=(35,0,'d'),coracobr=(0,0,'d'),brachiorad=(20,0,'s'),
tri_long=(180,0,'s'),tri_lat=(150,0,'s'),tri_med=(185,0,'d'),lats=(165,0,'s'),teres_major=(180,0,'s'),infra=(175,0,'d'),supra=(175,25,'d'),subscap=(0,0,'x'),rhomb=(180,0,'d'),
erector=(180,0,'d'),ql=(180,0,'q'),abs=(0,0,'s'),obl_ext=(35,0,'s'),obl_int=(35,0,'d'),transv=(35,0,'t'),serratus=(60,0,'d'),glute_max=(165,0,'s'),glute_med=(125,5,'m'),glute_min=(125,5,'d'),hip_rot=(175,0,'d'),tfl=(50,0,'s'),
rec_fem=(5,0,'s'),vas_lat=(50,0,'s'),vas_med=(-15,0,'s'),vas_int=(5,0,'v'),bf_long=(165,0,'s'),bf_short=(160,0,'d'),semiten=(185,0,'s'),semimem=(190,0,'d'),adduct=(0,0,'d'),gracilis=(-20,0,'s'),sartor=(5,0,'s'),iliopsoas=(0,0,'i'),
gas_med=(185,0,'s'),gas_lat=(172,0,'s'),soleus=(170,0,'d'),tib_ant=(20,0,'s'),fibular=(90,0,'s'),calf_deep=(180,0,'c'),scm=(40,0,'s'),neck=(140,0,'d'),levator=(150,5,'d'),fore_flex=(-10,0,'s'),fore_ext=(165,0,'s'))
D=set('pec_up pec_mid pec_low delt_front delt_side delt_rear trap_up trap_mid trap_low lats glute_max glute_med obl_ext rec_fem sartor bic_long bic_short tri_long bf_long semiten gas_med gas_lat tfl scm'.split())
X={'s':set(),'m':{'glute_max','tfl'},'d':D|{'teres_major'},'v':D|{'vas_med'},'x':D|{'pec_minor','serratus','coracobr','bic_long','bic_short','ribs'},'q':D|{'erector'},'t':D|{'obl_int'},'i':D|{'abs','obl_int','transv'},'c':D|{'soleus'}}
todo=sys.argv[1].split(','); 
if todo==['all']: todo=list(C)
if len(sys.argv)>2: i,n=map(int,sys.argv[2].split('/')); todo=todo[i::n]
P=prepare(); M=mats(); W=int(os.environ.get('W',900)); SP=int(os.environ.get('SP',32))
from mathutils import Vector
s=bpy.context.scene; c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); c.type='ORTHO'; s.camera=co; s.render.resolution_x=s.render.resolution_y=W
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=.3; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
names=['']+[o['mid'] for o in P]
for id in todo:
    az,el,lay=C[id]; hid=X[lay]-{id}
    for o in P:
        o.hide_render=bool(o['mid'] in hid or (lay not in 'sm' and ((o['mid']=='fascia' and re.search('lumbar|iliotib|Linea',o['nm'])) or 'erratus posterior' in o['nm'])) or (lay=='m' and 'ilio' in o['nm'] and o['mid']=='fascia') or (id=='subscap' and o['mid'] in('bone','other') and re.search('intercostal|rib|sternum|clavicle|costal|vertebra|xiph|manub',o['nm'],re.I)))
    a=math.radians(az); e=math.radians(el); d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    pts=np.concatenate([arr(o.data.vertices,'co',len(o.data.vertices)*3).reshape(-1,3) for o in P if o['mid']==id and (o['side']!='R' or id in('abs','trap_up','trap_mid','trap_low','erector','rhomb'))])
    rot=d.to_track_quat('Z','Y'); R=np.array(rot.to_matrix()); q=pts@R; mid_=(q.min(0)+q.max(0))/2; ext=(q.max(0)-q.min(0))[:2].max()
    c.ortho_scale=ext*1.28; cen=Vector(R@mid_); co.location=cen+d*5; co.rotation_euler=rot.to_euler()
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    up=Vector((0,0,1)); rt=Vector(R[:,0])
    for v,en,sz in((d*2.4-rt*1.6+up*2,85,1.0),(d*1.8+rt*2.1+up*.3,24,1.6),(-d*2+up*1.6,60,1.2)):
        light(cen+v,en,sz); l=bpy.data.objects[-1]
        l=[o for o in bpy.data.objects if o.type=='LIGHT'][-1]; l.rotation_euler=(cen-l.location).to_track_quat('-Z','Y').to_euler()
    z=render(P,M,'cu_'+id,SP); f=z['fib']; z['fib']=np.dstack([f@R[:,0],f@R[:,0]*0,f@R[:,1]]); z['names']=names
    comp_k=1
    L,t,al,_=comp.shade(z,'front')
    mid=np.array(names)[z['obj']]; img=comp.color(L,t,al,z['obj'],names,{id:(.86,.13,.09)},base=(.50,.40,.37)); bg=np.array([.075,.082,.10]); img=img*al[...,None]+bg*(1-al[...,None])
    Image.fromarray((img*255).astype('uint8')).save(f'cu/{id}.png'); print('ok',id,(mid==id).mean(),flush=True)
