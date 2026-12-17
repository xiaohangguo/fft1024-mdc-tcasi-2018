"""Audit the 11 + 1 enclosure runs. These cannot certify the full 714-rule deck."""
import hashlib,json,re
from pathlib import Path
import xml.etree.ElementTree as ET
from markers import summarize,NAME_HASH
def require(value,msg):
    if not value:raise ValueError(msg)
def digest(file):
    h=hashlib.sha256()
    with open(file,'rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
catalog=sorted(e.text for e in ET.parse('test.lyrdb').findall('./categories/category/name'))
require(hashlib.sha256('\n'.join(catalog).encode()).hexdigest()==NAME_HASH,'unexpected rule catalog')
expected={s for s in catalog if re.match('^(CT|V4|T4V2|RV)_EN_',s)}
require(len(expected)==12,'selection')
seen=set()
rows=[]
for group,n in [('ordinary',11),('heavy',1)]:
    base='enc_'+group
    report=base+'.lyrdb'
    log=base+'.progress'
    stats=summarize(report,log,'fft')
    categories=sorted(e.text for e in ET.parse(report).findall('./categories/category/name'))
    rules=re.findall(r'^SVRF rule (\w+): [0-9.]+s$',Path(log).read_text(),re.M)
    require(sorted(rules)==categories and n==len(categories)==len(set(categories)),base)
    require(not seen.intersection(categories) and stats['rules_executed']==n and not stats['execution_errors'],base)
    seen.update(categories)
    rows.append(dict(group=group,rules=categories,markers=stats['markers'],
        execution_errors=stats['execution_errors'],by_category=stats['by_category'],
        report_sha256=digest(report),log_sha256=digest(log)))
require(seen==expected,'incomplete enclosure run')
result=dict(top='fft',scope='selected enclosure checks only',gds_sha256=digest('fft.gds'),
            deck_sha256=digest('ics55.drc'),groups=rows,selected_rules=len(seen),
            markers=sum(r['markers'] for r in rows))
print(json.dumps(result,indent=2))
if result['markers']:raise SystemExit(1)
