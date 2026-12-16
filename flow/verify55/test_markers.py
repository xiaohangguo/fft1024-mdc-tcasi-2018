"""Exercise the parser on the real single-cell run and mutated copies in a tempdir."""
import tempfile,xml.etree.ElementTree as ET
from pathlib import Path
from markers import summarize
top='DFFQX1_9TSVT'
report=ET.parse('test.lyrdb')
log=Path('test.drc.log').read_text()
with tempfile.TemporaryDirectory() as d:
    xml,txt=Path(d)/'copy.lyrdb',Path(d)/'copy.log'
    def check(content=log):
        report.write(xml)
        txt.write_text(content)
        return summarize(xml,txt,top)
    actual=check()
    assert actual['coverage_complete'] and actual['markers']==63 and not actual['clean_in_this_run']
    report.find('items').clear()
    assert check()['clean_in_this_run']
    assert not check(log.replace('714 rules','713 rules'))['clean_in_this_run']
    assert not check(log.replace('0 failed','1 failed'))['clean_in_this_run']
    report.find('./categories/category/name').text='wrong_rule'
    assert not check()['clean_in_this_run']
    report.find('top-cell').text='unrelated'
    try:check()
    except ValueError:pass
    else:raise AssertionError('wrong top accepted')
    print('PASS: real marker count, synthetic clean control, missing rule, runtime error, wrong rule, wrong top')
