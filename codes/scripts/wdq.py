import hashlib, json, os, time, urllib.request, urllib.parse, urllib.error
UA='search-parity-wd-audit/1.0 (https://github.com/Frostbyrne/wikidata-audit)'
CACHE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cache')
_last=[0.0]
def _throttle(gap=1.2):
    d=time.time()-_last[0]
    if d<gap: time.sleep(gap-d)
    _last[0]=time.time()
def sparql(q, tag='q'):
    h=hashlib.sha1(q.encode()).hexdigest()[:16]
    fn=os.path.join(CACHE,f'sparql_{tag}_{h}.json')
    if os.path.exists(fn): return json.load(open(fn))['results']['bindings']
    back=5
    for attempt in range(8):
        _throttle()
        req=urllib.request.Request('https://query.wikidata.org/sparql?'+urllib.parse.urlencode({'query':q}),headers={'User-Agent':UA,'Accept':'application/sparql-results+json'})
        try:
            data=urllib.request.urlopen(req,timeout=300).read()
            j=json.loads(data)
            open(fn,'wb').write(data)
            return j['results']['bindings']
        except urllib.error.HTTPError as e:
            ra=e.headers.get('Retry-After')
            wait=int(ra) if ra and ra.isdigit() else back
            print('HTTP',e.code,'wait',wait,flush=True); time.sleep(wait); back*=2
        except Exception as e:
            print('ERR',e,'wait',back,flush=True); time.sleep(back); back*=2
    raise RuntimeError('failed '+tag)
def entity(qid):
    fn=os.path.join(CACHE,f'entity_{qid}.json')
    if os.path.exists(fn): return json.load(open(fn))
    back=5
    for attempt in range(6):
        _throttle()
        try:
            data=urllib.request.urlopen(urllib.request.Request(f'https://www.wikidata.org/wiki/Special:EntityData/{qid}.json',headers={'User-Agent':UA}),timeout=120).read()
            j=json.loads(data); open(fn,'wb').write(data); return j
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            print('HTTP',e.code,flush=True); time.sleep(back); back*=2
    raise RuntimeError(qid)
def labels_aliases(qids, langs=None, tag='la'):
    """wbgetentities in batches of 50; returns {qid:{'labels':[...],'aliases':[...]}}; cached compactly per batch."""
    out={}
    qids=sorted(set(qids))
    for i in range(0,len(qids),50):
        batch=qids[i:i+50]
        h=hashlib.sha1(('|'.join(batch)+str(langs)).encode()).hexdigest()[:16]
        fn=os.path.join(CACHE,f'wbge_{tag}_{h}.json')
        if not os.path.exists(fn):
            params={'action':'wbgetentities','ids':'|'.join(batch),'props':'labels|aliases','format':'json'}
            if langs: params['languages']='|'.join(langs)
            back=5
            while True:
                _throttle(1.0)
                try:
                    j=json.loads(urllib.request.urlopen(urllib.request.Request('https://www.wikidata.org/w/api.php?'+urllib.parse.urlencode(params),headers={'User-Agent':UA}),timeout=120).read())
                    break
                except Exception as e:
                    print('ERR',e,flush=True); time.sleep(back); back=min(back*2,300)
            comp={}
            for q,e in j.get('entities',{}).items():
                comp[q]={'labels':sorted({v['value'] for v in e.get('labels',{}).values()}),'aliases':sorted({a['value'] for v in e.get('aliases',{}).values() for a in v})}
            json.dump(comp,open(fn,'w'),ensure_ascii=False)
        out.update(json.load(open(fn)))
    return out
