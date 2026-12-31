"""Player interchange internal paths. Stock regional exits keep the original network."""
from transport import *
PRIVATE=0x7dba9f80
INTERNAL=0x2c7c7986
ENTRY=0xda69d6f
INDICES,SPANS,TANGENTS=0xcaa6832,0xcaa6841,0xcb00ed8
PATHS,SCOPE,CONNECT=0xcc8fe7a,0xd9a4e54,0xd9aa2bb
GLOBAL,LOCAL=0x57572dac,0xf44f784a
FIRST,BOTH,NONE=0xf0f61ced,0xcc13f2b0,0xc186da37
OLD_ROADS='b5f1ab0df5e441cb18198e12c9e1f9f32cc8c9d86d08ec543fb1340288dfa7da'
def chunks(q,h):
    n,w=struct.unpack_from('>2I',q[h],8)
    assert w in (4,12) and len(q[h])==16+w*n
    return [q[h][16+i*w:16+(i+1)*w]for i in range(n)]
def change(q,h,items):
    prev=chunks(q,h)
    assert all(len(s)==len(prev[0]) for s in items)
    q[h]=q[h][:8]+word(len(items))+q[h][12:16]+b''.join(items)
def private_type(old):
    # Keep X's lanes and utility filters, leave the protected regional path alone.
    # This type is an internal path with the city's surface bulldozer filter as a fallback.
    q=fields(old[P,N,X])
    assert ref(q,0xe52348e)==X and 0xe52348e not in network(0x459af036)
    del q[0xe52348e]
    filters(q,{REG},[INTERNAL,SURF])
    for h in (0xb7e3a39,0xb7e3a3b,0xb91f4b1):
        q[h]=network(0x459af036)[h]
        assert q[h]==fields(old[P,N,H])[h]
    # The ramp mesh supplies the visible surface. Only use the highway's
    # selection preview and its editing settings when a path is targeted.
    v=flatten(data,V,X)
    donor=fields(old[P,V,H])
    for h in (0x9532377,0xddee941,0xddee949,0xddee953,0xddee95d,0xddf36fc,
              0xb7e3a3a,0xce22648,0xdb8043f,0xf110f32,0xf35f342,0x107caa13):
        v[h]=donor[h]
    return {(P,N,PRIVATE):encode(q),(P,V,PRIVATE):encode(v)}
def replace_core(q):
    # The old hidden crossbar was split into two separate path IDs at placement.
    # Supply three 128 m paths up front, with an explicit vertex at their common junction.
    pos,tan=chunks(q,CURVE),chunks(q,TANGENTS)
    spans=[int.from_bytes(b,'big') for b in chunks(q,SPANS)]
    assert spans[:10]==list(range(10)) and spans[-1]==35
    assert len(pos)==len(tan)==36 and tan[6]==tan[7]
    assert chunks(q,INDICES)==list(map(word,range(36)))
    assert refs(q,PATHS)[:5]==[A,H,H,X,X]
    assert refs(q,SCOPE)==[GLOBAL]*5+[LOCAL]*6
    assert refs(q,CONNECT)==[NONE]*3+[BOTH]*2+[NONE]*6
    # Share exact endpoints with the avenue and both highway stubs.
    # Original endpoints 6 and 7 differ by rounding from 3 and 4 on some angles.
    change(q,CURVE,pos[:6]+[pos[3],pos[9],pos[9],pos[4],pos[1],pos[9]]+pos[10:])
    change(q,TANGENTS,tan[:6]+[tan[6]]*4+tan[8:])
    change(q,INDICES,list(map(word,range(38))))
    change(q,SPANS,list(map(word,list(range(12))+[i+2 for i in spans[10:]])))
    for h,core in [
        (PATHS,[word(PRIVATE)+word(P)+word(N)]*3),
        (SCOPE,[word(GLOBAL)+bytes(8)]*3),
        # First segment snaps to the existing left approach and creates
        # the center. All four subsequent endpoints already have a node.
        (CONNECT,[word(i)+bytes(8)for i in (FIRST,BOTH,BOTH)])]:
        items=chunks(q,h)
        change(q,h,items[:3]+core+items[5:])
def update(previous):
    new=previous.copy()
    extra=private_type(previous)
    assert extra.keys().isdisjoint(previous)
    new.update(extra)
    # Use the same path lookup as a stock facility with internal roads.
    reference=word(ENTRY)+word(0x208000)+word(INTERNAL)+bytes(8)
    assert reference in sim[U,0x99e9d683] and reference in sim[U,0x5244a0a5]
    for slot in MODES:
        unit=INTER+16*slot
        m=fields(previous[P,M,unit]);u=fields(previous[P,U,unit])
        assert ENTRY not in u
        u[ENTRY]=reference
        replace_core(m)
        new[P,M,unit]=encode(m);new[P,U,unit]=encode(u)
    return new
