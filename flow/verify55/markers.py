"""Count report markers separately from rule runtime exceptions."""
from collections import Counter
from pathlib import Path
import re,json,sys
import xml.etree.ElementTree as ET

def summarize(report,log,top):
    text=Path(log).read_text()
    run=re.findall(r'SVRF: (\d+) rules executed, (\d+) failed',text)
    if len(run)!=1 or not int(run[0][0]):raise ValueError('missing or ambiguous DRC execution summary')
    executed,failed=map(int,run[0])
    count=Counter()
    mult=Counter()
    observed=None
    for _,el in ET.iterparse(report,events=('end',)):
        if el.tag=='top-cell':observed=el.text
        if el.tag=='item':
            category=el.findtext('category')
            if not category:raise ValueError('marker without category')
            count[category]+=1
            mult[category]+=int(el.findtext('multiplicity') or 1)
            el.clear()
    if observed!=top:raise ValueError(('unexpected top',observed,top))
    return dict(top=top,rules_executed=executed,execution_errors=failed,markers=sum(count.values()),sum_multiplicity=sum(mult.values()),by_category=dict(count.most_common()),clean_in_this_run=not failed and not count)

if __name__=='__main__':
    summary=summarize(*sys.argv[1:])
    print(json.dumps(summary,indent=2))
    if not summary['clean_in_this_run']:sys.exit(1)
