import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdq import sparql
# which P31 types of P220 items are (subclasses of) language / language variety
q='''SELECT DISTINCT ?t ?tl WHERE { ?i wdt:P220 [] ; wdt:P31 ?t . ?t wdt:P279* ?lang . VALUES ?lang { wd:Q34770 wd:Q1288568 wd:Q33384 wd:Q20162172 wd:Q17376908 wd:Q25295 wd:Q838296 wd:Q45762 wd:Q2315359 }
 OPTIONAL { ?t rdfs:label ?tl FILTER(LANG(?tl)="en") } }'''
print('langtypes',len(sparql(q,'P220_langtypes')))
q='''SELECT ?t ?tl (COUNT(DISTINCT ?i) AS ?n) WHERE { ?i wdt:P220 [] ; wdt:P31 ?t . OPTIONAL { ?t rdfs:label ?tl FILTER(LANG(?tl)="en") } } GROUP BY ?t ?tl'''
print('alltypes',len(sparql(q,'P220_alltypes')))
for p in ['P297','P298','P299','P300','P498']:
    q=f'''SELECT ?t ?tl (COUNT(DISTINCT ?i) AS ?n) WHERE {{ ?i wdt:{p} [] ; wdt:P31 ?t . OPTIONAL {{ ?t rdfs:label ?tl FILTER(LANG(?tl)="en") }} }} GROUP BY ?t ?tl'''
    print(p,'alltypes',len(sparql(q,p+'_alltypes')))
