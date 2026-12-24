import struct,glob,os,collections,re,pathlib
def unpack(x):
 i=6 if x[0]&128 else 5
 y=bytearray()
 while i<len(x):
  c=x[i];i+=1
  if c<128:a=c&3;n=((c>>2)&7)+3;d=((c&96)<<3)+x[i]+1;i+=1
  elif c<192:a=x[i]>>6;n=(c&63)+4;d=((x[i]&63)<<8)+x[i+1]+1;i+=2
  elif c<224:a=c&3;n=((c&12)<<6)+x[i+2]+5;d=((c&16)<<12)+(x[i]<<8)+x[i+1]+1;i+=3
  elif c<252:a=((c&31)+1)*4;n=0
  else:y.extend(x[i:i+(c&3)]);break
  y.extend(x[i:i+a]);i+=a
  if n:
   j=len(y)-d;y.extend((y[j:j+min(d,n)]*((n+d-1)//d))[:n])
 return bytes(y)
def read(p):
 f=open(p,'rb');h=f.read(96);n,_,size=struct.unpack_from('<III',h,36);o=struct.unpack_from('<I',h,64)[0];f.seek(o);b=f.read(size)
 for t,g,k,off,l,m,c,_ in struct.iter_unpack('<6IHH',b[8:]):
  def get():
   f.seek(off);x=f.read(l&0x7fffffff);x=unpack(x) if c else x
   assert len(x)==m
   return x
  yield t,g,k,get
def key(x,k):
 i=x.find(struct.pack('>I',k))
 if i>=0:return struct.unpack_from('>I',x,i+8)[0]
def fields(x):
 n=struct.unpack_from('>I',x)[0];i=4;res={}
 for j in range(n):
  h,t,f=struct.unpack_from('>IHH',x,i);start=i;i+=8
  if f&0x80 or f&0x1c:
   count,size=struct.unpack_from('>II',x,i);i+=8
   if t in (0x12,0x13):
    for m in range(count):
     l=struct.unpack_from('>I',x,i)[0];i+=4+l*(t-0x11)
   elif t==0x38:
    for m in range(count):
     fl=struct.unpack_from('>H',x,i)[0]
     i+={12:14,13:18,15:54}.get(fl,50)
   else:i+=count*({0x22:8,0x20:12}.get(t,size))
  elif t in (0x12,0x13):
   l=struct.unpack_from('>I',x,i)[0];i+=4+l*(t-0x11)
  else:i+={1:1,2:1,5:1,6:1,7:2,8:2,9:4,10:4,11:8,12:8,13:4,14:8,0x20:12,0x30:8,0x31:12,0x32:12,0x33:16,0x34:16,0x35:16}[t]
  res[h]=x[start:i]
 assert i==len(x),(i,len(x))
 return res
def resources(f):
 return {(g,k):get() for t,g,k,get in read(f) if t==0xb1b104}
def arr(x,key):
 pos=x.find(struct.pack('>I',key))
 if pos==-1:return []
 n,l=struct.unpack_from('>2I',x,pos+8)
 assert n<1000 and l==12
 return [struct.unpack_from('>I',x,pos+16+12*i)[0] for i in range(n)]
def rows(f):return {(t,g,k):get()for t,g,k,get in read(f)}
def pack(out,d):
 body=bytearray(96);ix=bytearray(struct.pack('<II',4,0))
 for (t,g,k),v in sorted(d.items()):
  ix+=struct.pack('<6IHH',t,g,k,len(body),len(v)|0x80000000,len(v),0,1)
  body+=v
 struct.pack_into('<4sI',body,0,b'DBPF',3)
 struct.pack_into('<III',body,36,len(d),0,len(ix))
 struct.pack_into('<II',body,60,3,len(body))
 out.write_bytes(body+ix)
 assert rows(out)==d
