"""Construye candidato 2.0, sin escribir barometer-latest.json. Python 3.12 stdlib."""
import csv, datetime as dt, io, json, math, pathlib, urllib.request, urllib.parse
from collections import defaultdict
CODES = ['ARG','BRA','CHL','COL','CRI','ESP','MEX','PER','URY']
NAMES = dict(zip(CODES,['Argentina','Brazil','Chile','Colombia','Costa Rica','Spain','Mexico','Peru','Uruguay']))
WEIGHTS = {'human':.2,'climate':.25,'circularity':.15,'inclusion':.2,'governance':.2}
WB = {
  'life': ('SP.DYN.LE00.IN',2024,'years'),
  'carbon': ('EN.GHG.CO2.RT.GDP.PP.KD',2024,'kg CO2e / 2021 PPP USD'),
  'renewable': ('EG.FEC.RNEW.ZS',2021,'% final energy'),
  'labor': ('SL.TLF.CACT.FM.ZS',2025,'% female/male participation'),
  'internet': ('IT.NET.USER.ZS',2024,'% population'),
  'corruption': ('GOV_WGI_CC_SC',2025,'score 0–100'),
  'law': ('GOV_WGI_RL_SC',2025,'score 0–100'),
  'gdp': ('NY.GDP.MKTP.PP.KD',2019,'2021 PPP USD')
}
SOURCE = {}
RAW = {code:{} for code in CODES}
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Empresability-Barometer/2.0'})
    with urllib.request.urlopen(req,timeout=45) as response:
        assert response.status==200, (url,response.status)
        return response.read()
def getjson(url): return json.loads(get(url))
def entry(code,key,year,v):
    assert math.isfinite(v) and v>=0,(code,key,year,v)
    assert str(year) not in RAW[code].setdefault(key,{}),(code,key,year)
    RAW[code][key][str(year)]=v
for key,(indicator,year,unit) in WB.items():
    url='https://api.worldbank.org/v2/country/'+';'.join(CODES)+'/indicator/'+indicator+'?source=2&date='+str(year-1)+':'+str(year)+'&format=json&per_page=100'
    obj=getjson(url)
    assert len(obj)==2 and obj[0]['pages']==1 and isinstance(obj[1],list),(key,obj)
    SOURCE[key]={'series':indicator,'label':obj[1][0]['indicator']['value'],'unit':unit,'url':url,'dataset_last_updated':obj[0].get('lastupdated'),'year':year}
    for r in obj[1]:
        if r['value'] is not None and r['countryiso3code'] in RAW and int(r['date']) in (year,year-1):
            assert r['indicator']['id']==indicator
            entry(r['countryiso3code'],key,int(r['date']),float(r['value']))
# UNDP 2025 HDR (education goalpost: 15 years; no fabricated completion values)
url='https://hdr.undp.org/sites/default/files/2025_HDR/HDR25_Composite_indices_complete_time_series.csv'
data=list(csv.DictReader(io.StringIO(get(url).decode('utf-8-sig',errors='strict'))))
SOURCE['school']={'series':'mys','label':'Mean years of schooling, adults 25+','unit':'years','url':url,'dataset_release':'2025-05-06','year':2023}
for row in data:
    code=row.get('iso3')
    if code in RAW:
        for year in (2022,2023):
            v=row.get('mys_'+str(year),'').strip()
            if v and v not in ('..','NA'): entry(code,'school',year,float(v))
# UNEP/IRP 1970–2019 published dataset: exact official CC BY 4.0 observations.
base='https://energydata.info/api/3/action/datastore_search'
params={'resource_id':'cb390844-66ec-4559-ac1a-e153bb94ee98','limit':300,'fields':'Country,Category,Flow code,Flow unit,2018,2019','filters':json.dumps({'Country':list(NAMES.values()),'Flow code':['DMC','RMC']})}
url=base+'?'+urllib.parse.urlencode(params)
obj=getjson(url); assert obj['success']
material=obj['result']['records']; assert obj['result']['total']==len(material)
flows=defaultdict(list)
for r in material:
    code=next(c for c,n in NAMES.items() if n==r['Country'])
    assert r['Flow unit']=='t'
    flows[code,r['Flow code']].append(r)
for flow,key,n in [('DMC','dmc',11),('RMC','footprint',4)]:
    SOURCE[key]={'series':flow,'label':'Domestic material consumption' if flow=='DMC' else 'Raw material consumption (material footprint)','unit':'kg / 2021 PPP USD','raw_unit':'tonnes','url':url,'dataset_release':'2022-03-30','year':2019,'denominator':'NY.GDP.MKTP.PP.KD'}
    for code in CODES:
        rs=flows[code,flow]
        if len(rs)!=n or len({r['Category'] for r in rs})!=n: continue
        for year in (2018,2019):
            y=str(year)
            if not all(isinstance(r[y],(int,float)) for r in rs) or y not in RAW[code].get('gdp',{}): continue
            tonnes=sum(r[y] for r in rs)
            entry(code,key,year,1000*tonnes/RAW[code]['gdp'][y])
# Normalización fija, independiente de la muestra. Valores 50 en anclas de intensidad.
def clamp(x):return max(0,min(100,x))
def normal(key,v):
    if key=='life': return clamp(100*(v-20)/65)
    if key=='school': return clamp(100*v/15)
    if key=='carbon': return 100/(1+v/.2)
    if key in ('dmc','footprint'): return 100/(1+v/1)
    if key=='labor': return min(v,10000/v) if v else 0
    return clamp(v)
PILLARS={'human':['life','school'],'climate':['carbon','renewable'],'circularity':['footprint','dmc'],'inclusion':['labor','internet'],'governance':['corruption','law']}
def compute(code,lag):
    values={}
    for key in [k for keys in PILLARS.values() for k in keys]:
        year=SOURCE[key]['year']-lag
        v=RAW[code].get(key,{}).get(str(year))
        if v is not None: values[key]=normal(key,v)
    pillars={p:sum(values[k] for k in keys)/2 for p,keys in PILLARS.items() if all(k in values for k in keys)}
    index=math.prod(pillars[p]**WEIGHTS[p] for p in WEIGHTS) if len(pillars)==5 else None
    return values,pillars,index
pilot=json.loads(pathlib.Path('barometer-latest.json').read_text())
countries=[]
for c in pilot['countries']:
    code=c['code']; v,p,i=compute(code,0); v0,p0,i0=compute(code,1)
    out={k:c.get(k) for k in ['code','name','region','empresability_focus']}
    out.update({'official_index':round(i,1) if i is not None else None,'delta_yoy':round(i-i0,1) if i is not None and i0 is not None else None,'coverage_pct':10*len(v),'pillars':{k:round(val,1) for k,val in p.items()},'last_source_update':None,'status':'source_verified' if i is not None else 'pending_source_coverage','reference_year_min':2019,'reference_year_max':2025,'previous_coverage_pct':10*len(v0),'missing_indicators':[k for keys in PILLARS.values() for k in keys if k not in v]})
    countries.append(out)
    print('RESULT',json.dumps(out,ensure_ascii=False))
    print('RAW',code,json.dumps(RAW[code],separators=(',',':')))
for k,v in SOURCE.items(): print('SOURCE',k,json.dumps(v,ensure_ascii=False,separators=(',',':')))
# Fail closed if original five incomplete; second-wave countries may remain unranked.
assert all(c['official_index'] is not None for c in countries if c['code'] in ['ESP','MEX','BRA','CHL','COL']), 'Falta fuente en base original; detener publicación'
now=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
audit={'retrieved_at':now,'source_catalog':SOURCE,'raw_observations':RAW,'irp_material_rows':material,'weights':WEIGHTS,'pillars':PILLARS,'normalization':{'life':[20,85],'school':[0,15],'carbon':'100/(1+x/0.2)','footprint':'100/(1+x/1)','dmc':'100/(1+x/1)','labor':'min(x,10000/x), 0 if x=0','other':'clip(x,0,100)'},'results':countries}
pathlib.Path('audit-v2.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print('AUDIT_COMPLETE',now, sum(c['official_index'] is not None for c in countries))
