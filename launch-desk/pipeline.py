import json,csv,re,io,urllib.parse,urllib.request,html,os,math
from pathlib import Path
base=Path(__file__).parent
db=json.loads((base/'companies.json').read_text(encoding='utf-8'))
actions={'Finance':'planbare Zuschüsse','HR':'flexible Benefits','Office':'weniger Abstimmung','Procurement':'transparente Menüpreise','CEO':'gemeinsame Teamtage','Facility':'verlässliche Übergaben'}
signals={'Food service':r'kantine|betriebsrestaurant|mitarbeiterrestaurant|personalrestaurant|cafeteria','Benefit':r'jobrad|jobticket|deutschlandticket|firmenfitness|egym|wellpass|essenszuschuss|hansefit|firmenrad','Office hiring':r'(teamassistenz|personalreferent|office manager|hr business partner|hr manager).{0,14}\([mwd]','Office move':r'(neue büros bezogen|neue zentrale eröffnet|umzug in die neue|neuen hauptsitz bezogen)'}
from search import discover,screen
signals.update({'Meal subsidy':r'restaurant-schecks|essenszuschuss|bezuschusstes Mittagessen|Essensgutscheine','Move planned':r'umzug geplant'})
def market(city='Nürnberg',persona='Office',live=False,patch=None):
 city=city.strip()
 city={'nuernberg':'Nürnberg','nuremberg':'Nürnberg','munich':'München','cologne':'Köln'}.get(city.lower(),city[:1].upper()+city[1:])
 city=next((r['market'] for r in db if r['market'].casefold()==city.casefold()),city)
 rows=[dict(r) for r in db if r['market']==city];seen=set();out=[]
 note='Saved research'
 if live or not rows:
  try:
   added=discover(city)
   note=('Saved research + ' if rows else '')+'Wikidata • '+str(len(added))+' live records before deduplication'
   rows+=added
  except Exception as e:
   if city=='Leipzig' and not rows and (base/'Leipzig-backup.json').exists():
    rows=json.loads((base/'Leipzig-backup.json').read_text(encoding='utf-8'))
    for t in rows:t['origin']='Wikidata'
   if not rows:raise ValueError('Live search unavailable. Check your connection or city name. '+str(e))
   note='Live search unavailable. Showing saved research only.'
 for r in rows:
  domain=(urllib.parse.urlsplit(r['website']).hostname or '').lower().removeprefix('www.')
  key=re.sub(r'[^a-z0-9äöüß]','',r['name'].lower())
  if not domain or domain in seen or key in seen:continue
  if r.get('former_name'):seen.add(re.sub(r'[^a-z0-9äöüß]','',r['former_name'].lower()))
  seen.update([domain,key]);ev=r.pop('evidence')
  if patch and patch['name']==r['name']:
   ev=ev+[(patch['note'],patch['source'])]
   note='Temporary evidence test • resets on Run market'
  for field in ('entity_type','sector_detail','org_staff','origin'):r.setdefault(field,'Saved' if field=='origin' else '')
  for k in ('former_name','manual_hold','question'):r.setdefault(k,'')
  words=' '.join(s for s,url in ev)
  flags=[k for k,pat in signals.items() if re.search(pat,words,re.I)]
  local=r['basis'].startswith(('Historical','Location')) and str(r['size']).isdigit()
  points={'Named executive':10 if r['person'] else 0,'Address':10 if r['address'] else 0,'Target sector':10 if r['industry'] in ['IT','Beratung','Industrie','Finanzen','Medien','Pharma','MedTech'] else 0,'Site size reference':20 if local and int(r['size'])>=50 else 0,'Benefit':15 if 'Benefit' in flags else 0,'Office hiring':20 if 'Office hiring' in flags else 0,'Office move':20 if 'Office move' in flags else 0,'Canteen risk':-30 if 'Food service' in flags else 0}
  if r['basis'].startswith('Historical') and points['Site size reference']:points['Site size reference']=10
  points['Meal subsidy']=10 if 'Meal subsidy' in flags else 0
  points['Move planned']=5 if 'Move planned' in flags and 'Office move' not in flags else 0
  if r['size']=='1000+':points['Municipal workforce (multi-site possible)']=8
  if 'Office hiring' in flags:points['Office hiring']=10
  stage,reason=screen(r,local,flags)
  if r['origin']=='Wikidata' and points['Target sector']:
   points['Inferred sector']=5
   points['Target sector']=0
  if r['manual_hold']:stage,reason='Review',r['manual_hold']
  if stage=='Shortlist':
   reason=('Recheck historical workforce' if r['basis'].startswith('Historical') else 'Verify building-level headcount' if r['size']=='1000+' else 'Verify local workforce ≥50' if not local else 'Check on-site attendance')+' • confirm lunch gap and responsible buyer'
  r.update(size_evidence=('City-wide' if r['size']=='1000+' else 'Historical' if r['basis'].startswith('Historical') else 'Local reference' if local else 'Unknown'),buyer='Executive candidate only' if r['person'] else 'Unknown',need='Unconfirmed',stage=stage,check=reason,canteen='Food service mentioned, check location' if 'Food service' in flags else 'Unknown',signals=', '.join(flags) or 'No verified signal',evidence=' | '.join(k+' → '+v for k,v in ev),score=sum(points.values()),why=', '.join(f'{k} {v:+}' for k,v in points.items() if v),status='Research only • verify site, buyer, presence and lunch gap',persona=persona)
  out.append(r)
 return sorted(out,key=lambda r:(['Shortlist','Review','Outside scope'].index(r['stage']),-r['score'],r['name'])),note
def rank(city='Nürnberg',persona='Office',live=False):
 return market(city,persona,live)[0]
def shortlist(rows):
 return [r for r in rows if r['stage']=='Shortlist'][:10]
def drafts(rows,persona):
 offer=actions[persona]
 use={'IT':'wenn ein Projektteam gemeinsam ins Büro kommt','Industrie':'wenn Teams zu unterschiedlichen Zeiten Pause machen','Beratung':'wenn sich die Präsenz je nach Projekt ändert','Finanzen':'wenn Teams feste Präsenztage vereinbaren','Medien':'wenn ein Abgabetermin wenig Zeit für die Pause lässt','Pharma':'wenn Teams kurze Pausenfenster haben','MedTech':'wenn Service und Entwicklung unterschiedliche Pausenzeiten haben'}
 for r in shortlist(rows):
  n,c=r['name'],r['city'];sal='Guten Tag '+r['person']+',' if r['person'] else 'Guten Tag,'
  context=use.get(r['industry'],'wenn sich die Teamgröße täglich ändert')
  hint='Wäre ein Zusatzangebot an Tagen mit eingeschränkter Kantinenauswahl interessant?' if 'Food service' in r['signals'] else 'Wie lösen Sie das Mittagessen heute?'
  if 'Office hiring' in r['signals']:hint='Bei der Einarbeitung neuer Kolleginnen und Kollegen kann die Mittagspause eine Rolle spielen. Ist das für Sie relevant?'
  elif 'Benefit' in r['signals'] and 'Food service' not in r['signals']:hint='Würde ein optionaler Essenszuschuss zu Ihren bestehenden Zusatzleistungen passen?'
  if 'Meal subsidy' in r['signals']:hint='Wie gut lässt sich Ihr bestehender Essenszuschuss an gemeinsamen Bürotagen nutzen?'
  if 'Meal subsidy' in r['signals']:hint='Wie wird Ihr Mittagessenszuschuss an Tagen mit hoher Büropräsenz genutzt?'
  opener=f'wie organisieren Sie die Mittagspause, {context}?'
  if n=='UmweltBank':opener='Sie unterstützen das Mittagessen mit Restaurant-Schecks. Welche Möglichkeiten wünschen sich Ihre Teams für gemeinsame Bürotage am Nordwestring?'
  if r['question']:opener=r['question']
  elif n!='UmweltBank' and r['address']:opener=f"wie organisieren Sie am Standort {r['address']} die Mittagspause, {context}?"
  messages=[
  ('Email',1,f'Mittagspause bei {n} in {c}',f'{sal} {opener} Bei Bella&Bona prüfen wir für {c} ein Angebot mit individueller Bestellung und gemeinsamer Lieferung ins Büro. Wer wäre bei Ihnen für das Thema zuständig?'),
  ('LinkedIn',2,'Kontakt',f'{sal} ich beschäftige mich mit dem Thema {offer} beim Bürolunch in {c}. Darf ich mich dazu mit Ihnen vernetzen?'),
  ('Email',4,f'{n} | Beispiel für einen Teamtag',f'{sal} bei 30 Essen mit je 3 € Zuschuss wären das 90 € Arbeitgeberanteil für einen Tag. Die Mitarbeitenden wählen selbst aus rund 25 wechselnden Gerichten. Wäre eine Rechnung für Ihren Standort in {c} hilfreich?'),
  ('LinkedIn',6,'Rückfrage',f'Danke für die Vernetzung. Für {n} in {c} denke ich besonders an {offer}. {hint}'),
  ('Email',9,f'Kurze Rückfrage zu {c}',f'{sal} wäre ein unverbindliches Gespräch über einen Probiertermin für {n} sinnvoll? Wenn das Thema für Sie nicht passt, belasse ich es dabei.'),
  ('LinkedIn',12,'Abschluss',f'Ich schließe meine Anfrage zu {n} hier ab. Falls ein Vergleich für {c} später interessant wird, stelle ich Ihnen gerne den Budgetrechner vor.')]
  for ch,day,title,msg in messages:yield dict(company=n,evidence=r["evidence"],review=r["check"],channel=ch,day=day,subject=title,draft=msg,persona=persona,status='DRAFT ONLY • blocked',condition='Alternative tracks. Only after channel opt-in. Stop on reply, objection or opt-out. LinkedIn follow-ups require acceptance.')
def export(path,rows):
 if not rows:return
 with open(path,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)));w.writeheader()
  for r in rows:w.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','-','+','@')) else v) for k,v in r.items()})
if __name__=='__main__':
 rows=rank();export('prospects.csv',rows);export('Research-shortlist.csv',[r for r in rows if r['stage']=='Shortlist']);export('top10.csv',shortlist(rows));export('sequences.csv',list(drafts(rows,'Office')))
 for r in shortlist(rows):print(r['name'],r['score'],r['signals'])
