"""Isolated package for building quotas. No native hooks or changes to unlock requirements."""
from local import *
QUOTAS='002_TrinityUnited_Counts.package'
# Keep integers exactly representable even when read through the float module field.
# 999999 is also the game's maximum positive landmark grant per transaction.
MAX=999999
LAND=(B,0x318e8443)
CHURCH=(0x46efc700,0x4ab39a17)
TOWER=(0x61efc700,0x49d990b9)
LEAF=0xcc8be51
ONE=0xec5d62e
SHARED=0xe51c90f
LAND_TEMPLATE=(0x48e0c000,0x4e01e311)
TOWER_BASES=(0x8441115e,0xd381a8c4)
TOWER_COUNT=0xd645f81f
TOWER_CAPS=(TOWER_COUNT,0x9f886438,0xd1e14fc2,0x1e0bc8e7,0x4771d070,0x8a63a7b6)
HOUSE_COUNT=0x18203086
def source():
    d=sim|ep
    for name in ('Worship','London','Berlin','Paris'):
        d.update(resources(E/('SimCityDLC'+name+'-Scripts_276985846.package')))
    return d
def patch_caps(v,targets):
    p=fields(v)
    ids=refs(p,BINS)
    a=bytearray(p[CAPS])
    assert len(set(ids))==len(ids) and len(ids)*4+16==len(a) and targets.keys()<=set(ids)
    assert a[:8]==word(CAPS)+word(0x0009809c)
    for k,n in targets.items():
        offset=16+4*ids.index(k)
        assert a[offset:offset+4]==word(n)
        a[offset:offset+4]=word(MAX)
    assert v.count(p[CAPS])==1
    return v.replace(p[CAPS],bytes(a))
def build_limits():
    d=source()
    out={}
    base=fields(d[LAND_TEMPLATE])
    assert ref(base,SHARED)==0x4b427c97 and ref(base,COUNT)==0x7d11699a
    assert base[LEAF][8:]==struct.pack('>f',1.)
    quotas={0x4b427c97:3,0x3b6116bf:3}
    for (g,k),v in d.items():
        if word(LAND_TEMPLATE[1]) not in v or key(v,PAR)!=LAND_TEMPLATE[1]:continue
        p=fields(v)
        assert g&65535==0xc000 and LEAF not in p and COUNT not in p and SHARED not in p
        i=ref(p,ONE)
        assert i is not None and i not in quotas
        quotas[i]=1
        # Leave building records in their original packages. Overriding a
        # child independently broke lot behavior for base-game landmarks.
    assert len(quotas)==24 and set(quotas)==set(refs(fields(d[LAND]),BINS))
    out[(P,*LAND)]=patch_caps(d[LAND],quotas)
    assert ref(fields(d[0x46efc000,0x05498a6d]),COUNT)==HOUSE_COUNT
    out[(P,*CHURCH)]=patch_caps(d[CHURCH],{HOUSE_COUNT:4})
    # Keep the six correlated counters in sync across EP1 and the add-on.
    assert tuple(refs(fields(d[TOWER]),BINS)[:6])==TOWER_CAPS
    out[(P,*TOWER)]=patch_caps(d[TOWER],dict.fromkeys(TOWER_CAPS,8))
    for k in TOWER_BASES:
        idx=(0x61efc000,k)
        p=fields(d[idx])
        assert ref(p,COUNT)==TOWER_COUNT and p[COUNT][8:]==word(TOWER_COUNT)+bytes(8)
    assert len(out)==3
    return out
if __name__=='__main__':print('Quota records',len(build_limits()))
