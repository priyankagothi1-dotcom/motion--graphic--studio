import json,glob,os,re
b=os.path.join(os.path.dirname(__file__),'..'); o={}
for i in range(1,12):
    p=f'{b}/public/seq/s{i}/track.json'
    if os.path.exists(p): o[f's{i}']=json.load(open(p))
json.dump(o,open(f'{b}/src/tracks.json','w')); print({k:len(v) for k,v in o.items()},sum(map(len,o.values())))
