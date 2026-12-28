import sys,pathlib,zipfile,gzip,io,zlib,struct,collections,json
root=pathlib.Path(__file__).parent
sys.path.insert(0,str(root/'deps'))
from ccl_chromium_reader import ccl_chromium_indexeddb as c
import nbtlib
latest={}
with c.WrappedIndexDB(root/'https_quenq.com_0.indexeddb.leveldb',root/'https_quenq.com_0.indexeddb.blob') as w:
 for ident in w.database_ids:
  if ident.name.endswith('_worlds'):
   for r in w[ident]['filesystem'].iterate_records():
    v=r.value
    if isinstance(v,dict) and isinstance(v.get('path'),str) and v['path'].startswith('worlds/pico1/'):
     p=v['path']
     if p not in latest or r.ldb_seq_no>latest[p][0]:latest[p]=(r.ldb_seq_no,r.is_live,v.get('data'))
print('Decoded records:',len(latest),flush=True)
regions=collections.defaultdict(dict); count=0
with zipfile.ZipFile(root/'pico1-IMPORT.zip','w',zipfile.ZIP_DEFLATED) as out:
 for p,(seq,live,data) in latest.items():
  if not live or not isinstance(data,bytes):continue
  rel=p.removeprefix('worlds/pico1/')
  if rel.startswith(('level0/','level-1/','level1/')):
   raw=gzip.decompress(data); nbt=nbtlib.File.parse(io.BytesIO(raw)); level=nbt.get('Level',nbt)
   x,z=int(level['xPos']),int(level['zPos'])
   dim={'level0':'','level-1':'DIM-1/','level1':'DIM1/'}[rel.split('/')[0]]
   regions[(dim,x//32,z//32)][(x%32)+(z%32)*32]=zlib.compress(raw);count+=1
   if count%10000==0:print('Converted chunks:',count,flush=True)
  else:out.writestr('pico1/'+rel,data)
 for (dim,rx,rz),chunks in regions.items():
  header=bytearray(8192);body=bytearray();offset=2
  for idx,payload in sorted(chunks.items()):
   record=struct.pack('>I',len(payload)+1)+b'\x02'+payload
   sectors=(len(record)+4095)//4096
   if sectors>255:raise ValueError('Oversize chunk')
   header[idx*4:idx*4+4]=struct.pack('>I',(offset<<8)|sectors)
   body.extend(record);body.extend(bytes(sectors*4096-len(record)));offset+=sectors
  out.writestr(f'pico1/{dim}region/r.{rx}.{rz}.mca',header+body)
with zipfile.ZipFile(root/'pico1-IMPORT.zip') as z:
 assert z.testzip() is None
 assert 'pico1/level.dat' in z.namelist()
print('VERIFIED',count,'chunks;',len(regions),'regions',flush=True)
