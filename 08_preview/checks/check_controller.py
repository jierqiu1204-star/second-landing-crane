"""Cold-open both project files, exercise the bone controls in memory and compare all placed objects.
Run in Blender background mode. No network, file edits or saved changes in the source projects.
"""
import bpy as b,sys,math,numpy as np,time,json,hashlib
from pathlib import Path
from mathutils import Vector
script=Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for block in iter(lambda:f.read(524288),b''):h.update(block)
 return h.hexdigest()
def load(p):
 b.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 s=b.context.scene
 assert not b.data.libraries and not b.utils.blend_paths() and not b.data.texts
 assert not b.data.images or all(im.source in ['GENERATED','VIEWER'] or im.packed_file for im in b.data.images)
 assert not any(o.library for o in s.objects)
 assert all(f.filepath in ('<builtin>','') or f.packed_file for f in b.data.fonts)
 assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,960,60,1)
 assert s.camera and s.camera.type=='CAMERA' and s.camera.animation_data
 assert s.render.filepath=='//../04_render/S01/SL_' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
 assert s.render.image_settings.color_depth=='16' and s.render.image_settings.color_mode=='RGB'
 assert s.render.engine=='CYCLES' and s.cycles.samples==16 and s.view_settings.view_transform=='AgX'
 assert not s.rigidbody_world and not b.data.particles
 assert not any(md.type in ('FLUID','CLOTH','SOFT_BODY','NODES')for x in s.objects for md in x.modifiers)
 return s
def get(s,p):return next(o for o in s.objects if o.name.startswith(p))
def meshes(s):
 # Do not assume identical geometry from object transforms alone.
 h=hashlib.sha256();polys=0
 for o in sorted(s.objects,key=lambda q:q.name):
  if o.type not in ('MESH','CURVE','FONT'):continue
  h.update(o.name.encode('utf8'));h.update(b'\x00')
  if o.type=='MESH':
   me=o.data;polys+=len(me.polygons)
   for series,key,n,dtype in [(me.vertices,'co',3,'<f4'),(me.loops,'vertex_index',1,'<i4'),(me.polygons,'material_index',1,'<i4')]:
    z=np.empty(len(series)*n,dtype=dtype);series.foreach_get(key,z);h.update(z.tobytes())
  elif o.type=='FONT':h.update(o.data.body.encode('utf8'))
  else:
   for sp in o.data.splines:
    for v in (sp.bezier_points if sp.type=='BEZIER'else sp.points):h.update(np.array(tuple(v.co),'<f4').tobytes())
  for m in o.data.materials:h.update(m.name.encode('utf8'))
 return (h.hexdigest(),polys,len(b.data.materials))
def transform(s):
 a=np.empty(len(s.objects)*16,dtype=np.float32);s.objects.foreach_get('matrix_world',a)
 return a.reshape(-1,16)
def extras(s):
 cam=s.camera.data
 return (cam.lens,cam.dof.aperture_fstop,get(s,'Dock B | ready').data.energy,*[b.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value for n in ['Pilot','Lime']])
def valid(s):
 return not any(o.animation_data and any(not d.is_valid for d in o.animation_data.drivers)for o in s.objects)
def exercise(s,arm):
 sc=b.context.view_layer
 def at(f):
  s.frame_set(f);sc.update()
 at(480)
 cargo=get(s,'Cargo •');wheel=get(s,'Roller ');spool=get(s,'Hoist drum');wire=get(s,'Rope / live')
 tests={}
 for bone,prop,q,change in [('SLEW','rotation_euler',2,.035),('TRAVEL','location',0,.083),('HOIST','location',2,.042)]:
  pb=arm.pose.bones[bone]
  start=cargo.matrix_world.translation.copy()
  roll=wheel.rotation_euler.y;drum=spool.rotation_euler.y;length=wire.scale.z
  z=getattr(pb,prop)[q]
  getattr(pb,prop)[q]=z+change
  sc.update()
  end=cargo.matrix_world.translation.copy()
  if bone=='SLEW':
   expected=Vector((math.cos(change)*start.x-math.sin(change)*start.y,math.sin(change)*start.x+math.cos(change)*start.y,start.z))
  elif bone=='TRAVEL':
   expected=start+(get(s,'01 ·').matrix_world.to_3x3()@Vector((change,0,0)))
   assert abs((wheel.rotation_euler.y-roll)*.060-change)<2e-6
  else:
   expected=start+Vector((0,0,change))
   assert abs((spool.rotation_euler.y-drum)*.100+2*change)<2e-6 and abs((wire.scale.z-length)+change)<2e-6
  err=(expected-end).length
  print('EDIT',bone,'delta',change,'response_error_m',err,flush=True)
  assert err<4e-6 and (end-start).length>.015 and valid(s)
  tests[bone]=dict(input_change=change,unit='rad' if prop=='rotation_euler' else 'm',cargo_error_m=err)
  getattr(pb,prop)[q]=z;sc.update()
  assert (cargo.matrix_world.translation-start).length<4e-6
 at(1)
 return tests
def run(root):
 p=root/'01_project'/'Second_Landing.blend';q=root/'03_cache'/'Baked.blend'
 s=load(p);source=meshes(s);rig=get(s,'CRANE | Pose')
 assert rig.type=='ARMATURE' and list(rig.pose.bones.keys())==['SLEW','TRAVEL','HOIST']
 assert len([o for o in s.objects if o.type=='CAMERA'])==1
 tests=exercise(s,rig)
 oldNames=[o.name for o in s.objects if o!=rig]
 pick=[list(s.objects.keys()).index(n) for n in oldNames]
 drivers=sum(len(o.animation_data.drivers) for o in s.objects if o.animation_data)
 assert drivers>=10
 refs=[];extra=[];err0=0;peak=(0,0);err_raw=0;details=[];dg=b.context.evaluated_depsgraph_get()
 configs={}
 for n in ('SLEW','TRAVEL','HOIST'):
  pbone=rig.pose.bones[n];configs[n]={'parent':pbone.parent.name if pbone.parent else '','position_locked':list(pbone.lock_location),'rotation_locked':list(pbone.lock_rotation)}
 camera=set()
 for f in range(1,961):
  s.frame_set(f)
  assert valid(s)
  refs.append(transform(s)[pick]);extra.append(extras(s))
  camera.add(tuple(s.camera.matrix_world.translation))
  rig_eval=rig.evaluated_get(dg)
  for x,k in [('02 ·','TRAVEL'),('03 ·','HOIST')]:
   obj=get(s,x);bone=rig_eval.pose.bones[k]
   old=(rig.matrix_world @ rig.pose.bones[k].head-obj.matrix_world.translation).length
   err_raw=max(err_raw,old)
   delta=(rig_eval.matrix_world @ bone.head-obj.evaluated_get(dg).matrix_world.translation).length
   if delta>err0:peak=(f,k,tuple(bone.head),tuple(obj.matrix_world.translation))
   if delta>=6e-6 and len(details)<3:details.append((f,k,tuple(bone.head),tuple(obj.matrix_world.translation)))
   err0=max(err0,delta)
  if not f%120:time.sleep(.05)
 print('Camera samples',len(camera),'origins',err0,err_raw,peak,details,flush=True)
 print('CONTROL INPUT',len(oldNames),'placed objects',drivers,'drivers',len(camera),'camera positions',flush=True)
 s=load(q);assert meshes(s)==source
 assert not any(o.constraints or (o.animation_data and o.animation_data.drivers)for o in s.objects)
 assert set(s.objects.keys())==set(oldNames)
 indices=[list(s.objects.keys()).index(n) for n in oldNames]
 maxdiff=0;lights=0
 for f in range(1,961):
  s.frame_set(f)
  maxdiff=max(maxdiff,float(np.max(abs(transform(s)[indices]-refs[f-1]))))
  lights=max(lights,max(abs(i-j) for i,j in zip(extras(s),extra[f-1])))
  if f%120==0:time.sleep(.05)
 print('Compared',maxdiff,lights,flush=True)
 assert len(camera)==960 and err0<6e-6
 moving=[o.name for o in s.objects if o.animation_data and o.animation_data.action]
 assert len(moving)>=53 and maxdiff<.00002 and lights<.00001
 print('BAKE',len(oldNames),len(moving),maxdiff,lights,flush=True)
 print('MESH',source[0],source[1],source[2],flush=True)
 result=dict(blender=b.app.version_string,source_sha256=sha(p),replay_sha256=sha(q),frames=960,animated=moving,matrix_checks=len(oldNames)*960,peak_error=maxdiff,other_channels_peak=lights,other_channels='lens, aperture, dock B key light, pilot and arrival indicators',drivers_in_replay=0,drivers_in_master=drivers,camera_positions=len(camera),mesh_material_hash=source[0],polygons=source[1],materials=source[2],controls=configs,edit_probes=tests,max_bone_origin_error_m=err0,external_files=0,scope='Every object except the non-rendered control armature. The baked copy stores the resulting placements.')
 return result
if __name__=='__main__':
 run(script.parents[1])
