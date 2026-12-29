"""Public organisation discovery. No company website is contacted."""
import re,json,urllib.parse,urllib.request
SECTORS={
 'Pharma':r'pharma|biotech|arzneimittel',
 'MedTech':r'medizintechnik|medical device',
 'Finanzen':r'bank|versicher|finanz|insurance|financial|kreditinstitut',
 'Beratung':r'consulting|beratung|anwalt|wirtschaftsprüf|accounting|rechtsanwalts|steuerberat',
 'IT':r'\bit\b|informationstechn|software|comput|informatik|telekommunikation|internetdienst|digital solutions',
 'Medien':r'verlag|publishing|filmproduktion|medienunternehmen|werbeagentur|media company',
 'Industrie':r'hersteller|manufactur|industrie|maschinenbau|automobil|elektrotechnik|fertigung|fabrik|anlag(en)?bau|engineering'}
EXCLUDE=r'\b(datenbank|behörde|\w*gericht|\w*archiv|\w*bibliothek|\w*schule|\w*museum|\w*theater|hotel\w*|schul[ei]\w*|school|archiv\w*|bibliothek\w*|library|museum\w*|hochschule|universität|university|theater|theatre|kirche|verein|partei|stiftung|gymnasium|restaurant|klinikum|krankenhaus|rundfunksender|hörfunksender|radiosender|stadion|radio station|mdr jump|archive|sports club|football club)\b'
def industry(text):
 if re.search('Musikindustrie|Plattenlabel',text,re.I):return 'Medien'
 if re.search('Immobilienindustrie|Datenbank',text,re.I):return 'Check'
 return next((k for k,p in SECTORS.items() if re.search(p,text,re.I)),'Check')
def query(city,rich):
 if not re.fullmatch(r"[a-zA-ZäöüÄÖÜß .-]{2,45}",city):raise ValueError("Enter a German city name.")
 fields='?kindLabel ?sectorLabel ?staff' if rich else ''
 extra='OPTIONAL {?org wdt:P31 ?kind} OPTIONAL {?org wdt:P452 ?sector} OPTIONAL {?org wdt:P1128 ?staff}' if rich else ''
 q=('SELECT DISTINCT ?org ?orgLabel ?site ?bossLabel ?street '+fields+' WHERE { { SELECT DISTINCT ?org ?site WHERE { ?city rdfs:label "'+city+'"@de; wdt:P17 wd:Q183 . ?org wdt:P159 ?city; wdt:P856 ?site. FILTER NOT EXISTS {?org wdt:P576 ?end} } ORDER BY ?org LIMIT 180 } OPTIONAL {?org wdt:P169 ?boss} OPTIONAL {?org wdt:P6375 ?street} '+extra+' SERVICE wikibase:label {bd:serviceParam wikibase:language "de,en".} } LIMIT 1200')
 req=urllib.request.Request('https://query.wikidata.org/sparql?'+urllib.parse.urlencode(dict(query=q,format='json')),headers={'User-Agent':'LunchLabCandidate/2.0 (interactive research only)'})
 with urllib.request.urlopen(req,timeout=18) as f:return json.load(f)['results']['bindings']
def parse(city,bindings):
 groups={}
 for b in bindings:
  v=lambda k:b.get(k,{}).get('value','').strip()
  site=v('site');item=v('org')
  if not site.startswith(('https://','http://')) or not item:continue
  g=groups.setdefault(item,{})
  for k in ['orgLabel','site','bossLabel','street','kindLabel','sectorLabel','staff']:
   if v(k) and not re.fullmatch('Q[0-9]+',v(k)):g.setdefault(k,set()).add(v(k))
 rows=[]
 for item,g in groups.items():
  def val(k):return ' / '.join(sorted(g.get(k,[])))
  name=val('orgLabel')
  if not name:continue
  kind=val('kindLabel');sector=val('sectorLabel');site=sorted(g['site'],key=lambda x:(not x.startswith('https:'),len(x),x))[0]
  person=val('bossLabel')
  rows.append(dict(name=name,city=city,market=city,website=site,address=val('street'),person=person,role='CEO candidate • verify' if person else '',industry=industry(' '.join([sector,kind,name])),size='',source=item,basis='Unknown',location_source=item,person_source=item if person else '',evidence=[],entity_type=kind,sector_detail=sector,org_staff=val('staff'),origin='Wikidata'))
 return rows
def discover(city):
 try:b=query(city,True)
 except (TimeoutError,urllib.error.URLError) as ex:
  if getattr(ex,'code',None) in (403,429):raise
  b=query(city,False)
 return parse(city,b)
def screen(r,local,flags):
 if re.search(EXCLUDE,' '.join([r['name'],r['entity_type'],r['sector_detail']]),re.I):return 'Outside scope','Non-target organisation type'
 if local and int(r['size'])<50:return 'Outside scope','Fewer than 50 staff at site'
 if 'Food service' in flags:return 'Review','Check whether current food service leaves a gap'
 if r['industry'] not in SECTORS:return 'Review','Confirm target industry'
 if not r['person'] or ' / ' in r['person']:return 'Review','Confirm a named decision-maker'
 if not r['address']:return 'Review','Find the local street address'
 if r['origin']=='Wikidata':return 'Review','Check the live match and its buyer against a primary source'
 return 'Shortlist','Verify site attendance, buyer authority and lunch need before qualification'
