import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math; from lib import *; import props
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles')
M=mat('Palette',*make_palette()); c=coll('Kit'); x=y=0; row=0; tot=0
W=74
for n,f in props.P.items():
    b=Build(); f(b); me=b.mesh(n,M); t=tris(me); tot+=t
    xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]; w=max(xs)-min(xs)
    s=1 if max(w,max(zs)-min(zs))>3 else 2
    if x+w*s>W: x=0; y+=13; 
    o=link(n,me,c,(x-min(xs)*s,y,-min(zs)*s),0); o.scale=(s,)*3; x+=w*s+1.2; print(n,t,[round(max(a)-min(a),1) for a in(xs,ys,zs)])
print('TOTAL',tot,len(props.P))
b=Build(); b.box((37,40,-.3),(400,400,.3),'grey'); link('g',b.mesh('g',M),c)
w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.65,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
lamp((0,-30,60),45000,(1,.9,.75),kind='AREA',target=(37,30,0),size=30)
cycles(40,(1600,1200)); shoot(ROOT+'/previews/props.png',(37,-62,66),(37,y/2-3,0),40)
