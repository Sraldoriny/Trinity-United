"""Build the RC2 overlays using local game data and user-supplied road assets."""
from db import *
from pathlib import Path
import json,math,hashlib,shutil
if not __debug__: raise RuntimeError("Run without -O so validation is enabled")
root=Path(os.environ["SIMCITY_ROOT"])
data=root/"SimCityData"
eco=root/"SimCityUserData/EcoGame"
out=Path("out")
dest=out/"Payload"
config=json.loads(Path("inputs.json").read_text())
def check(f,h):
 with f.open("rb") as stream:
  if hashlib.file_digest(stream,"sha256").hexdigest()!=h:raise ValueError(f"Version mismatch at {f}")
for name,h in config["required"].items(): check(root/name.replace(chr(92),"/"),h)
for name in config["files"]:
 f=dest/name.replace(chr(92),"/")
 f.parent.mkdir(parents=True,exist_ok=True)
 if f.name.startswith("OpenSCP_"):shutil.copyfile(out/"map.dbpf",f)
 if f.name.endswith("MapUI.package"):shutil.copyfile(out/"ui.dbpf",f)
 if f.suffix==".ini":shutil.copyfile(out/f.name,f)
 if f.suffix==".dll":shutil.copyfile(Path("../scp/crates/sc-map/src/native_8k")/f.name,f)
mods=dest/"SimCityData"
prop=0xb1b104
sim=resources(eco/"SimCity-Scripts_287520926.package")
epfile=eco/"SimCityDLCEP1-Scripts_287520926.package"
ep=resources(epfile)
# Merge in menu precedence order and extend service filters on interchange links.
ms=[Path("inputs")/n for n in config["roads"]]
for f in ms:check(f,config["roads"][f.name])
a,r,u,c,p=[resources(f) for f in ms]
pool={**sim,**c,**u,**p,**r}
N=0x40e0c400;F=0xd6498e8;H=0x17a430a;E=0x7bca0112;B=0x6f3f4505;A=0x82e62ca6
def flat(k,g=N,d=pool):
 res={}
 while (g,k)in d:
  q=fields(d[g,k]);res={**q,**res}
  if 0xb2cccb not in q:break
  k,t,g=struct.unpack_from('>3I',q[0xb2cccb],8)
 res.pop(0xb2cccb,None)
 return res
def filters(k):return arr(flat(k).get(F,b''),F)
tool=0x9878a01
merged={};conflicts=[];sources={}
for f in ms:
 
 for idx,v in rows(f).items():
  if idx in merged:
   conflicts.append('%08x:%08x:%08x'%idx)
   assert idx[0]==prop and idx[1] in (tool,N,0x40e1c400)
   if idx[1]==tool:assert key(v,0xd13bb4a6)==key(merged[idx],0xd13bb4a6)
  else:merged[idx]=v
assert len(conflicts)==25
original=merged.copy()
def encode(q):return struct.pack('>I',len(q))+b''.join(q[i]for i in sorted(q))
car=0x979cc22e;ped=0xe0cd3122;water=0xc0d6deee;power=0x5dfac324
required={car,ped,water,power,0x4a6f1921,0x4e5bc655,0xc37d661d,0x632102db,0xbf5e73c2}
# Keep the existing spline IDs, traffic rings, lane counts, directions, width and gateway flags.
# UDoN includes directional pairs. Replacing a single bidirectional link with one
# of those would strand the opposite direction and break the original portal.
def patch(k):
 q=flat(k)
 stock=flat(k,d=sim)
 assert all(q.get(i)==v for i,v in stock.items() if i!=F)
 assert set(arr(stock[F],F))<=set(arr(q[F],F))
 fs=list(arr(q[F],F))
 # Inherit the normal service masks shared by Akar freeway and a city avenue.
 # Never turn the interchange into a regular zonable or demolishable street.
 for x in filters(A):
  if x in filters(H) and x not in fs and x not in (0x587d51b9,0xa2f9beeb,0x1cd3881b):
   fs.append(x)
 assert required<=set(fs)
 assert len(set(fs))==len(fs)
 assert all(b==0 for b in [struct.unpack_from('>Q',q[F],20+12*j)[0]for j in range(len(arr(q[F],F)))])
 q[F]=q[F][:8]+struct.pack('>II',len(fs),12)+b''.join(struct.pack('>III',j,0,0)for j in fs)
 assert not any(j in fs for j in (0x3b0e63ca,0x3b0e63cb,0x3b0e63c8))
 # Highway and interchange already have the car and pedestrian traffic channels.
 # Retain exact arrays because this city has live vehicles on those channels.
 for i in range(0xbd81a2d,0xbd81a32):assert q[i]==stock[i]
 raw=encode(q); assert fields(raw)==q
 merged[prop,N,k]=raw
 return {'old':[hex(j) for j in arr(stock[F],F)],'new':[hex(j) for j in fs]}
changes={hex(k):patch(k)for k in(H,E,B)}
for idx in original:
 if idx!=(prop,N,H):assert original[idx]==merged[idx]
pack(mods/"001_TrinityUnited_Roads02.package",merged)
def edit(x,changes):
 q=fields(x)
 assert encode(q)==x
 q.update(changes)
 return encode(q)
# City cameras only. Leave region camera, close stops, pitch and clipping controls alone.
ad=resources(data/"SimCity_App.package")
cam={}
group=0x40410100
zid=0xfc5228; fid=0xfc6857
def floats(b):
 n,size=struct.unpack_from('>2I',b,8);assert size==4 and len(b)==16+n*4
 return list(struct.unpack_from('>%df'%n,b,16))
def curve(sample,vals):
 return sample[:8]+struct.pack('>II%df'%len(vals),len(vals),4,*vals)
basef=fields(ad[group,0x9e5a6813])[fid]
for i,num in [(0x9e5a6813,14),(0xd9fea4b9,10),(0x71fa7d3f,16)]:
 x=ad[group,i];q=fields(x)
 oldz=floats(q[zid]);max0=oldz[-1]
 extra=[round(max0*(9600/max0)**(j/num),1)for j in range(1,num+1)]
 oldf=floats(basef)
 if len(oldf)!=len(oldz):
  oldf=[oldf[round(j*(len(oldf)-1)/(len(oldz)-1))]for j in range(len(oldz))]
 extf=[oldf[-1]+(26-oldf[-1])*(1-math.cos(math.pi*j/num))/2 for j in range(1,num+1)]
 y=edit(x,{zid:curve(q[zid],oldz+extra),fid:curve(basef,oldf+extf)})
 z=floats(fields(y)[zid]);f=floats(fields(y)[fid])
 assert len(z)==len(f) and z[:len(oldz)]==oldz and z[-1]==9600 and f[-1]==26
 assert all(b>a for a,b in zip(z,z[1:]))
 span=[2*d*math.tan(math.radians(v)/2)for d,v in zip(z,f)]
 assert all(b>a for a,b in zip(span,span[1:])) and span[-1]>4096
 print('Camera',hex(i),len(oldz),'=>',len(z),round(max0),'=>',z[-1],'nominal vertical span',round(span[-1]))
 cam[prop,group,i]=y
pack(mods/"003_LandPlan_Camera44.package",cam)
# Sewage transport in the generated map
def itrule(y):
 pos=17
 for n in range(struct.unpack_from(">I",y,13)[0]):
  r=struct.unpack_from(">34I",y,pos)
  ops=[struct.unpack_from(">Iff",y,pos+136+12*i) for i in range(r[33])]
  end=pos+144+r[33]*12
  tid,hid=struct.unpack_from(">II",y,end-8)
  yield pos,r,ops,tid,hid
  pos=end
 assert pos<=len(y)

target=(0x08068aeb,0x40800200,0x33f9148c)
y=rows(out/"map.dbpf")[target]
change={0xaeb9294d:75,0x610aa1c4:20,0x29c8a35a:75,0x8c2b68ec:20,0x4ba4b5c5:75}
mod=bytearray(y)
report=[]
for pos,r,ops,tid,hid in itrule(y):
 if tid!=0xe106bd0b or not ops:continue
 assert r[0] in change
 old=change[r[0]]
 assert ops==[(0x767285c0,-1.,-1.),(1,old,old)] and hid in (0x6de71541,0)
 # Scale only the paired transport values for local sewage. No changes to
 # agent types, amounts, treatment, pollution, failure logic or regional trade.
 off=pos+136+12+4
 new=4*old
 struct.pack_into('>ff',mod,off,new,new)
 report.append(dict(id=hex(r[0]),offset=off,before=old,after=new))
assert len(report)==len(change)==len(set(a['id']for a in report))
y=bytes(mod)
# Power, worker commute distances and tower counter
agent=(0xb1b104,0x40e0c600,0xe99f8b9d)
tower=(0xb1b104,0x61efc700,0x49d990b9)

a=sim[agent[1:]]
assert arr(a,0x07e0ad23)[0]==0x8e8b4e10 and fields(a)[0xa2f86e4][8:]==struct.pack('>f',6)
def replace_once(buf,before,after):
 assert len(before)==len(after) and buf.count(before)==1
 return buf.replace(before,after)
speed=fields(a)[0xa2f86e4]
faster=replace_once(a,speed,speed[:8]+struct.pack(">f",18))
assert [i for i,b in fields(a).items()if fields(faster)[i]!=b]==[0xa2f86e4]
# The two stock bases share one limit bin. Only the six 8-count bins
# are tower limits. Keep the 10-count values and the other 57 bins.
v=ep[tower[1:]]
ids=arr(v,0xa8df590);cap=fields(v)[0xa8df591]
assert len(ids)==66 and ids[0]==0xd645f81f
assert all(key(ep[0x61efc000,k],0xdf1467c)==ids[0]for k in (0x8441115e,0xd381a8c4))
assert list(struct.unpack('>66I',cap[16:]))==[8]*6+[10]*3+[0x7fffffff]*51+[5]*6
increased=replace_once(v,cap,cap[:16]+struct.pack(">6I",*([100]*6))+cap[40:])
pack(mods/"002_TrinityUnited_Towers100.package",{tower:increased})
def fnv(s):
 h=0x811c9dc5
 for b in s.lower().encode():h=((h*0x01000193)&0xffffffff)^b
 return h

worker_ids={0xc34ce87f,0xc34ce87c,0xc34ce87d,0x6106b1cb,0x6106b1c8,0x6106b1c9}  # Resident and extra workers, wealth 1-3
changes={'power' :[],'workers':[]}
for pos,r,ops,tid,hid in itrule(y):
 if r[0]==0x2a68b06f:
  assert tid==agent[2] and ops==[(0x6daa42eb,-1.,-1.),(1,45.,45.)] and r[17]==0x757068cf
  changes['power'].append([pos+152,hex(r[0]),45,180,'PowerToTransmit'])
 if tid in (0x2eda920c,0x48e03af7) and len(ops)==2 and ops[-1]==(1,18.,18.):
  sink=sim[0x40e0c500,ops[0][0]]
  what=key(sink,0xa810f28)
  if what in worker_ids:
   assert arr(sink,0xc7cb094)==[0x6de71541]
   changes['workers'].append([pos+152,hex(r[0]),18,72,what])
assert len(changes['power'])==1 and len(changes['workers'])==15

for at,rule,old,new,title in changes['power']+changes['workers']:
 struct.pack_into(">ff",mod,at,new,new)
y=bytes(mod)
# Water and ControlNet dispatch rules
exp=(target[0],0x40800201,0x05afd67d)
e=rows(epfile)[exp]
pipe=0x6de71541
air=0x1a65986c
water=0x562a687d
skill=0x26a2e32f
for db,g,k,resource,route in [(sim,0x40e0c500,water,'Water',pipe),(ep,0x61efc500,skill,'AcademySkill',air)]:
 sink=db[g,k]
 assert key(sink,0xa810f28)==fnv(resource) and arr(sink,0xc7cb094)==[route]
# Verify Academy rule chain and the two distinct water carriers.
rules={r[0]:r for _,r,_,_,_ in itrule(e)}
assert 0x8936dd32 in arr(ep[0x61efc000,0x6f08cbf7],0xa0209a5)
id0=arr(ep[0x61efc700,0x8936dd32],0x8080d58)[0]
for _ in range(9):id0=rules[id0][19]
assert id0==0x6454e4da
assert rules[0x7cf2901c][19]==0xcdd8dc26
def transport(inp,edits):
 buf=bytearray(inp)
 seen=[]
 for pos,r,ops,tid,hid in itrule(inp):
  if r[0] not in edits:continue
  sink,carrier,route,mode,old=edits[r[0]]
  assert ops==[(sink,-1.,-1.),(mode,old,old)] and (tid,hid)==(carrier,route)
  struct.pack_into('>ff',buf,pos+152,old*4,old*4)
  seen.append((pos+152,r[0],old))
 assert sorted(i for _,i,_ in seen)==sorted(edits)
 res=bytes(buf)
 for a,b in zip(itrule(inp),itrule(res),strict=True):
  if a[1][0] not in edits:assert a==b
  else:assert a[:2]==b[:2] and a[3:]==b[3:] and a[2][0]==b[2][0] and b[2][1]==(a[2][1][0],4*a[2][1][1],4*a[2][1][2])
 for offset,i,n in seen:struct.pack_into('>ff',buf,offset,n,n)
 assert bytes(buf)==inp
 return res
def carrier(db,g,k,route,resource,old,new):
 v=db[g,k]
 assert arr(v,0x07e0ad23)[0]==resource and key(v,0xa31a734)==route
 prop=0xa2f86e4
 b=fields(v)[prop]
 assert b[8:]==struct.pack('>f',old) and v.count(b)==1
 faster=v.replace(b,b[:8]+struct.pack('>f',new))
 assert [k for k,a in fields(faster).items()if fields(v)[k]!=a]==[prop]
 return {(0xb1b104,g,k):faster}
waterBase={0xaa3b53b1:(water,0,pipe,1,75),0x2bc41c38:(water,0,pipe,1,45)}
waterEP={0xcdd8dc26:(water,0,pipe,1,75)}
skillEP={0x6454e4da:(skill,0x8ca14692,air,0,10)}
payload={agent:faster,target:transport(y,waterBase),exp:transport(e,{**waterEP,**skillEP})}
for i in [0x90d82693,0x02957ce3]:payload.update(carrier(sim,0x40e0c600,i,pipe,fnv("Water"),1,4))
payload.update(carrier(ep,0x61efc600,0x8ca14692,air,0x7129e6d3,6,18))
pack(mods/"000_TrinityUnited_Sewage01.package",payload)
for n,h in config["files"].items():check(dest/n.replace(chr(92),"/"),h)
print("All eight files match the RC2 release.")
