import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdq import entity
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
d=json.load(open(os.path.join(BASE,'results.json')))
alloc={'retired_639_3_code_active':8,'withdrawn_code_on_existing_entity':6,'superseded_code_alongside_current_code':4,'nonexistent_code':6,'non_ISO_alternative_code_(county_number)':3,
'local_use_code_qaa-qtz_at_normal_rank':1,'malformed_value':1,'numeric_code_in_alphabetic_property':1,'name_mismatch':5,'P300_parent_inconsistent':3,'language_code_on_lower-similarity_item_(dialect/group)':2}
rng=random.Random(20261207)
sample=[]
for cls,n in alloc.items():
    pool=[f for f in d['flags'] if f['final_class']==cls and f['level']!='info']
    pool.sort(key=lambda f:f['id'])
    sample+=rng.sample(pool,min(n,len(pool)))
def digest(qid,prop,val):
    e=entity(qid)['entities']; e=list(e.values())[0]
    cl=e.get('claims',{})
    out={'qid':e['id'],'label_en':e.get('labels',{}).get('en',{}).get('value') or e.get('labels',{}).get('mul',{}).get('value'),
         'desc_en':e.get('descriptions',{}).get('en',{}).get('value'),'P31':[c['mainsnak'].get('datavalue',{}).get('value',{}).get('id') for c in cl.get('P31',[])],
         'P576':[c['mainsnak'].get('datavalue',{}).get('value',{}).get('time') for c in cl.get('P576',[])],
         'P17':[c['mainsnak'].get('datavalue',{}).get('value',{}).get('id') for c in cl.get('P17',[])],
         'P131':[c['mainsnak'].get('datavalue',{}).get('value',{}).get('id') for c in cl.get('P131',[]) if c['rank']!='deprecated'],
         'stmts':[]}
    for c in cl.get(prop,[]):
        out['stmts'].append({'value':c['mainsnak'].get('datavalue',{}).get('value'),'rank':c['rank'],'quals':{k:[q.get('datavalue',{}).get('value') for q in v] for k,v in c.get('qualifiers',{}).items()},'n_refs':len(c.get('references',[]))})
    return out
res=[]
for f in sample:
    qids=[f['qid']] if 'qid' in f else [i['qid'] for i in f['items']]
    if f['final_class'].startswith('language_code_on'): qids=f['items'] and [i['qid'] for i in f['items']]
    res.append({'flag':f,'live':[digest(q,f['property'],f['value']) for q in qids]})
json.dump(res,open(os.path.join(BASE,'cache','sample_live.json'),'w'),ensure_ascii=False,indent=1)
print(len(res))
