"""Restore Second Landing to a new folder with Python 3.9+. Uses only the standard library.
Run offline with --parts DIR, or opt into HTTPS downloads with --download.
No credentials are read. Interrupted downloads and completed files can be resumed.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,re,shutil,stat,sys,time,zipfile,ssl,urllib.request,urllib.parse,urllib.error
BASE=Path(__file__).resolve().parent
PREFIX='Second_Landing/'
SITE='https://github.com/jierqiu1204-star/second-landing-crane/releases/download/'
def demand(test,message):
 if not test:raise ValueError(message)
def allowed(url):
 u=urllib.parse.urlparse(url)
 return u.scheme=='https' and (u.hostname=='github.com' or (u.hostname or '').endswith('.githubusercontent.com')) and u.port in (443,None) and not u.username and not u.password
class HTTPSRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  demand(allowed(newurl),'Unexpected redirect host')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
def update(source,out=None,limit=None):
 h=hashlib.sha256();n=0
 while True:
  bit=source.read(1048576)
  if not bit:break
  n+=len(bit)
  demand(limit is None or n<=limit,'Unexpected file size')
  if out:out.write(bit)
  h.update(bit)
  if n%(64<<20)==0:time.sleep(.025)
 return h.hexdigest()
def sha(p):
 with p.open('rb')as f:return update(f)
def download(part,file,tag):
 url=SITE+tag+'/'+part['file']
 demand(allowed(url),'Not a GitHub HTTPS URL')
 cache=file.with_name(file.name+'.download')
 demand(not cache.is_symlink() and not file.exists(),'Check the local cache')
 service=urllib.request.build_opener(HTTPSRedirect())
 for turn in range(5):
  try:
   start=cache.stat().st_size if cache.exists() else 0
   if start==part['bytes'] and sha(cache)==part['sha256']:
    cache.rename(file);return
   if start>=part['bytes']:start=0
   headers={'User-Agent':'Second-Landing-file-check','Accept':'application/octet-stream','Accept-Encoding':'identity'}
   if start:headers['Range']='bytes=%d-'%start
   with service.open(urllib.request.Request(url,headers=headers),timeout=90)as r:
    demand(allowed(r.geturl()) and r.status in (200,206),'Download unavailable')
    if r.status==206:demand(r.headers.get('Content-Range','').startswith('bytes %d-'%start),'Unexpected range')
    else:start=0
    with cache.open('ab' if start else 'wb')as out:update(r,out,part['bytes']-start)
   demand(cache.stat().st_size==part['bytes'] and sha(cache)==part['sha256'],'Part verification failed')
   demand(not file.exists(),'Target already exists')
   cache.rename(file);return
  except (OSError,ValueError,urllib.error.URLError,TimeoutError)as e:
   print('Retry',turn+1,file.name,type(e).__name__,flush=True)
   time.sleep(2+turn*2)
 raise RuntimeError('Download failed. Please get this part manually: '+url)
def member_path(name,root):
 rel=PurePosixPath(name)
 demand(rel.as_posix()==name and not rel.is_absolute() and '..' not in rel.parts and '\\' not in name and ':' not in name and name,'Unsafe path')
 p=root/name
 demand(root in p.resolve().parents and not p.is_symlink(),'Unexpected link')
 for d in p.parents:
  if d==root:break
  demand(not d.is_symlink(),'Unexpected directory link')
 return p
def restore(index,parts,dest,online=False):
 data=json.loads(index.read_text(encoding='utf8'))
 demand(re.fullmatch(r'SL-v[0-9]+([.][0-9]+)*',data['tag']),'Unexpected version')
 parts=parts.resolve();parent=dest.parent.resolve()
 demand(not dest.is_symlink(),'Destination must not be a link')
 final=parent/dest.name;work=parent/('.'+dest.name+'.partial')
 demand(not final.exists(),'Choose an empty destination name. Existing output will not be replaced.')
 demand(not work.is_symlink(),'Unexpected staging link')
 parent.mkdir(exist_ok=True,parents=True)
 if online:parts.mkdir(exist_ok=True,parents=True)
 demand(parts.is_dir(),'Specify the folder with all ZIP files.')
 if not work.exists():
  work.mkdir()
  (work/'.transfer').write_text(data['manifest_sha256'],encoding='utf8')
 demand((work/'.transfer').is_file() and (work/'.transfer').read_text(encoding='utf8')==data['manifest_sha256'],'Another version is being restored')
 needed=0;seen=set()
 for num,entry in enumerate(data['archives'],1):
  n=entry['file']
  demand(re.fullmatch(r'[A-Za-z0-9_-]+\.zip',n)and n not in seen,'Unexpected package name')
  seen.add(n)
  f=member_path(n,parts)
  if f.exists():
   demand(f.stat().st_size==entry['bytes'] and sha(f)==entry['sha256'],'Replace damaged part '+n)
  elif online:
   print('Downloading',num,'/',len(data['archives']),n,flush=True)
   download(entry,f,data['tag'])
  else:raise ValueError('Missing '+n)
  needed+=entry['raw_bytes']
  print('Package OK',num,'/',len(data['archives']),n,flush=True)
 seen=set();expected={};size=0
 for num,entry in enumerate(data['archives']):
  with zipfile.ZipFile(parts/entry['file'])as z:
   if num==0:
    item=z.getinfo(PREFIX+'manifest.json')
    demand(item.file_size<8*1024**2,'Manifest size')
    manifest=z.read(item)
    demand(hashlib.sha256(manifest).hexdigest()==data['manifest_sha256'],'Manifest digest')
    expected={r['path']:(r['bytes'],r['sha256'])for r in json.loads(manifest)['files']}
    expected['manifest.json']=(len(manifest),data['manifest_sha256'])
    expected['SHA256SUMS']=(data['checksum_file_bytes'],data['checksum_file_sha256'])
    demand(len(expected)==data['files'] and needed==sum(v[0] for v in expected.values()),'Inventory mismatch')
   demand(len(z.infolist())==entry['count'],'Unexpected member count')
   for member in z.infolist():
    demand(member.filename.startswith(PREFIX) and not member.is_dir() and not stat.S_ISLNK(member.external_attr>>16),'Unsafe archive')
    name=member.filename[len(PREFIX):]
    demand(name in expected and name not in seen,'Unexpected or duplicate member '+name)
    seen.add(name);count,digest=expected[name];size+=count
    demand(member.file_size==count,'Member size')
    target=member_path(name,work)
    if target.exists():
     demand(target.stat().st_size==count and sha(target)==digest,'Staged file was modified: '+name);continue
    target.parent.mkdir(exist_ok=True,parents=True)
    partial=target.with_name(target.name+'.writing')
    demand(not partial.is_symlink(),'Unexpected partial link')
    with z.open(member)as source,partial.open('wb')as out:
     demand(update(source,out,count)==digest,'Member checksum '+name)
    demand(partial.stat().st_size==count and not target.exists(),'Member size '+name)
    partial.rename(target)
  print('Restored',entry['file'],len(seen),'/',data['files'],flush=True)
 demand(seen==set(expected) and size==needed,'Missing files')
 allfiles={p.relative_to(work).as_posix() for p in work.rglob('*') if p.is_file() or p.is_symlink()}
 demand(allfiles==seen|{'.transfer'},'Unexpected file in staging directory')
 demand(not final.exists(),'Output already exists')
 (work/'.transfer').unlink()
 work.rename(final)
 print('RESTORE OK',len(seen),'files',size,'bytes')
 print('MANIFEST SHA256',data['manifest_sha256'])
 print('OPEN',final/'01_project/Second_Landing.blend')
 return final
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--parts',type=Path,default=Path('Parts'),help='Folder containing the ZIP archives')
 p.add_argument('--output',type=Path,default=Path('Second_Landing'),help='New folder to create')
 p.add_argument('--download',action='store_true',help='Fetch missing archives from the public GitHub Release')
 args=p.parse_args()
 try:restore(BASE/'Transport.json',args.parts,args.output,args.download)
 except (OSError,ValueError,KeyError,RuntimeError,zipfile.BadZipFile)as e:raise SystemExit(str(e))

