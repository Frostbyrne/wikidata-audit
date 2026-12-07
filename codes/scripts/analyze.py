import sys, os, json, re, csv, unicodedata, difflib, hashlib, glob
from collections import defaultdict, Counter
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdq import sparql
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
REG=os.path.join(BASE,'registry')
WD='http://www.wikidata.org/entity/'
def q(u): return re.split(r'[/#]',u)[-1] if u else None

# ---------------- registries ----------------
def lj(f): return json.load(open(os.path.join(REG,f)))
r31=lj('isocodes_salsa/iso_3166-1.json')['3166-1']
r33=lj('isocodes_salsa/iso_3166-3.json')['3166-3']
r32=lj('isocodes_salsa/iso_3166-2.json')['3166-2']
h32=lj('iso3166_2_history.json')['codes']
cur={'P297':{},'P298':{},'P299':{}}
for e in r31:
    names=[e['name']]+[e[k] for k in ('official_name','common_name') if k in e]
    cur['P297'][e['alpha_2']]=names; cur['P298'][e['alpha_3']]=names; cur['P299'][e['numeric']]=names
wdn={'P297':{},'P298':{},'P299':{}}
for e in r33:
    d={'name':e['name'],'withdrawn':e.get('withdrawal_date'),'comment':e.get('comment'),'alpha_4':e.get('alpha_4')}
    if 'alpha_2' in e: wdn['P297'].setdefault(e['alpha_2'],[]).append(d)
    if 'alpha_3' in e: wdn['P298'].setdefault(e['alpha_3'],[]).append(d)
    if 'numeric' in e: wdn['P299'].setdefault(e['numeric'],[]).append(d)
cur['P300']={e['code']:[e['name']] for e in r32}
parent32={e['code']:e.get('parent') for e in r32}
type32={e['code']:e['type'] for e in r32}
wdn['P300']={c:[{'name':h['name'],'withdrawn':'after '+h['last_seen'][1]+' (last in iso-codes '+h['last_seen'][0]+')','first_seen':h['first_seen'][0]}] for c,h in h32.items() if c not in cur['P300']}
# 639-3
cur['P220']={}; scope={}; ltype={}
for row in csv.DictReader(open(os.path.join(REG,'iso-639-3.tab'),encoding='utf-8-sig'),delimiter='\t'):
    cur['P220'][row['Id']]=[row['Ref_Name']]; scope[row['Id']]=row['Scope']; ltype[row['Id']]=row['Language_Type']
for row in csv.DictReader(open(os.path.join(REG,'iso-639-3_Name_Index.tab'),encoding='utf-8-sig'),delimiter='\t'):
    if row['Id'] in cur['P220'] and row['Print_Name'] not in cur['P220'][row['Id']]: cur['P220'][row['Id']].append(row['Print_Name'])
macro=defaultdict(list); inmacro={}
for row in csv.DictReader(open(os.path.join(REG,'iso-639-3-macrolanguages.tab'),encoding='utf-8-sig'),delimiter='\t'):
    macro[row['M_Id']].append(row['I_Id']); inmacro[row['I_Id']]=row['M_Id']
RR={'C':'change','D':'duplicate','N':'non-existent','S':'split','M':'merge'}
wdn['P220']={}
for row in csv.DictReader(open(os.path.join(REG,'iso-639-3_Retirements.tab'),encoding='utf-8-sig'),delimiter='\t'):
    succ=[row['Change_To']] if row['Change_To'] else re.findall(r'\[([a-z]{3})\]',row['Ret_Remedy'] or '')
    wdn['P220'].setdefault(row['Id'],[]).append({'name':row['Ref_Name'],'withdrawn':row['Effective'],'reason':RR.get(row['Ret_Reason'],row['Ret_Reason']),'change_to':row['Change_To'] or None,'remedy':row['Ret_Remedy'] or None,'successors':succ})
# 4217
def x4217(fn,tag):
    out={}
    root=ET.parse(os.path.join(REG,fn)).getroot()
    for n in root.iter(tag):
        c=n.findtext('Ccy')
        if not c: continue
        out.setdefault(c,[]).append({'name':n.findtext('CcyNm'),'country':n.findtext('CtryNm'),'withdrawn':n.findtext('WthdrwlDt')})
    return out, root.get('Pblshd')
l1,pub1=x4217('list-one.xml','CcyNtry'); l3,pub3=x4217('list-three.xml','HstrcCcyNtry')
cur['P498']={c:sorted({e['name'] for e in v}) for c,v in l1.items()}
cur4217_ctry={c:sorted({e['country'] for e in v}) for c,v in l1.items()}
wdn['P498']={c:v for c,v in l3.items() if c not in cur['P498']}

# ---------------- wikidata ----------------
PROPS=['P297','P298','P299','P300','P220','P498']
def load(tag):
    fs=glob.glob(os.path.join(BASE,'cache',f'sparql_{tag}_*.json'))
    assert len(fs)==1,(tag,fs)
    return json.load(open(fs[0]))['results']['bindings']
def g(b,k): return b[k]['value'] if k in b else None
items={}
stmts={p:{} for p in PROPS}
for p in PROPS:
    for b in load(p+'_st'):
        sid=g(b,'st'); s=stmts[p].setdefault(sid,{'item':q(g(b,'item')),'val':g(b,'val'),'rank':q(g(b,'rank')),'end':set(),'start':set(),'reason':set()})
        for k in ('end','start','reason'):
            if g(b,k): s[k].add(q(g(b,k)) if k=='reason' else g(b,k))
    for b in load(p+'_meta'):
        it=q(g(b,'item')); m=items.setdefault(it,{'labels':set(),'aliases':set(),'types':set(),'countries':set(),'dissolved':set(),'sl':0,'en':None})
        if g(b,'label'): m['labels'].add(g(b,'label')); m['en']=m['en'] or g(b,'label')
        if g(b,'mul'): m['labels'].add(g(b,'mul')); m['en']=m['en'] or g(b,'mul')
        m['sl']=max(m['sl'],int(g(b,'sl') or 0))
        for k,f in (('types','types'),('countries','countries'),('dissolved','dissolved')):
            for v in (g(b,f) or '').split('|'):
                if v: m[k].add(q(v) if k!='dissolved' else v)
for fn in glob.glob(os.path.join(BASE,'cache','wbge_*.json')):
    for it,e in json.load(open(fn)).items():
        if it in items:
            if 'wbge_enmul' in fn: items[it]['labels'].update(e['labels'])
            items[it]['aliases'].update(e['aliases']+e['labels'])
p131=defaultdict(lambda: defaultdict(set))
for b in load('P300_P131'):
    p131[q(g(b,'item'))][q(g(b,'parent'))]
    if g(b,'pcode'): p131[q(g(b,'item'))][q(g(b,'parent'))].add(g(b,'pcode'))
ctry_a2=defaultdict(set)
for b in load('ctry_a2'): ctry_a2[q(g(b,'c'))].add(g(b,'a2'))
typelabel={}
for p in PROPS:
    for b in load(p+'_alltypes'): typelabel[q(g(b,'t'))]=g(b,'tl') or q(g(b,'t'))
langtypes={q(g(b,'t')) for b in load('P220_langtypes')}

# ---------------- helpers ----------------
GENERIC=set('language languages lang the of and de del la le les el region province state district county department municipality city prefecture governorate oblast republic autonomous parish island islands division municipio provincia estado departamento regiao region territory capital federal community kingdom dialect sign'.split())
def norm(s):
    s=unicodedata.normalize('NFKD',s); s=''.join(c for c in s if not unicodedata.combining(c)).lower()
    s=re.sub(r"[^a-z0-9 ]+",' ',s); return ' '.join(s.split())
def toks(s): return {t for t in norm(s).split() if t not in GENERIC and len(t)>1}
def sim(regnames, wdnames):
    best=0.0
    for a in regnames:
        na=norm(a); ta=toks(a)
        for b in wdnames:
            nb=norm(b); tb=toks(b)
            if not na or not nb: continue
            r=difflib.SequenceMatcher(None,na,nb).ratio()
            if ta and tb:
                j=len(ta&tb)/min(len(ta),len(tb)); r=max(r,j)
                # prefix matching on tokens (e.g. stems/translit)
                if any(x[:5]==y[:5] and len(x)>=5 for x in ta for y in tb): r=max(r,0.8)
            if na in nb or nb in na: r=max(r,0.9)
            best=max(best,r)
    return best
def active(s): return s['rank'] in ('NormalRank','PreferredRank') and not s['end']
def wditem(it):
    m=items.get(it,{})
    return {'qid':it,'label':m.get('en'),'types':sorted(typelabel.get(t,t) for t in m.get('types',())),'countries':sorted(m.get('countries',())),'dissolved':sorted(m.get('dissolved',())),'sitelinks':m.get('sl',0)}
ISLANG=lambda it: bool(items.get(it,{}).get('types',set()) & langtypes)

flags=[]
def flag(cls,p,s,**kw):
    d={'class':cls,'property':p,'value':s['val'],'rank':s['rank'],'end':sorted(s['end']),'reason_deprecated':sorted(s['reason'])}
    d.update(wditem(s['item'])); d.update(kw); flags.append(d)

# all values per prop (any rank), active holders
holders={p:defaultdict(list) for p in PROPS}
for p in PROPS:
    for sid,s in stmts[p].items(): holders[p][s['val']].append(s)

for p in PROPS:
    reg=cur[p]; W=wdn.get(p,{})
    for sid,s in stmts[p].items():
        v=s['val']; it=s['item']; m=items.get(it,{})
        names=m.get('labels',set())|m.get('aliases',set())
        if v not in reg:
            if v in W:
                info=W[v]
                if active(s):
                    living=not m.get('dissolved')
                    extra={}
                    if p=='P220':
                        r=info[0]; extra={'retirement':r}
                        other=[x['val'] for x in stmts[p].values() if x['item']==it and x['val']!=v and active(x)]
                        extra['other_active_P220_on_item']=other
                        extra['only_P220_value']=not other
                        succ_holders={sc:[x['item'] for x in holders[p].get(sc,[]) if active(x)] for sc in r['successors']}
                        extra['successor_holders']=succ_holders
                        extra['is_language_item']=ISLANG(it)
                    flag('withdrawn_code_active',p,s,registry=info,item_dissolved=not living,**extra)
                else:
                    flag('withdrawn_code_marked_ok',p,s,registry=info,severity='info')
            else:
                # typo candidates
                cand=[]
                vv=v.upper() if p!='P220' else v.lower()
                if vv in reg and vv!=v: cand.append(vv)
                for c in reg:
                    if len(c)==len(v) and sum(a!=b for a,b in zip(c,v))==1 and sim(reg[c],names)>=0.75: cand.append(c)
                flag('code_not_in_any_registry',p,s,typo_candidates=cand[:5],severity=('info' if not active(s) else 'error'))
        else:
            # wrong entity checks (only active statements)
            if not active(s): continue
            sc=sim(reg[v],names) if names else None
            extra={}
            if p=='P300':
                pref=v.split('-')[0]
                cc=set().union(*[ctry_a2.get(c,set()) for c in m.get('countries',())]) if m.get('countries') else set()
                if cc and pref not in cc:
                    flag('P300_prefix_vs_P17_mismatch',p,s,registry_name=reg[v][0],prefix=pref,item_country_codes=sorted(cc),name_similarity=round(sc or 0,2))
                rp=parent32.get(v)
                pc=p131.get(it,{})
                pcodes=set().union(*pc.values()) if pc else set()
                if rp and pcodes and rp not in pcodes:
                    flag('P300_parent_inconsistent',p,s,registry_name=reg[v][0],registry_parent=rp,wd_P131_parent_codes=sorted(pcodes),wd_P131=sorted(pc.keys()))
            if p=='P220' and m.get('types') and not ISLANG(it):
                flag('P220_on_non_language_item',p,s,registry_name=reg[v][0],name_similarity=round(sc or 0,2))
            if sc is not None and sc<0.5:
                flag('name_mismatch',p,s,registry_names=reg[v][:4],name_similarity=round(sc,2),wd_names_sample=sorted(names)[:8])
            elif sc is None:
                flag('name_unverifiable_no_label',p,s,registry_names=reg[v][:2],severity='info')
    # duplicates
    for v,ss in holders[p].items():
        act=[s for s in ss if active(s)]
        its=sorted({s['item'] for s in act})
        if len(its)<2: continue
        recs=[wditem(i) for i in its]
        dis=[r for r in recs if r['dissolved']]
        tsets=[frozenset(items[i]['types']) for i in its]
        if v not in cur[p]: why='withdrawn_or_unknown_code'
        elif dis: why='historical_entity_still_coded'
        elif p=='P220' and sum(ISLANG(i) for i in its)<len(its): why='language_and_non_language_item'
        elif len(set(tsets))>1: why='different_entity_types_(facet_items)'
        else: why='same_type_possible_duplicate_items'
        sims=[round(sim(cur[p].get(v,[v]) ,items[i]['labels']|items[i]['aliases']),2) for i in its]
        flags.append({'class':'duplicate_active_code','property':p,'value':v,'registry_names':cur[p].get(v,[])[:2],'duplicate_reason':why,'items':[dict(r,name_similarity=s_) for r,s_ in zip(recs,sims)]})
# coverage
coverage={}
for p in PROPS:
    allv=set(holders[p])
    miss=sorted(c for c in cur[p] if c not in allv)
    coverage[p]={'registry_size':len(cur[p]),'missing':len(miss),'missing_codes':[[c,cur[p][c][0]] for c in miss]}

# P220 successor proposals
props=[]
for f in flags:
    if f['class']=='withdrawn_code_active' and f['property']=='P220':
        r=f['retirement']; reason=r['reason']
        prop={'qid':f['qid'],'label':f['label'],'retired':f['value'],'reason':reason,'effective':r['withdrawn'],'successors':r['successors'],'remedy':r['remedy']}
        if reason in ('change','duplicate') and r['change_to']:
            sc=r['change_to']; h=f['successor_holders'].get(sc,[])
            if f['qid'] in h: prop['action']='successor_already_present__end-date/deprecate_retired'
            elif h: prop['action']=f'successor_held_by_{",".join(h)}__possible_duplicate_item_review'
            else: prop['action']='add_successor_and_deprecate_retired'
        elif reason=='merge':
            prop['action']='deprecate_retired__item_is_now_a_variety_of_'+(r['change_to'] or '?')
        elif reason=='split':
            prop['action']='deprecate_retired__split_into_'+','.join(r['successors'])
        else:
            prop['action']='deprecate_retired__non-existent'
        f['proposal']=prop; props.append(prop)


# ---------------- refinement: final classes ----------------
WP=json.load(open(os.path.join(REG,'wikipedia_iso3166_2_crosscheck.json')))
def wp_status(code):
    c=code.split('-')[0]
    if c not in WP: return 'no_page_checked'
    if code in WP[c]['current_codes']: return 'listed_current'
    if code in WP[c]['codes_in_changes_section']: return 'listed_in_changes_only'
    return 'absent'
i639_2={e.get('alpha_3') for e in json.load(open(os.path.join(REG,'iso_639-2.json')))['639-2']}|{e.get('bibliographic') for e in json.load(open(os.path.join(REG,'iso_639-2.json')))['639-2']}
i639_5={e['alpha_3'] for e in json.load(open(os.path.join(REG,'iso_639-5.json')))['639-5']}
RES3166_1={'AC','CP','CQ','DG','EA','EU','EZ','FX','IC','SU','TA','UK','UN','XK','XKX','XKS','ASC','CPT','CRQ','DGA','TAA','FXX','SUN','EUE','680'}
def historical(it):
    m=items.get(it,{})
    tl=[typelabel.get(t,t).lower() for t in m.get('types',())]
    return bool(m.get('dissolved')) or any(t.startswith(('former','historical','obsolete','defunct')) or 'abolished' in t for t in tl)
def has_current(p,it,exclude):
    return [x['val'] for x in stmts[p].values() if x['item']==it and x['val']!=exclude and active(x) and x['val'] in cur[p]]
ERR,CAND,INFO='error','candidate','info'
for f in flags:
    c=f['class']; p=f['property']; v=f.get('value'); it=f.get('qid')
    fc=c; lvl=INFO
    if c=='withdrawn_code_active':
        if p=='P220':
            fc='retired_639_3_code_active'; lvl=ERR
        else:
            if p=='P300': f['wikipedia_crosscheck']=wp_status(v)
            hc=has_current(p,it,v); f['current_codes_on_item']=hc
            if p=='P300' and f['wikipedia_crosscheck']=='listed_current': fc='registry_disagreement_iso-codes_vs_wikipedia'
            elif historical(it) or (p=='P498' and any('obsolete' in typelabel.get(t,'').lower() for t in items[it]['types'])):
                fc='withdrawn_code_on_historical_entity_no_end_date'
            elif hc: fc='superseded_code_alongside_current_code'; lvl=ERR
            elif p=='P498': fc='withdrawn_currency_code_item_not_marked_obsolete'
            else: fc='withdrawn_code_on_existing_entity'; lvl=ERR
    elif c=='code_not_in_any_registry':
        if f['rank']=='DeprecatedRank' or f['end']: fc='nonregistry_code_already_deprecated_or_ended'
        elif p=='P220':
            lvl=ERR
            if 'qaa'<=v<='qtz': fc='local_use_code_qaa-qtz_at_normal_rank'
            elif v in i639_2 or v in i639_5: fc='iso639-2_or_639-5_code_in_P220'
            else: fc='nonexistent_code'
        elif p=='P300':
            f['wikipedia_crosscheck']=wp_status(v)
            ws=f['wikipedia_crosscheck']
            if ws=='listed_current' and v.split('-')[0]=='SE' and re.match(r'SE-\d\d$',v): fc='non_ISO_alternative_code_(county_number)'; lvl=ERR
            elif ws=='listed_current': fc='registry_disagreement_iso-codes_vs_wikipedia'
            elif historical(it): fc='pre-2011_or_unlisted_code_on_historical_entity'
            else: fc='nonexistent_code'; lvl=ERR
        elif p in ('P297','P298','P299'):
            if v in RES3166_1: fc='iso3166-1_reserved_or_user-assigned_code'
            elif not re.fullmatch({'P297':r'[A-Z]{2}','P298':r'[A-Z]{3}','P299':r'\d{3}'}[p],v): fc='malformed_value'; lvl=ERR
            elif historical(it): fc='historic_code_not_in_iso-codes'
            else: fc='nonexistent_code'; lvl=ERR
        elif p=='P498':
            lvl=ERR
            fc='numeric_code_in_alphabetic_property' if v.isdigit() else ('nonexistent_code' if not historical(it) else 'historic_code_not_in_SIX_lists')
            if fc=='historic_code_not_in_SIX_lists': lvl=INFO
    elif c=='duplicate_active_code':
        r=f['duplicate_reason']
        if r in ('historical_entity_still_coded','withdrawn_or_unknown_code'): fc='duplicate_historical_and_successor_entity'
        elif p=='P220':
            dial=[i for i in f['items'] if i['name_similarity']<0.85]
            if dial: fc='language_code_on_lower-similarity_item_(dialect/group)'; lvl=CAND; f['suspect_items']=[i['qid'] for i in dial]
            elif r=='same_type_possible_duplicate_items': fc='possible_duplicate_items'; lvl=CAND
            else: fc='facet_items_(legit_or_modelling)'
        else: fc='facet_items_(legit_or_modelling)'
    elif c=='name_mismatch': lvl=CAND
    elif c=='P300_parent_inconsistent': lvl=CAND
    elif c=='P300_prefix_vs_P17_mismatch': fc='prefix_vs_P17_dependent_territory_dual_coding'
    elif c=='P220_on_non_language_item':
        fc='P220_special_or_spurious_language_item'
    f['final_class']=fc; f['level']=lvl
meta={'iso_codes_version':'4.20.1 (salsa main == tag v4.20.1, 2026-01-01)','iso639_3':'SIL code tables, download page lists iso-639-3_Code_Tables_20261015.zip; .tab files fetched 2026-12-07','iso4217_list_one_published':pub1,'iso4217_list_three_published':pub3}
counts=defaultdict(Counter)
for f in flags: counts[f['property']][f['level']+':'+f['final_class']]+=1
stats={p:{'statements':len(stmts[p]),'items':len({s['item'] for s in stmts[p].values()}),'distinct_values':len(holders[p]),'active_statements':sum(active(s) for s in stmts[p].values())} for p in PROPS}
for i,f in enumerate(flags): f['id']=f"F{i:05d}"
json.dump({'meta':meta,'wikidata_stats':stats,'flag_counts':{p:dict(c) for p,c in counts.items()},'flags':flags,'coverage':coverage,'p220_successor_proposals':props},open(os.path.join(BASE,'results.json'),'w'),ensure_ascii=False,indent=1,default=list)
print(json.dumps(stats,indent=0)); 
for p,c in counts.items(): print(p,dict(c))
for p in PROPS: print('coverage',p,coverage[p]['registry_size'],coverage[p]['missing'])
print(Counter(x['action'].split('__')[0] if '__' in x['action'] else x['action'] for x in props))
