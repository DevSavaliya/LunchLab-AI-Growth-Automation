import pipeline,search,json
from collections import Counter
import copy
from pathlib import Path
assert len(pipeline.rank())==96
assert len(list(pipeline.drafts(pipeline.rank(),'Office')))==60
assert len(pipeline.rank('Hamburg'))==5
assert len(list(pipeline.drafts(pipeline.rank('Hamburg'),'Office')))==24
for name in ['Hotel Fürstenhof','Leipzig International School','MDR Jump','MONAliesA – Feministische Bibliothek und Archiv']:
 assert search.screen(dict(name=name,entity_type='',sector_detail=''),False,[])[0]=='Outside scope'
def offline(city):raise TimeoutError()
pipeline.discover=offline
rows,note=pipeline.market('Leipzig')
assert 'unavailable' in note and not list(pipeline.drafts(rows,'Office'))
assert not any(x['stage']=='Shortlist' for x in rows)
print('Leipzig backup',len(rows),Counter(r['stage'] for r in rows),sum(t['industry']!='Check' and t['stage']!='Outside scope' for t in rows),'sector matches')
print('OK')
