"""Preserve the corresponding sources of the unmodified Windows FFmpeg tools."""
from pathlib import Path
import hashlib,json,os,shutil,urllib.request,urllib.error,zipfile
OUT=Path('release-files');OUT.mkdir(exist_ok=True)
CACHE_SHA='b9b0fc4b09958ac3441107b9428750a2aa2467da8d3a11c3b56efed0bed01e23'
FFMPEG='945159fc5ba05803b630b64bfe62ace6d50b85ad'
RECIPES='c749f2e6531ef8ff4b83c5babe7af739d5243aa6'
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'Archief-source-preservation'}
endpoint='https://api.github.com/repos/FFmpeg-Builds/FFmpeg-Builds/actions/artifacts/15265675992/zip'
try:urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(endpoint,headers=headers),timeout=60)
except urllib.error.HTTPError as e:
 if e.code!=302:raise
 location=e.headers['Location']
 if not location.startswith('https://'):raise ValueError('Insecure redirect')
with urllib.request.urlopen(location,timeout=180) as r,open('source-cache.zip','wb') as f:shutil.copyfileobj(r,f)
with open('source-cache.zip','rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==CACHE_SHA
with zipfile.ZipFile('source-cache.zip') as z:
 names=[n for n in z.namelist() if n.endswith('cache.tar.gz')]
 assert len(names)==1
 with z.open(names[0]) as r:
  part=1
  while True:
   block=r.read(1024*1024)
   if not block:break
   with (OUT/f'video-dependencies-source-cache.tar.gz.part{part}').open('wb') as f:
    f.write(block);remaining=1500000000-len(block)
    while remaining:
     block=r.read(min(1024*1024,remaining))
     if not block:break
     f.write(block);remaining-=len(block)
   part+=1
source_dir=Path('video-runtime-sources');source_dir.mkdir(exist_ok=True)
for name,url in [('FFmpeg-source.tar.gz',f'https://codeload.github.com/FFmpeg/FFmpeg/tar.gz/{FFMPEG}'),('FFmpeg-Builds-recipes.tar.gz',f'https://codeload.github.com/FFmpeg-Builds/FFmpeg-Builds/tar.gz/{RECIPES}')]:
 with urllib.request.urlopen(url,timeout=180) as r,(source_dir/name).open('wb') as f:shutil.copyfileobj(r,f)
readme=f'''# Video runtime source distribution for Archief Windows test 0.2.0

Archief invokes the unmodified ffmpeg.exe and ffprobe.exe as separate programs.
FFmpeg is GPL-licensed in this build. Full licenses are in the source trees and
LICENSE.txt in the original binary distribution. Copyright remains with the
respective upstream authors. No Archief user data is part of this distribution.

Binary: ffmpeg-n8.1.3-1018-g945159fc5b-win64-gpl-8.1.zip
Upstream release: https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/tag/autobuild-2026-11-30-12-45
Binary ZIP SHA256: 69f58130894c67902d03a475cc3faec8ed621118f803b32a954d430035762264
FFmpeg commit: {FFMPEG}
Build recipes commit: {RECIPES}
Exact dependency source cache: upstream build 46149819875, artifact 15265675992.
Artifact ZIP SHA256: {CACHE_SHA}
This was the dependency build at the same recipe commit used by the November 30
binary build 46415929005. All dependency sources, including build tools and
sources for other variants, are retained rather than guessing a subset.

## Files and licenses

FFmpeg-source.tar.gz: the complete FFmpeg source at the binary's exact commit,
including COPYING.GPLv3, COPYING.GPLv2 and LICENSE.md.
FFmpeg-Builds-recipes.tar.gz: configure/build/package scripts and patches.
video-dependencies-source-cache.tar.gz.part*: complete upstream dependency
source cache, split only to fit the hosting limit. Dependency licenses are in
each source archive. SHA256SUMS-sources.txt verifies all supplied assets.

## Reassemble the dependency sources

On Linux/macOS, from the downloaded release assets directory:
cat video-dependencies-source-cache.tar.gz.part1 video-dependencies-source-cache.tar.gz.part2 > cache.tar.gz

On Windows Command Prompt:
copy /b video-dependencies-source-cache.tar.gz.part1+video-dependencies-source-cache.tar.gz.part2 cache.tar.gz

## Build recipe

Use Linux with Docker and the dependencies documented in the bundled upstream
README. Extract FFmpeg-Builds-recipes.tar.gz, enter its directory and extract
cache.tar.gz there. This restores .cache/downloads with the exact pinned sources
and symlinks. Review the bundled scripts.d, patches, variants/win64-gpl.sh and
addins/8.1.sh for all dependency versions, flags and licenses.

Build the dependency image using: ./makeimage.sh win64 gpl 8.1
Before running ./build.sh win64 gpl 8.1, pin its FFmpeg checkout: replace its
'git clone --filter=blob:none --branch=...' line with git init ffmpeg followed
by git -C ffmpeg fetch --depth=1 https://github.com/FFmpeg/FFmpeg.git {FFMPEG}
and git -C ffmpeg checkout --detach FETCH_HEAD. This avoids following a later
release/8.1 branch head. Alternatively use the supplied FFmpeg-source.tar.gz
at that step. All configure arguments and packaging commands are in build.sh.
No FFmpeg source modifications were made by Archief.
'''
(source_dir/'README.txt').write_text(readme)
with zipfile.ZipFile(OUT/'video-runtime-sources.zip','w',compression=zipfile.ZIP_STORED) as z:
 for path in sorted(source_dir.iterdir()):z.write(path,'video-runtime-sources/'+path.name)
checks=[]
for p in sorted(OUT.iterdir()):
 with p.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
 checks.append(digest+'  '+p.name+'\n')
 print(p.name,p.stat().st_size,digest,flush=True)
(OUT/'SHA256SUMS-sources.txt').write_text(''.join(checks))
