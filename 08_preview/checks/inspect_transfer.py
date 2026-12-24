"""Reopen the package from its current location. Only write to a temporary directory."""
import bpy as b,sys,tempfile,time,wave,numpy as np
from pathlib import Path
SCRIPT=Path(__file__).resolve().parent

def verify(folder):
 def load(p):
  b.ops.wm.open_mainfile(filepath=str(folder/p),load_ui=False,use_scripts=False)
  s=b.context.scene
  assert len(b.data.scenes)==1 and not b.data.libraries and not b.data.texts
  assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
  assert (s.render.fps,s.render.fps_base,s.frame_start,s.frame_end)==(60,1,1,960)
  return s
 def check_project(p,primary):
  s=load(p);r=s.render
  assert not b.utils.blend_paths(absolute=False)
  assert all(f.filepath in ('','<builtin>') or f.packed_file for f in b.data.fonts)
  assert s.camera.name=='S01 / traveller' and s.camera.data.animation_data
  assert not s.rigidbody_world and all(o.type!='VOLUME'for o in s.objects)
  assert (s.unit_settings.system,s.unit_settings.scale_length)==('METRIC',1)
  assert r.filepath=='//../04_render/S01/SL_' and r.engine=='CYCLES'
  assert (r.image_settings.file_format,r.image_settings.color_mode,r.image_settings.color_depth)==('PNG','RGB','16')
  assert s.cycles.use_denoising and s.cycles.use_adaptive_sampling and s.cycles.samples==16
  assert not r.use_motion_blur and s.view_settings.look=='AgX - Medium High Contrast' and abs(s.view_settings.exposure+.48)<.0001
  assert (len([o for o in s.objects if o.type=='ARMATURE'])==1)==primary
  assert len([o for o in s.objects if o.name.startswith('QC | ')])==6
  qc=next(c for c in b.data.collections if c.name.startswith('11  /'))
  assert qc.hide_render and qc.hide_viewport
  qc.hide_viewport=False
  for frame in (960,1,260,480,698,907,281,282,1):
   s.frame_set(frame);b.context.view_layer.update()
   assert all(not o.animation_data or all(d.is_valid for d in o.animation_data.drivers) for o in s.objects)
   assert all(c.is_valid for o in s.objects for c in o.constraints)
   assert (s.objects['QC | Wheel bottom'].matrix_world.translation-s.objects['QC | Rail R'].matrix_world.translation).length<.0002
   assert (s.objects['QC | Cargo contact'].matrix_world.translation-next(o for o in s.objects if o.name.startswith('Cargo •')).matrix_world.translation).length <1e-5
  print('PROJECT',Path(p).name,'objects',len(s.objects),'files',len(b.utils.blend_paths()),'QC',len(qc.objects),'camera',s.camera.name,flush=True)
 check_project('01_project/Second_Landing.blend',True)
 check_project('03_cache/Baked.blend',False)
 s=load('05_edit/Conform.blend');r=s.render
 assert r.use_sequencer and r.filepath=='//../07_output/Second_Landing_Edit_'
 assert (r.ffmpeg.codec,r.ffmpeg.audio_codec,r.ffmpeg.audio_mixrate)==('H264','AAC',48000)
 assert s.view_settings.view_transform=='Standard' and s.sequencer_colorspace_settings.name=='sRGB'
 strips=list(s.sequence_editor.strips)
 assert len(strips)==2 and all(not x.mute and x.frame_final_start==1 and x.frame_final_end==961 for x in strips)
 seq=next(x for x in strips if x.type=='IMAGE')
 snd=next(x for x in strips if x.type=='SOUND')
 assert seq.directory.startswith('//') and snd.sound.filepath.startswith('//') and seq.colorspace_settings.name=='sRGB'
 sources=(folder/'04_render/S01').resolve();audio=(folder/'06_audio/02_Cycle_48k.wav').resolve()
 assert Path(b.path.abspath(seq.directory)).resolve()==sources
 assert Path(b.path.abspath(snd.sound.filepath)).resolve()==audio
 assert len(seq.elements)==960 and all(e.filename=='SL_%04d.png'%i and (sources/e.filename).is_file() for i,e in enumerate(seq.elements,1))
 assert audio.is_file() and snd.volume==1 and snd.frame_offset_start==seq.frame_offset_start==0
 assert all((e.orig_width,e.orig_height,e.orig_fps)==(1920,1080,0.)for e in seq.elements)
 print('TIMELINE',len(seq.elements),'frames',seq.directory,snd.sound.filepath,'start',seq.frame_final_start,'end_inclusive',seq.frame_final_end-1,flush=True)
 def pixels(path):
  a=b.data.images.load(str(path),check_existing=False)
  assert tuple(a.size)==(1920,1080)
  f=np.empty(1920*1080*4,dtype=np.float32);a.pixels.foreach_get(f)
  b.data.images.remove(a)
  return f.reshape(1080,1920,4)[1::4,1::4,:3].copy()
 def pcm(path):
  with wave.open(str(path),'rb')as w:
   assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(48000,2,2)
   return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32).reshape(-1,2)
 with tempfile.TemporaryDirectory()as temp:
  r.threads_mode='FIXED';r.threads=1
  r.image_settings.media_type='IMAGE';r.image_settings.file_format='PNG'
  r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.compression=10
  for n in [1,260,480,698,907,960]:
   s.frame_set(n)
   dest=Path(temp)/('review_%04d.png'%n);r.filepath=str(dest)
   assert 'FINISHED' in b.ops.render.render(write_still=True)
   a=pixels(sources/seq.elements[n-1].filename);other=pixels(dest)
   err=np.abs(a-other)
   print('VSE',n,'linear_RGB_mean',float(err.mean()),'peak',float(err.max()),flush=True)
   assert np.isfinite(err).all() and a.std()>.0001 and err.mean()<.0007 and err.max()<.011
   time.sleep(.45)
  mix=Path(temp)/'mix.wav'
  assert 'FINISHED'in b.ops.sound.mixdown(filepath=str(mix),container='WAV',codec='PCM',format='S16')
  a=pcm(audio);out=pcm(mix)
  # Blender 5.3.1's offline WAV writer may append one silent 1024-sample
  # buffer. Require the full active interval and verify any padding is zero.
  assert len(a)==768000 and 0<=len(out)-len(a)<=1024
  assert not out[len(a):].any()
  delta=out[:len(a)]-a
  peak=1+int(np.argmax(abs(out[720000:len(a)]).max(axis=1))+720000)//800
  print('MIX','samples',len(a),'channels',out.shape[1],'PCM16_peak_error',float(abs(delta).max()),'landing_frame',peak,'silent_export_padding',len(out)-len(a),flush=True)
  assert np.max(abs(delta))<8 and peak==907
 print('TRANSFER OK',b.app.version_string,'frames 960','audio 48000 stereo',flush=True)
if __name__=='__main__':
 verify(SCRIPT.parents[1])
