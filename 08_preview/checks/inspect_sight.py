"""First-hit visibility across the continuous shot. Read-only when run from the delivery."""
import bpy as b,sys,json,csv,time,collections,math
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
def run(project):
 b.ops.wm.open_mainfile(filepath=str(project),load_ui=False,use_scripts=False)
 s=b.context.scene
 cam=s.camera
 payload=next(o for o in s.objects if o.name.startswith('Cargo •'))
 probes=[V((x,y,.132))for y in (-.18,0,.18) for x in (-.30,0,.30)]
 def is_box(obj):
  while obj:
   if obj.original==payload: return True
   obj=obj.parent
  return False
 rows=[];blocking=collections.Counter()
 for frame in range(1,961):
  s.frame_set(frame)
  dg=b.context.evaluated_depsgraph_get()
  eye=cam.matrix_world.translation;hits=0;obstructions=[]
  for q in probes:
   goal=payload.matrix_world@q
   delta=goal-eye
   did,pos,n,poly,o,matrix=s.ray_cast(dg,eye,delta.normalized(),distance=delta.length+.0001)
   if did and is_box(o):hits+=1
   else:
    label=o.name if o else 'miss'
    blocking[label]+=1;obstructions.append(label)
  center=world_to_camera_view(s,cam,payload.matrix_world@probes[4])
  assert 0<center.x<1 and 0<center.y<1 and center.z>cam.data.clip_start
  rows.append([frame,hits,round(center.x,7),round(center.y,7),round(center.z,5),' / '.join(sorted(set(obstructions)))])
  if not frame%120:
   print('SIGHT',frame,rows[-1][:5],flush=True)
   time.sleep(.10)
 failed=[n for n,v,*rest in rows if v==0]
 stats={'frames':len(rows),'rays_per_frame':9,'probe_positions':'cargo local x -0.30/0/+0.30 m, y -0.18/0/+0.18 m, z 0.132 m','all_rays':9*len(rows),'rays_first_hit_cargo':sum(r[1]for r in rows),'min_visible':min(r[1]for r in rows),'fully_blocked':failed,'other_first_hits':dict(blocking)}
 print('VISIBILITY',json.dumps(stats,ensure_ascii=False)[:600],flush=True)
 return rows,stats

if __name__=='__main__':
 rows,metrics=run(Path(__file__).resolve().parents[2]/'01_project/Second_Landing.blend')
 assert len(rows)==960 and not metrics['fully_blocked']
