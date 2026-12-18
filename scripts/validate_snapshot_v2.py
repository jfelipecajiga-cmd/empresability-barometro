import json, math, pathlib, sys
a=json.loads(pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'audit/barometer-v2-2026-12-18.json').read_text())
weights={'human':.2,'climate':.25,'circularity':.15,'inclusion':.2,'governance':.2}
assert abs(sum(weights.values())-1)<1e-10
old={r['code']:r for r in a['results']}
assert len(a['countries_order'])==len(set(a['countries_order']))==9
for i,c in enumerate(a['countries_order']):
    v={k:x['current'][i] for k,x in a['wb'].items()}
    v['school']=a['school']['current'][i]
    gdp=a['gdp']['current'][i]*1e6
    assert gdp>0
    for k,f in [('dmc','DMC'),('footprint','RMC')]:
        arr=a['material']['flows'][c][f][1]
        assert len(arr)==len(a['material']['categories'][f])
        v[k]=sum(arr)*1000/gdp
    assert len(v)==10 and all(math.isfinite(x) and x>=0 for x in v.values())
    clip=lambda x:max(0,min(100,x))
    norm={'life':clip(100*(v['life']-20)/65),'school':clip(100*v['school']/15),'carbon':100/(1+v['carbon']/.2),'renewable':clip(v['renewable']),'dmc':100/(1+v['dmc']),'footprint':100/(1+v['footprint']),'labor':min(v['labor'],10000/v['labor']) if v['labor'] else 0,'internet':clip(v['internet']),'corruption':clip(v['corruption']),'law':clip(v['law'])}
    p={'human':(norm['life']+norm['school'])/2,'climate':(norm['carbon']+norm['renewable'])/2,'circularity':(norm['dmc']+norm['footprint'])/2,'inclusion':(norm['labor']+norm['internet'])/2,'governance':(norm['corruption']+norm['law'])/2}
    idx=round(math.prod(p[k]**weights[k] for k in weights),1)
    assert old[c]['official_index']==idx and old[c]['coverage_pct']==100 and old[c]['delta_yoy'] is None
    for k,x in p.items(): assert abs(round(x,1)-old[c]['pillars'][k])<1e-9
    print(c, idx, '10/10', 'delta unavailable')
if len(sys.argv)>2:
    feed=json.loads(pathlib.Path(sys.argv[2]).read_text())
    assert feed['meta']['formula']=='geometric_weighted_v2'
    assert feed['meta']['weights']==weights
    assert len(feed['countries'])==9
    for row in feed['countries']:
        r=old[row['code']]
        for k in ['official_index','coverage_pct','delta_yoy','pillars']:assert row[k]==r[k],(row['code'],k)
    print('FEED MATCH')
print('AUDIT VALIDATED: 90/90 current observations; no unsupported annual delta')
