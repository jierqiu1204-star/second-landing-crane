"""Check the rendered geometry, sampled transforms and framing in the native project."""
import bpy as b,sys,math,csv,hashlib,json,os
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
from math import sin,cos,hypot,radians,degrees,pi
def run(path,dest):
 b.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 sc=b.context.scene;cam=sc.camera
 assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base,sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1,960,60,1,1920,1080,100)
 assert not b.data.libraries and not b.utils.blend_paths(absolute=False)
 assert sc.render.image_settings.color_depth=='16' and sc.render.image_settings.color_mode=='RGB'
 def get(prefix):return next(o for o in sc.objects if o.name.startswith(prefix))
 a,t,h,load,spin,drum,live,dead=map(get,['01 ·','02 ·','03 ·','Cargo •','Moving sheave','Hoist drum','Rope / live','Rope / return'])
 wheels=[o for o in sc.objects if o.name.startswith('Roller ')]
 assert len(wheels)==4
 def child(p,n):return next(x for x in p.children if x.name.startswith(n))
 def extent(o,i):return [op(v.co[i] for v in o.data.vertices)for op in [min,max]]
 rail=get('RUNNING RAIL')
 rail_z=extent(rail,2)[1];tyres=[extent(child(w,'Wheel tyre'),2)[0] for w in wheels]
 cable=extent(child(live,'Wire rope'),0)[1]
 groove=extent(get('Groove root'),0)[1];barrel=extent(get('Barrel'),0)[1]
 assert abs(min(tyres)+.06)<1e-6 and abs(cable+groove-.1)<1e-6
 assert abs(extent(child(load,'Rubber floor'),2)[0])<1e-7
 def ww(o):return o.matrix_world.translation
 st=[get('STATION '+n)for n in 'AB']
 # Geometric clearances in the working sections, in addition to the nominal wheel radius.
 # The landing and departure are vertical; the x,y sweeps of the entire contact envelope
 # can therefore be tested against the dimensions of each dock expressed in local axes.
 def verts(o):return [tuple(v.co) for v in o.data.vertices]
 tread=[[(x,z) for x,y,z in verts(child(w,'Wheel tyre'))] for w in wheels]
 head=max(abs(abs(y)-.243) for x,y,z in verts(rail) if z>rail_z-.004)
 flange=min(abs(y) for w in wheels for x,y,z in verts(child(w,'Wheel edge')))
 upper=max(z for label in ['Side bearings','Trolley / cross','Motor fins'] for x,y,z in verts(get(label)))+t.location.z
 lower=min(z for label in ['RUNNING RAIL','Lower lip','Bottom chord','Position lamps'] for x,y,z in verts(get(label)))
 gaps={'flange_side':(flange-head)*1000,'housing_below_beam':(lower-upper)*1000}
 for station,tag in zip(st,'AB'):
  for label,axis in [('guide',0),('stops',1)]:
   pins=child(station,tag+' / '+label)
   level=extent(pins,2)[1]+.00001
   size=0.
   for part in load.children:
    if part.type!='MESH':continue
    vertex=verts(part)
    for polygon in part.data.polygons:
     q=[vertex[k] for k in polygon.vertices]
     if min(v[2]for v in q)<level:size=max(size,max(abs(v[axis])for v in q))
   gaps[tag+'_'+label]=(min(abs(p[axis])for p in verts(pins))-size)*1000
 print('Clearance',gaps,flush=True)
 assert min(gaps.values())>1,gaps

 def ease(i,l,r):
  u=max(0.,min(1.,(i-l)/(r-l)));return u*u*(3-2*u)
 # millimetres except frame / angle / screen coordinates
 keys='frame swing_deg radius_mm box_floor_mm hoist_axis_mm drum_rad sheave_rad cable_mm takeup_mm wrap_error_mm tyre_gap_mm roll_err_mm rail_skew_mm pulley_gap_mm joint_mm lug_xy_mm target_dx_mm target_dz_mm box_x box_y framing_min attached_bottom_gap_mm camera_m_per_frame mesh_rolling_gap_mm'.split()
 rows=[];warn=[];v0=None;screen_min=1.;bad=[];badfr=[]
 for f in range(1,961):
  sc.frame_set(f)
  if f in [1,240,480,720,960]:print('Sample',f,flush=True)
  radius=t.location.x;az=degrees(a.matrix_world.to_euler('XYZ').z);bottom=ww(load).z
  hz=ww(h).z;length=ww(t).z-hz
  turn=drum.rotation_euler.y;up=-turn*.100;drift=1000*abs(2*length+up-9.44)
  expected=.1+1.62*ease(f,61,260)-1.3*ease(f,699,907)
  assert abs(az-60*ease(f,280,677))<.0002 and abs(bottom-expected)<.000006 and abs(radius-4-1.6*ease(f,328,622))<.000006,(f,az,bottom,radius)
  gap=max(abs(ww(w).z+r-rail_z) for w,r in zip(wheels,tyres))*1000
  mesh_gap=0.
  for w,ring in zip(wheels,tread):
   ang=w.rotation_euler.y;sn,cs=sin(ang),cos(ang)
   mesh_gap=max(mesh_gap,abs(ww(w).z-rail_z+min(z*cs-x*sn for x,z in ring))*1000)
  assert mesh_gap<.2,(f,mesh_gap)
  roll=max(abs((radius-4)+rr*w.rotation_euler.y) for w,rr in zip(wheels,tyres))*1000
  railoff=max(abs(abs(w.location.y)-.243)for w in wheels)*1000
  pg=max(abs(abs(z.location.x)-cable-groove)for z in [dead,live])*1000
  joint=max((ww(z)-V((0,0,z.scale.z))-h.matrix_world@V((z.location.x,0,0))).length for z in (dead,live))*1000
  lug=hypot(ww(load).x-ww(h).x,ww(load).y-ww(h).y)*1000
  target=st[int(f>480)]
  xy=hypot(ww(load).x-ww(target).x,ww(load).y-ww(target).y)*1000
  dz=(bottom-ww(target).z)*1000
  assert gap<.2 and roll<.02 and railoff<.2 and pg<.5 and joint<.5 and lug<1.0 and drift<.01 and dz>=-.005,(f,gap,roll,railoff,pg,joint,lug,drift,dz)
  if f<=61 or f>=907:assert xy<.005 and abs(dz)<.005
  if f>62 and f<906:assert dz>0,(f,dz)
  assert abs(hz-bottom-.58)<.000005 and abs(turn-2*spin.rotation_euler.y)<.0001
  if f in (1,960,480):
   bad+=[o.name for o in sc.objects if o.animation_data and any(not d.is_valid for d in o.animation_data.drivers)]
  pts=[project(sc,cam,load.matrix_world@V((x,y,z))) for x in [-.434,.434] for y in [-.297,.297]for z in [.0,.29]]
  uv=project(sc,cam,load.matrix_world@V((0,0,.135)))
  edge=min(min(u.x,1-u.x,u.y,1-u.y)for u in pts)
  if edge<0:badfr.append(f)
  speed=(ww(cam)-v0).length if v0 else 0.;v0=ww(cam).copy()
  screen_min=min(screen_min,edge)
  rows.append([f,az,radius*1000,bottom*1000,hz*1000,turn,spin.rotation_euler.y,length*1000,up*1000,drift,gap,roll,railoff,pg,joint,lug,xy,dz,uv.x,uv.y,edge,(hz-bottom-.58)*1000,speed,mesh_gap])
 assert not bad
 out={'source':path.name,'blender':b.app.version_string,'frames':len(rows),'frame_rate':sc.render.fps,'resolution':[1920,1080],'objects':len(sc.objects),'external_files':len(b.utils.blend_paths()),'render_engine':sc.render.engine,'samples':sc.cycles.samples,'invalid_drivers':bad,'outside_frame':badfr,'min_edge':round(screen_min,6),'clearance_mm':{k:round(v,6) for k,v in gaps.items()},'max_abs':{keys[k]:round(max(abs(r[k])for r in rows),8)for k in [9,10,11,12,13,14,15,21,22,23]},'initial':rows[0][:9],'end':rows[-1][:9],'approach_error_mm':rows[-1][16]}
 print('KINEMATICS',json.dumps(out,ensure_ascii=False)[:780],flush=True)
 with (dest/'trace.csv').open('w',newline='')as f:
  wr=csv.writer(f);wr.writerow(keys);wr.writerows([[r[0]]+[round(v,8)for v in r[1:]]for r in rows])
 (dest/'rig.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':
 directory=Path(__file__).resolve().parent
 import tempfile
 with tempfile.TemporaryDirectory() as temp:
  td=Path(temp)
  run(directory.parents[1]/'01_project'/'Second_Landing.blend',td)
  report=json.loads((td/'rig.json').read_text())
  assert report['frames']==960 and not report['outside_frame'] and not report['invalid_drivers']
  with (directory/'trace.csv').open() as a,(td/'trace.csv').open() as z:
   first=list(csv.reader(a));second=list(csv.reader(z))
  assert len(first)==len(second)==961 and first[0]==second[0] and all(x[0]==y[0]for x,y in zip(first,second))
  diff={key:max(abs(float(a[j])-float(z[j]))for a,z in zip(first[1:],second[1:])) for j,key in enumerate(first[0])}
  assert max(diff.values())<.02,diff
  print('TRACE OK',len(second)-1,'samples','max_delta_per_column',max(diff.values()),flush=True)
