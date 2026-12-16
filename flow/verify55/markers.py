"""Check the pinned ICS55 default run and count hierarchical markers separately."""
from collections import Counter
from pathlib import Path
import re,json,sys,hashlib
import xml.etree.ElementTree as ET

EXPECTED=714
# Sorted, newline-separated category names from the pinned default deck on DFFQX1.
NAME_HASH='5f90964f846d79d3d0c4b0f69bb25359c61cddf46d5e8f19fc3e58ef120d1ad1'

def summarize(report,log,top):
    text=Path(log).read_text()
    run=re.findall(r'^SVRF: (\d+) rules executed, (\d+) failed$',text,re.M)
    if len(run)!=1:raise ValueError('missing or ambiguous DRC summary')
    executed,failed=map(int,run[0])
    count,mult=Counter(),Counter()
    tags=[]
    stack=[]
    for event,el in ET.iterparse(report,events=('start','end')):
        if event=='start':
            stack.append(el)
            continue
        if el.tag=='item':
            if len(stack)!=3 or stack[-2].tag!='items': raise ValueError('unexpected item location')
            category=el.findtext('category')
            if not category:raise ValueError('marker without category')
            m=int(el.findtext('multiplicity','1'))
            if m<1:raise ValueError('invalid multiplicity')
            count[category]+=1
            mult[category]+=m
            stack[-2].remove(el)
        if len(stack)==2:tags.append(el.tag)
        stack.pop()
    if el.tag!='report-database' or any(tags.count(t)!=1 for t in ('categories','top-cell','items')):
        raise ValueError('incomplete report database')
    if el.findtext('top-cell')!=top:raise ValueError('unexpected top cell')
    categories=len(el.findall('./categories/category'))
    names=sorted(c.text for c in el.findall('./categories/category/name'))
    digest=hashlib.sha256('\n'.join(names).encode()).hexdigest()
    complete=digest==NAME_HASH and set(count).issubset(names) and executed==EXPECTED and not failed and categories==EXPECTED
    return dict(top=top,rules_expected=EXPECTED,rules_executed=executed,
        execution_errors=failed,report_categories=categories,category_sha256=digest,coverage_complete=complete,
        markers=sum(count.values()),sum_multiplicity=sum(mult.values()),
        by_category=dict(count.most_common()),multiplicity_by_category=dict(mult.most_common()),
        clean_in_this_run=complete and not count)

if __name__=='__main__':
    summary=summarize(*sys.argv[1:])
    print(json.dumps(summary,indent=2))
    if not summary['coverage_complete']:sys.exit(2)
    if not summary['clean_in_this_run']:sys.exit(1)
