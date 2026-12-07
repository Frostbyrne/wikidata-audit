import sys, os, json, re, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdq import UA, _throttle
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
d=json.load(open(os.path.join(BASE,'results.json')))
cc=set()
for f in d['flags']:
    if f['property']=='P300' and f['class'] in ('withdrawn_code_active','code_not_in_any_registry','P300_parent_inconsistent','name_mismatch') and f.get('rank')!='DeprecatedRank' and not f.get('end'):
        cc.add(f['value'].split('-')[0])
for c,_ in d['coverage']['P300']['missing_codes']: cc.add(c.split('-')[0])
out={}
fn=os.path.join(BASE,'registry','wikipedia_iso3166_2_crosscheck.json')
if os.path.exists(fn): out=json.load(open(fn))
for c in sorted(cc):
    if c in out: continue
    _throttle(1.0)
    url='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode({'action':'parse','page':f'ISO 3166-2:{c}','prop':'wikitext|revid','format':'json','formatversion':2,'redirects':1})
    j=json.loads(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=60).read())
    wt=j['parse']['wikitext']; rev=j['parse'].get('revid')
    m=re.search(r'\n==+\s*Changes\s*==+',wt)
    main=wt[:m.start()] if m else wt; chg=wt[m.start():] if m else ''
    pat=re.compile(r'(?<![A-Z0-9-])'+c+r'-[A-Z0-9]{1,3}(?![A-Za-z0-9])')
    cur=sorted(set(pat.findall(main))); ch=sorted(set(pat.findall(chg)))
    out[c]={'revid':rev,'current_codes':cur,'codes_in_changes_section':ch,'changes_text':chg[:6000]}
    print(c,rev,len(cur),len(ch),flush=True)
json.dump(out,open(fn,'w'),ensure_ascii=False,indent=0)
