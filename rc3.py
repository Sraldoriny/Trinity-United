from fork import *
from limits import QUOTAS, build_limits
manifest=json.loads((ROOT/'RC3-files.json').read_text())['files']
folder=ROOT/'out/Payload/SimCityData'
folder.mkdir(exist_ok=True,parents=True)
for name,db in [(ROADS,update(build_roads())),(QUOTAS,build_limits())]:
    dest=folder/name
    pack(dest,db)
    assert sha(dest)==manifest['SimCityData'+chr(92)+name]
    print('Verified',name)
