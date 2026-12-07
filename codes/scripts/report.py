import sys, os, json, re
from collections import Counter, defaultdict
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
R=json.load(open(os.path.join(BASE,'results.json')))
S=json.load(open(os.path.join(BASE,'cache','sample_live.json')))
V=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'verdicts.json')))
WP=json.load(open(os.path.join(BASE,'registry','wikipedia_iso3166_2_crosscheck.json')))
F=R['flags']; byid={f['id']:f for f in F}
for f in F:
    if f['final_class']=='non_ISO_alternative_code_(county_number)': f['level']='candidate'  # hand verification: uncertain (possibly from the 1998 printed standard)
fc=defaultdict(Counter)
for f in F: fc[f['property']][f['level']+':'+f['final_class']]+=1
R['flag_counts']={p:dict(c) for p,c in fc.items()}
TODAY='+2026-12-07T00:00:00Z/11'
# ---- sample verification ----
prec=defaultdict(lambda:[0,0,0])
lines=['# Hand verification of 40 flagged cases','',
'The sample was drawn at random (seed 20261207) and stratified over the error and candidate classes; info-level classes were left out. Each case was checked against the registry text (iso-codes 4.20.1 and its release history, the Wikipedia ISO 3166-2 change logs, the SIL retirement table and the SIX lists) and against the live item JSON from Special:EntityData, fetched 2026-12-07.','',
'A case counts as a **true error** when the flagged statement is wrong as it stands: the code is not a current ISO code, or it sits on the wrong entity, and nothing on the statement (deprecated rank or an end time P582) says so.','',
'| # | flag | class | item | value | verdict | note |','|---|---|---|---|---|---|---|']
for i,s in enumerate(S):
    f=s['flag']; v,note=V[f['id']]
    byid[f['id']]['hand_verification']={'verdict':v,'note':note}
    p=prec[f['final_class']]; p[{'true':0,'false':1,'uncertain':2}[v]]+=1
    q=f.get('qid') or ','.join(x['qid'] for x in f.get('items',[]))
    lab=f.get('label') or ''
    lines.append(f"| {i+1} | {f['id']} | {f['final_class']} | [{q}](https://www.wikidata.org/wiki/{q.split(',')[0]}) {lab} | {f['property']}=`{f['value']}` | **{v}** | {note} |")
lines+=['','## Precision per class','','| class | true | false | uncertain | precision (true / decided) |','|---|---|---|---|---|']
tt=[0,0,0]
for c,(t,fa,u) in prec.items():
    tt=[tt[0]+t,tt[1]+fa,tt[2]+u]
    lines.append(f"| {c} | {t} | {fa} | {u} | {t}/{t+fa} = {t/(t+fa):.0%} |" if t+fa else f"| {c} | {t} | {fa} | {u} | n/a |")
lines.append(f"| **all** | {tt[0]} | {tt[1]} | {tt[2]} | {tt[0]}/{tt[0]+tt[1]} = {tt[0]/(tt[0]+tt[1]):.0%} (strict, counting uncertain as false: {tt[0]}/40 = {tt[0]/40:.0%}) |")
open(os.path.join(BASE,'sample_verification.md'),'w').write('\n'.join(lines)+'\n')
R['hand_verification_precision']={c:{'true':t,'false':fa,'uncertain':u} for c,(t,fa,u) in prec.items()}
# ---- WP change dates for P300 ----
def change_date(code):
    c=code.split('-')[0]; t=WP.get(c,{}).get('changes_text','')
    last=None
    for row in t.split('|-'):
        if re.search(r'(?<![A-Z0-9-])'+re.escape(code)+r'(?![A-Za-z0-9])',row):
            ds=re.findall(r'\b(\d{4}-\d{2}-\d{2})\b',row)
            if ds and re.search(r'(?i)delet|change of subdivision code|code change|'+re.escape(code)+r'\W{0,12}(→|to [A-Z]{2}-)',row):
                last=max(last or '',ds[0])
    return last
# ---- QuickStatements ----
qs=['/* QuickStatements commands from the search-parity Wikidata audit (codes vs official registries), generated 2026-12-07 */',
'/* SUGGESTIONS FOR HUMAN REVIEW ONLY. Nothing here has been applied to Wikidata. Check each line before running it. */',
'/* Syntax: QuickStatements V1 (tab-separated). Commands add a P582 (end time) qualifier and a reference to an EXISTING statement with the same item, property and value. */',
'/* That end-time convention is what Wikidata already uses for 309 retired ISO 639-3 values and 378 withdrawn ISO 3166-2 values (normal rank + P582). */',
'/* Classes included, hand-verified precision 100%: retired_639_3_code_active (8/8), superseded_code_alongside_current_code (4/4), withdrawn_code_on_existing_entity (6/6). */',
'/* Sources: SIL iso-639-3_Retirements.tab (Effective column = P582); for ISO 3166-2, the ISO OBP change date as given in the Wikipedia ISO 3166-2 change logs, with deletion confirmed by iso-codes release history. */',
'/* Lines with no reliable change date are left out and listed in results.json. No successor P220 codes are added: every change/duplicate successor already sits on another item (possible duplicate items), and adding merge/split successors would create duplicates. */','']
skipped=[]
qs.append('/* ---- ISO 639-3 (P220): retired codes still at normal rank without an end time ---- */')
for f in F:
    if f.get('final_class')=='retired_639_3_code_active':
        r=f['retirement']; d=r['withdrawn']
        suc=('; successor(s) per SIL: '+','.join(r['successors'])) if r['successors'] else ''
        qs.append(f"{f['qid']}\tP220\t\"{f['value']}\"\tP582\t+{d}T00:00:00Z/11\tS854\t\"https://iso639-3.sil.org/code/{f['value']}\"\tS813\t{TODAY}\t/* {f['label']}: {f['value']} retired {d} ({r['reason']}{suc}) */")
qs.append(''); qs.append('/* ---- ISO 3166-2 (P300): codes deleted or changed by ISO, still at normal/preferred rank without an end time ---- */')
for f in F:
    if f.get('final_class') in ('superseded_code_alongside_current_code','withdrawn_code_on_existing_entity') and f['property']=='P300':
        d=None if f['value'] in ('FR-RE',) else change_date(f['value'])  # FR-RE: change-log row found is a category change, not the FR-RE->FR-974 code change
        if not d: skipped.append(f['id']); f['qs_skipped']='no change date found'; continue
        f['iso_change_date_from_wikipedia']=d
        extra=f" (current: {','.join(f['current_codes_on_item'])})" if f.get('current_codes_on_item') else ''
        warn=' NOTE: statement is PREFERRED rank, so review its rank too' if f['rank']=='PreferredRank' else ''
        cc=f['value'].split('-')[0]
        qs.append(f"{f['qid']}\tP300\t\"{f['value']}\"\tP582\t+{d}T00:00:00Z/11\tS854\t\"https://www.iso.org/obp/ui/#iso:code:3166:{cc}\"\tS813\t{TODAY}\t/* {f['label']}: {f['value']} deleted/changed by ISO {d}{extra}{warn} */")
open(os.path.join(BASE,'quickstatements_codes.txt'),'w').write('\n'.join(qs)+'\n')
R['quickstatements_skipped_flag_ids']=skipped
json.dump(R,open(os.path.join(BASE,'results.json'),'w'),ensure_ascii=False,indent=1)
print('qs lines',sum(1 for l in qs if l.startswith('Q')),'skipped',len(skipped))
print('\n'.join(lines[-14:]))
