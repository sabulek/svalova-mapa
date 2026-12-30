from atlas import *
v=sys.argv[1]; deep=sys.argv[2]=='deep'; H=int(sys.argv[3]); S=int(sys.argv[4])
DEEP=set('pec_up pec_mid pec_low delt_front delt_side delt_rear trap_up trap_mid trap_low lats glute_max glute_med obl_ext rec_fem sartor bic_long bic_short tri_long bf_long semiten gas_med gas_lat tfl teres_major scm'.split())
P=prepare(); vis=[]
for o in P:
    hide=deep and (o['mid'] in DEEP or (o['mid']=='fascia' and re.search('lumbar|iliotib|Linea',o['nm'])) or 'erratus posterior' in o['nm'])
    o.hide_render=bool(hide)
cam(v,(int(H*.40),H),1.80,.875); lights(-1 if v=='front' else 1)
r=render(P,mats(),v+sys.argv[2],S)
names=['']+[o['mid'] for o in P]; sides=['']+[o['side'] for o in P]
np.savez(f'./fin/r_{v}_{sys.argv[2]}.npz',names=names,sides=sides,nm=['']+[o['nm'] for o in P],**r)
