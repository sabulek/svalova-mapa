import bpy, sys, numpy as np, math
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o.type=='MESH']
def cam(view, size=(1100,2400), h=1.86, cy=0.88, cx=0):
    s=bpy.context.scene
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o)
    c.type='ORTHO'; c.ortho_scale=h
    d=5 if view=='front' else -5
    o.location=(cx,-d,cy); o.rotation_euler=(math.pi/2,0,0 if view=='front' else math.pi)
    s.camera=o; s.render.resolution_x,s.render.resolution_y=size
    return o
def light(loc,e,size,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc
    from mathutils import Vector
    o.rotation_euler=(Vector((0,0,.95))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
