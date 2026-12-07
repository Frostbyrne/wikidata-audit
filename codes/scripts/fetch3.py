import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wdq import labels_aliases
BASE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def ids(p):
    f=glob.glob(os.path.join(BASE,'cache',f'sparql_{p}_st_*.json'))[0]
    return {b['item']['value'].rsplit('/',1)[1] for b in json.load(open(f))['results']['bindings']}
en=set()
for p in ['P297','P298','P299','P220','P498']: en|=ids(p)
r=labels_aliases(en,['en','mul'],'enmul'); print('enmul',len(r))
r=labels_aliases(ids('P300'),None,'all'); print('all',len(r))
