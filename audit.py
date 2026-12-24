import pathlib as p,struct,hashlib,sys,json,math,subprocess,gzip
base=p.Path(__file__).resolve().parent

import db
out=base/'out'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
info=json.loads((out/'native.json').read_text())
assert sha(out/'map.dbpf')==info['mapSha256']
assert sha(base.parent/'scp/crates/sc-map/src/native_8k/d3d9.dll')==info['runtimeSha256']
def read(pth):
 result={}
 for t,g,k,get in db.read(pth):
  assert (t,g,k) not in result
  result[t,g,k]=get()
 return result
ui=read(out/'ui.dbpf')
assert len(ui)==2
for (t,g,k),raw in ui.items():
 assert raw.count(b'OpenSCPTrinityUnited:{Enabled:1,')==1 and raw.count(b'CapeTrinity:{Enabled:1,')==1
 assert b'OpenSCPHalfCoast:{Enabled' not in raw
 if k==0x7ccc548c:assert raw.count(b'mRegionTypeName==="OpenSCPTrinityUnited"')==2
 script=out/('%08x.js'%k)
 script.write_bytes(raw)
 subprocess.run(['node','--check',str(script)],check=True)
d=read(out/'map.dbpf')
assert len(d)==740
for (t,g,k),raw in d.items():
 if k==0x4529f96f:
  meta=json.loads(raw)
  assert len(meta['map']['cities'])==len(meta['boxes'])==1 and meta['map']['greatWorks']==[]
  city=meta['map']['cities'][0]
  assert city['uid']=='1026' and city['x']==city['y']==0
  assert meta['name']=='OpenSCPTrinityUnited'
  print('city metadata',city)
 if t==0x08068aed and k==0x031bdb87:state=gzip.decompress(raw)
assert struct.unpack_from('>I',state,8)[0]==287520926
env=info['cities'][0]['environment']
grid=memoryview(d[0x03e421f0,env,0x8238c400])[20:].cast('H')
assert len(grid)==1024**2
def h(x,y):
 assert abs(x)<=4096.1 and abs(y)<=4096.1,(x,y)
 return grid[min(1023,int(512+y/8))*1024+min(1023,int(512+x/8))]/32-1024
def curve(a,t):
 return tuple(sum(c*u for c,u in zip(col,[(1-t)**3,3*t*(1-t)**2,3*t**2*(1-t),t**3])) for col in zip(*a))
curves=json.loads((out/'curves.json').read_text())
stats={};network={}
for c in curves:
 a=c['controls'];key=c['entryId']
 samples=max(8,math.ceil(sum(math.dist(p,q)for p,q in zip(a,a[1:]))/2))
 water=key in [0xf2c46aa3,0x04f90ccd]
 road=key in [0x017a430a,0x7bca0112,0x6f3f4505]
 z=stats.setdefault('%08x'%key,dict(count=0,minBed=2048,maxBed=-2048,minGradeDelta=2048,maxGradeDelta=-2048))
 for j in range(samples+1):
  x,y,t=curve(a,j/samples);v=h(x,y)
  assert (v< -870)==water,(key,x,y,t,v)
  z['count']+=1
  z['minBed']=min(z['minBed'],v+870)
  z['maxBed']=max(z['maxBed'],v+870)
  z['minGradeDelta']=min(z['minGradeDelta'],t-v)
  z['maxGradeDelta']=max(z['maxGradeDelta'],t-v)
 net=network.setdefault('water' if water else 'road' if road else 'rail',{})
 p,q=tuple(a[0]),tuple(a[-1]);net.setdefault(p,set()).add(q);net.setdefault(q,set()).add(p)
for k,n in network.items():
 seen=set();todo=[next(iter(n))]
 while todo:
  v=todo.pop()
  if v in seen:continue
  seen.add(v);todo.extend(n[v]-seen)
 print(k,len(seen),len(n),'nodes',sum(len(neighbors)==1 for neighbors in n.values()),'terminals')
 assert len(seen)==len(n)
def extract(key):
 offset=state.index(struct.pack('>II',key,262144))+8
 return struct.unpack_from('>262144i',state,offset)
ground=extract(0x6f9f6ab3);depth=extract(0xab4a0ea0)
for i,z in enumerate(ground):
 j=2048*(i//512)+2*(i%512)
 assert (grid[j]+grid[j+1]+grid[j+1024]+grid[j+1025]+2)//4-1==z
 assert depth[i]==max(4928-48-z,0)
for key,x,y in [(0xd779c976,-488,1120),(0xd74af22b,-440,-208),(0x76d10ff2,424,-528)]:
 assert extract(key)[(y//16+256)*512+256+x//16]>50000
print('All 262144 ground/depth pairs match. All three new fields have dry test cells.')
print(stats)
(out/'checks.json').write_text(json.dumps({'terrainCells':len(grid),'matchedDepthCells':len(ground),'networks':{k:len(n)for k,n in network.items()},'pathChecks':stats},indent=2))

