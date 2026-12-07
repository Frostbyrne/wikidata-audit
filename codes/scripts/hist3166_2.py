import json, re, time, urllib.request, sys
UA='search-parity-wd-audit/1.0 (https://github.com/Frostbyrne/wikidata-audit)'
tags=[("v4.20.1","2026-01-01"),("v4.19.0","2025-11-09"),("v4.18.0","2025-04-11"),("v4.17.0","2024-09-13"),("v4.16.0","2024-01-14"),("v4.15.0","2023-04-27"),("v4.13.0","2023-02-28"),("v4.12.0","2022-11-06"),("v4.11.0","2022-07-25"),("v4.10.0","2022-06-01"),("v4.9.0","2022-01-03"),("v4.8.0","2021-11-03"),("iso-codes-4.7.0","2021-08-25"),("iso-codes-4.6.0","2021-03-08"),("iso-codes-4.5.0","2020-05-19"),("iso-codes-4.4","2019-10-03"),("iso-codes-4.3","2019-07-11"),("iso-codes-4.2","2019-01-25"),("iso-codes-4.1","2018-09-04"),("iso-codes-3.79","2018-02-27"),("iso-codes-3.75","2017-04-25"),("iso-codes-3.70","2016-08-29"),("iso-codes-3.65","2016-02-02"),("iso-codes-3.60","2015-08-02"),("iso-codes-3.55","2014-07-02"),("iso-codes-3.50","2014-01-01"),("iso-codes-3.45","2013-08-01"),("iso-codes-3.40","2012-11-01"),("iso-codes-3.35","2012-05-01"),("iso-codes-3.30","2011-11-03")]
hist={}
for tag,date in tags:
    codes=None
    for path,kind in [("data/iso_3166-2.json","json"),("iso_3166_2/iso_3166_2.xml","xml"),("iso_3166_2.xml","xml")]:
        url=f"https://salsa.debian.org/iso-codes-team/iso-codes/-/raw/{tag}/{path}"
        try:
            data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=60).read().decode('utf-8')
        except Exception as e:
            continue
        if kind=="json":
            codes={x['code']:x['name'] for x in json.loads(data)['3166-2']}
        else:
            codes={m.group(1):m.group(2) for m in re.finditer(r'<iso_3166_2_entry\s+code="([^"]+)"\s+name="([^"]*)"',data)}
            if not codes: codes=None; continue
        break
    print(tag, path if codes else 'FAIL', len(codes or {}), file=sys.stderr)
    if codes:
        for c,n in codes.items():
            h=hist.setdefault(c,{'name':n,'last_seen':(tag,date),'first_seen':(tag,date)})
            h['first_seen']=(tag,date)
    time.sleep(1)
json.dump({'tags':tags,'codes':hist},open(sys.argv[1],'w'),ensure_ascii=False)
