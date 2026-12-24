"""Validate the complete delivery with the Python 3 standard library. All source files are read-only."""
from pathlib import Path, PurePosixPath
import csv,struct,hashlib,json,time,wave,sys,re,zipfile

def need(ok,msg):
 if not ok:raise ValueError(msg)
def file_path(root,rel):
 p=PurePosixPath(rel)
 need(not p.is_absolute() and '..' not in p.parts and '\\' not in rel and p.as_posix()==rel,rel)
 dest=root/rel
 need(root in dest.resolve().parents and dest.is_file() and not dest.is_symlink(),rel)
 return dest
def sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for block in iter(lambda:f.read(1<<20),b''):h.update(block)
 return h.hexdigest()

def verify(root):
 root=root.resolve()
 listing=file_path(root,'manifest.json')
 meta=json.loads(listing.read_text(encoding='utf8'))
 need(meta['application']=='Blender 5.3.1' and meta['frames']==[1,960] and meta['fps']==60 and meta['duration_s']==16 and meta['resolution']==[1920,1080],'settings')
 need(meta['file_count_excluding_manifest_and_hash_list']==len(meta['files']),'inventory count')
 inventory={o['path']:o for o in meta['files']}
 need(len(inventory)==len(meta['files']),'duplicate inventory path')
 hashes={}
 for line in file_path(root,'SHA256SUMS').read_text(encoding='utf8').splitlines():
  digest,k=line.split('  ',1)
  need(k not in hashes and re.fullmatch('[0-9a-f]{64}',digest),k)
  hashes[k]=digest
 need(set(hashes)==set(inventory)|{'manifest.json'},'hash list')
 need(hashes['manifest.json']==sha(listing),'manifest digest')
 required={'01_project/Second_Landing.blend','02_assets/Assets.md','03_cache/Baked.blend','03_cache/Mechanical_parameters.csv','03_cache/Trajectory_60Hz.csv','05_edit/Conform.blend','06_audio/01_Mechanical_Source.wav','06_audio/02_Cycle_48k.wav','06_audio/Cue_sheet.csv','07_output/Second_Landing.mp4','08_preview/S01_720p60.mp4','08_preview/Contact_sheet.jpg','08_preview/Rerender_pairs.jpg','08_preview/Kinematics.png','09_rights/Rights.md','09_rights/BOM.csv','09_rights/Evidence.md','09_rights/Schedule.md','shotlist.csv','candidate.csv'}
 need(not(required-set(inventory)),str(required-set(inventory)))
 frames=['04_render/S01/SL_%04d.png'%n for n in range(1,961)]
 need({k for k in inventory if k.startswith('04_render/')}==set(frames),'frame names')
 for d in range(1,10):
  need(any(k.startswith('%02d_'%d) for k in inventory),'folder %s'%d)
 total=0
 for idx,(k,v) in enumerate(inventory.items(),1):
  p=file_path(root,k);sz=p.stat().st_size
  need(sz==v['bytes'] and sz>0,k+' size')
  need(hashes[k]==v['sha256']==sha(p),k+' digest')
  total+=sz
  if k in frames:
   with p.open('rb')as f:
    hdr=f.read(29);f.seek(-8,2);tail=f.read(8)
   need(hdr[:16]==b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR' and struct.unpack('>IIBB',hdr[16:26])==(1920,1080,16,2)and tail==b'IEND\xaeB\x60\x82',k+' PNG format')
  if idx%32==0:time.sleep(.11)
 def rd(file):return json.loads((root/'08_preview/checks'/file).read_text(encoding='utf8'))
 def table(path):
  with file_path(root,path).open(encoding='utf-8-sig',newline='')as f:return list(csv.reader(f))
 for k in ['01_Mechanical_Source.wav','02_Cycle_48k.wav']:
  with wave.open(str(root/'06_audio'/k),'rb')as w:
   need((w.getnchannels(),w.getframerate(),w.getsampwidth(),w.getnframes())==(2,48000,2,768000),'audio source')
 q=table('shotlist.csv');need(len(q)==2 and q[1][:6]==['S01','1','960','960','60','16.000'],'shotlist')
 trace=table('03_cache/Trajectory_60Hz.csv');seq=table('08_preview/checks/sequence.csv')
 need(len(trace)==len(seq)==961 and trace==table('08_preview/checks/trace.csv'),'traces')
 for i,row in enumerate(seq[1:],1):
  k=frames[i-1]
  need(trace[i][0]==row[0]==str(i) and row[1]==Path(k).name and int(row[2])==inventory[k]['bytes'] and row[-1]==hashes[k],k+' row')
 b=rd('bake.json');r=rd('rig.json');s=rd('sequence.json')
 need(b['source_sha256']==hashes[meta['source']] and b['replay_sha256']==hashes[meta['baked']] and b['matrix_checks']==549120 and b['peak_error']<2e-5 and b['other_channels_peak']<1e-5,'replay')
 need(r['frames']==960 and r['external_files']==0 and not r['invalid_drivers'] and not r['outside_frame'] and r['max_abs']['mesh_rolling_gap_mm']<.2 and r['max_abs']['joint_mm']<.5 and r['max_abs']['lug_xy_mm']<1,'geometry')
 need(s['count']==960 and not s['suspect'] and s['frames_bytes']==sum(inventory[k]['bytes']for k in frames),'frame stats')
 need(rd('edit.json')['source_sha256']==hashes['05_edit/Conform.blend'],'edit')
 for k in ('master','preview'):
  v,a=rd('movies.json')[k]['streams']
  need(v['nb_frames']=='960' and float(v['duration'])==16 and v['r_frame_rate']=='60/1' and a['sample_rate']=='48000','movies')
 pairs=table('08_preview/checks/compare.csv')
 need([int(row[0])for row in pairs[1:]]==[1,260,480,698,960],'pairs')
 for n,mae,p99,x,y in pairs[1:]:
  need(float(mae)<3 and x==hashes[frames[int(n)-1]] and y==hashes['08_preview/S01/Baked_%04d.png'%int(n)],n+' proof')
 print('INVENTORY OK',len(inventory),'files',total,'bytes + manifest.json + SHA256SUMS')
 print('SEQUENCE OK 960 RGB16 PNG 1920x1080 60 fps 16.000 s')
 print('RELATIONS OK 3 projects / 2 WAV / 2 MP4 / 5 rerender pairs / 960 motion samples')
 print('MANIFEST SHA256',hashes['manifest.json'])
if __name__=='__main__':
 if len(sys.argv)==2 and sys.argv[1]!='--help':source=Path(sys.argv[1])
 elif len(sys.argv)==1:source=Path(__file__).resolve().parents[2]
 else:raise SystemExit('python3 verify_package.py [complete-project-folder]')
 verify(source)

