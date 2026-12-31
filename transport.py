"""Build on RC2 Plus. Change only the free-standing path types and the ploppable interchange."""
from local import *
from math import hypot
V=0x40e1c400
MODES=(0,4,5,1,6,7,2,8,9,3,10,11)
INTER=0x7dba9802
SURF=0x587d51b9
SPAN=0x044dd5a5
REG=0x69e76b61
NO_DRAW=0xe49a5dc8
TRACK=0x7b7a0394
REG_RAIL=(TRACK,0xc24e2ff4,0x5509dda9,0x6f140e38)
REG_HW=(H,0x4cb8f48e,0xf77cacd0)
ALT=0xbf074656
TEX=0x2f4e681c
MASK=0xccb7fd5
UV=0xccb7fd0
CURVE=0xcaa680d
LOC=(0xa98eaf0,0x2fabf01,0x51470029)
def filters(q,drop,attach):
    old=refs(q,F)
    assert set(drop)<=set(old) and len(old)==len(set(old))
    values=[v for v in old if v not in drop]
    values.extend(n for n in attach if n not in values)
    assert q[F][16:]==b''.join(word(i)+bytes(8)for i in old)
    q[F]=q[F][:8]+word(len(values))+word(12)+b''.join(word(i)+bytes(8)for i in values)
    assert refs(q,F)==values

def roads(out):
    # The city bulldozer uses different filters for surface paths and complete
    # spans. A region-only road has different editing tolerances on both sides.
    bulldoze=flatten(data,T,0x9730f3a0)
    assert [ref(bulldoze,h) for h in (0xe8ba0c6,0xe8ba0c7)]==[SURF,SPAN]
    assert REG in refs(fields(cli[T,0x6b28471c]),0xdc296ae)
    simedit=(0xb7e3a39,0xb7e3a3b,0xb91f4b1)
    viewedit=(0xddee941,0xddee949,0xddee953,0xddee95d,0xddf36fc)
    controls=(0xb7e3a3a,0xce22648,0xdb8043f,0xf110f32,0xf35f342,0x107caa13)
    for k in REG_HW+REG_RAIL:
        donor=A if k in REG_HW else RAIL
        on_ground=k in (H,TRACK,0x6f140e38)
        flag=SURF if on_ground else SPAN
        stock=network(k)
        assert flag in refs(network(donor if on_ground else (0x943a5572 if donor==A else 0xd6730e29)),F)
        q=stock.copy()
        filters(q,{REG},[flag])
        # Include the city's path-editing fields without inheriting city lot,
        # portal creation, zone, upgrade or routing properties.
        for h in simedit:
            assert h not in q
            q[h]=network(donor)[h]
        assert all(q[h]==v for h,v in stock.items() if h!=F)
        out[P,N,k]=encode(q)
        current=flatten(data,V,k)
        new=current.copy()
        editor=flatten(data,V,donor)
        for h in (*viewedit,*controls):
            new[h]=editor[h]
        assert all(new[h]==current[h] for h in (0x9532375,0x9532377,0xea241ea,0xe250843))
        out[P,V,k]=encode(new)
    # City-facing arms on the original exits. Leave the protected internal
    # fork, map portals, and inter-city routes intact.
    excluded=set(refs(flatten(data,T,0x12e3214b),0xdc296ae))
    assert NO_DRAW in excluded
    for k in (BR,0x61dc7636):
        q=network(k)
        assert set(refs(q,F))&excluded=={NO_DRAW}
        filters(q,{NO_DRAW},[])
        out[P,N,k]=encode(q)
    # Original passenger station and native heavy rail button stay in place.
    rail=fields(cli[T,0xdaf66078]);duplicate=fields(r[T,ALT])
    assert ref(rail,NET)==ref(duplicate,NET)==RAIL
    assert set(refs(duplicate,MENU))<=set(refs(rail,MENU))
    del out[P,T,ALT]
    loc=json.loads(raw[LOC])
    for i,name in [('0x00000001','Regional Heavy Rail Tracks'),('0x71000049','City Rail Tracks')]:
        assert loc.pop(i)==name
        assert not any(word(LOC[2])+word(int(i,16)) in v for (t,g,k),v in out.items() if t==P)
    out[LOC]=json.dumps(loc,indent=2).encode()

def grade(raw):
    # The terrain pass reads the green channel above 0.45. No full-strength
    # color/normal fragment should survive the 0.5 decal threshold.
    assert struct.unpack_from('>6I',raw)==(2,128,128,8,8,21)
    out=bytearray(raw[:24])
    p=24
    for i in range(8):
        n=4*(128>>i)**2
        assert raw[p:p+4]==word(n)
        p+=4
        orig=raw[p:p+n];p+=n
        assert orig[::4]==orig[1::4]==orig[2::4]==orig[3::4]
        layer=bytearray(n)
        layer[1::4]=bytes(0 if v==0 else (109+v*6//115 if v<115 else 115+(v-115)*6//140) for v in orig[1::4])
        assert all((u>=115)==(v>=115) for u,v in zip(orig[1::4],layer[1::4],strict=True))
        assert max(layer)<128
        out+=word(n)+layer
    assert p==len(raw)==len(out)
    return bytes(out)
def interchanges(out):
    for step,slot in enumerate(MODES):
        unit=INTER+16*slot
        idx=P,M,unit
        q=fields(raw[idx])
        assert refs(q,0xcc8fe7a)[:5]==[A,H,H,X,X]
        # Only the outer endpoint of the city's first arm moves. The fork,
        # deck, direction, through lanes and all internal links stay fixed.
        pts=bytearray(q[CURVE])
        x,y,z,x1,y1,z1=struct.unpack_from('>6f',pts,16)
        assert abs(hypot(x-x1,y-y1)-60)<.01 and z==1. and z1==2.25
        struct.pack_into('>ff',pts,16,x*1.76,y*1.76)
        q[CURVE]=bytes(pts)
        if step:
            tex=TEX,0,ref(q,MASK)
            assert tex[2]==0x7dba9d10+slot
            out[tex]=grade(raw[tex])
            assert struct.unpack_from('>2f',q[UV],8)==(1,1)
            assert all(q[h][8:]==bytes(16) for h in (0xd02d58a,0xd02d58b))
            q[UV]=q[UV][:8]+struct.pack('>2f',16.,16.)
        out[idx]=encode(q)
def build_roads():
    out=raw.copy()
    roads(out)
    interchanges(out)
    return out
if __name__=='__main__':
    out=build_roads()
    print(len(out),'resources',len(raw.keys()-out.keys()),'duplicate tool removed.')
