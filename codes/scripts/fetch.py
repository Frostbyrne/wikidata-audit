import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdq import sparql
PROPS=['P297','P298','P299','P300','P220','P498']
out={}
for p in PROPS:
    q1=f'''SELECT ?item ?st ?val ?rank ?end ?start ?reason WHERE {{
  ?item p:{p} ?st . ?st ps:{p} ?val ; wikibase:rank ?rank .
  OPTIONAL {{ ?st pq:P582 ?end }} OPTIONAL {{ ?st pq:P580 ?start }} OPTIONAL {{ ?st pq:P2241 ?reason }} }}'''
    rows=sparql(q1,p+'_st')
    q2=f'''SELECT ?item ?label ?mul ?sl (GROUP_CONCAT(DISTINCT ?t;separator="|") AS ?types) (GROUP_CONCAT(DISTINCT ?c;separator="|") AS ?countries) (GROUP_CONCAT(DISTINCT ?dis;separator="|") AS ?dissolved) WHERE {{
  {{ SELECT DISTINCT ?item WHERE {{ ?item p:{p} [] }} }}
  OPTIONAL {{ ?item rdfs:label ?label FILTER(LANG(?label)="en") }}
  OPTIONAL {{ ?item rdfs:label ?mul FILTER(LANG(?mul)="mul") }}
  OPTIONAL {{ ?item wikibase:sitelinks ?sl }}
  OPTIONAL {{ ?item wdt:P31 ?t }} OPTIONAL {{ ?item wdt:P17 ?c }} OPTIONAL {{ ?item wdt:P576 ?dis }}
}} GROUP BY ?item ?label ?mul ?sl'''
    meta=sparql(q2,p+'_meta')
    al=[]
    print(p,len(rows),len(meta),len(al),flush=True)
# extra for P300: P131 parents and their P300; native labels in all languages for name matching
q=f'''SELECT ?item ?parent ?pcode WHERE {{ ?item wdt:P300 [] ; wdt:P131 ?parent . OPTIONAL {{ ?parent wdt:P300 ?pcode }} }}'''
print('P131',len(sparql(q,'P300_P131')))
# P17 of country-level codes for P300 prefix check: country items with P297
q=f'''SELECT ?c ?a2 WHERE {{ ?c wdt:P297 ?a2 }}'''
print('ctry',len(sparql(q,'ctry_a2')))
