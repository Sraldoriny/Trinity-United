"""Local data and pack helpers. Reads the installed EA resources and verified RC2 Plus baseline."""
from pathlib import Path
import sys,struct,hashlib,runpy,re,json,os,sqlite3
from collections import Counter,defaultdict
if not __debug__:raise RuntimeError('Assertions required')
ROOT=Path(__file__).resolve().parent
BASE=ROOT/'inputs'
G=Path(os.environ['SIMCITY_ROOT'])
D=G/'SimCityData'
E=G/'SimCityUserData/EcoGame'
ROADS='001_TrinityUnited_Roads02.package'
from db import rows,read,resources,fields,key,arr,pack
def word(i):return struct.pack('>I',i)
def encode(q):
 raw=word(len(q))+b''.join(q[i]for i in sorted(q))
 assert fields(raw)==q
 return raw
def sha(f):
 with open(f,'rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
def refs(q,id):return arr(q.get(id,b''),id)
def ref(q,id):return key(q.get(id,b''),id)
def flatten(d,g,k):
 r={};seen=set()
 while (g,k)in d:
  assert (g,k) not in seen;seen.add((g,k))
  here=fields(d[g,k]);r=here|r
  if PAR not in here:break
  k,_,group=struct.unpack_from('>3I',here[PAR],8);g=group or g
 else:raise KeyError((hex(g),hex(k)))
 r.pop(PAR,None)
 return r
P,N,M,U,B,T=0xb1b104,0x40e0c400,0x40e1c000,0x40e0c000,0x40e0c700,0x9878a01
F,H,A,X,BR,RAIL=0xd6498e8,0x17a430a,0x82e62ca6,0x7bca0112,0x6f3f4505,0x54ffbf6b
PAR,MODEL,NET,MENU,TITLE,COUNT,BINS,CAPS=0xb2cccb,0x975695f,0xd13bb4a6,0xdb9fc63,0xa09f5fa,0xdf1467c,0xa8df590,0xa8df591
sim=resources(E/'SimCity-Scripts_287520926.package')
ep=resources(E/'SimCityDLCEP1-Scripts_287520926.package')
cli=resources(D/'SimCity_Game.package')
vis=resources(D/'SimCityDataEP1.package')
raw=rows(BASE/ROADS)
r={(g,k):v for (t,g,k),v in raw.items() if t==P}
data=sim|ep|cli|vis|r
def network(k):return flatten(data,N,k)
def dump(q):
 for h,v in q.items():print(hex(h),prop(h),v[8:36].hex(),label(ref(q,h)) if len(v)>=12 and ref(q,h) in names else '')
