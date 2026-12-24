"""Reproduce the amplitude and timing edits in memory using the supplied source. No audio output."""
import sys, wave
from pathlib import Path
import numpy as np

def check(folder):
 def read(filename):
  with wave.open(str(folder/filename),'rb') as w:
   assert (w.getsampwidth(),w.getnchannels(),w.getframerate(),w.getnframes())==(2,2,48000,768000)
   return np.frombuffer(w.readframes(768000),'<i2').reshape(-1,2)
 src=read('01_Mechanical_Source.wav').astype('float64')/32768
 actual=read('02_Cycle_48k.wav')
 t=np.arange(len(src))/48000
 advance1=np.zeros_like(src);advance1[:-6240]=src[6240:]
 u=np.clip((t-1.14)/.38,0,1)[:,None]
 aligned=advance1*(1-u)+src*u
 advance2=np.zeros_like(src);advance2[:-3456]=src[3456:]
 v=np.clip((t-14.48)/.35,0,1)[:,None]
 aligned=aligned*(1-v)+advance2*v
 gain=np.interp(t,[0,.019,.9,1.65,3.84,4.4,4.97,10.01,11.25,12.1,14.22,14.94,15.14,15.74,15.91],[0,6.1,6.1,16,19,18,11.2,10,10,12,13,8,4.25,5,0])
 aligned*=gain[:,None];aligned*=.842/np.max(abs(aligned))
 expected=np.rint(aligned*32767).astype('<i2')
 worst=int(abs(actual.astype(np.int32)-expected).max())
 peak=901+int(np.argmax(abs(actual[720000:].astype(np.int32)).max(axis=1)))//800
 assert worst<=1 and peak==907 and np.max(abs(actual.astype(np.int32)))<32767 and not actual[-4000:].any()
 print('FOLEY 48000 Hz stereo samples_per_channel',len(actual),'peak_frame_last_second',peak,'max_pcm16_error',worst)
if __name__=='__main__':
 check(Path(__file__).resolve().parents[2]/'06_audio')
