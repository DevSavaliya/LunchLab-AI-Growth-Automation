import urllib.request as u,json,re,subprocess,threading,app
from PIL import Image
srv=app.ThreadingHTTPServer(('127.0.0.1',0),app.App);threading.Thread(target=srv.serve_forever,daemon=True).start()
url='http://127.0.0.1:'+str(srv.server_port)
for city in ['N%C3%BCrnberg','Hamburg']:
 r=json.load(u.urlopen(url+'/run?city='+city));print(len(r['rows']),len(r['drafts']))
o=False
for s in ['We already have a canteen','It is too expensive','Yes please']:
 k,msg,state=json.load(u.urlopen(url+'/turn',json.dumps(dict(s=s,offer=o)).encode()));o=k=='cost';print(k,state)
assert k=='book'
for p in ['index.html','inbound/LunchLab.html']:
 for js in re.findall('<script>(.*?)</script>',open(p,encoding='utf8').read(),re.S):subprocess.run(['node','--check'],input=js.encode(),check=True)
def baseline():
 return json.load(u.urlopen(url+'/run?city=N%C3%BCrnberg'))
a=baseline()
assert len(a['rows'])==96 and sum(x['stage']=='Shortlist' for x in a['rows'])==53 and len(a['drafts'])==60
name='Wiegel-Gruppe'
payload=dict(city='Nürnberg',name=name,p='Office',source='https://example.com/simulation',note='Simulation: Kantine')
b=json.load(u.urlopen(u.Request(url+'/evidence',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})))
def get(obj):return next(r for r in obj['rows'] if r['name']==name)
print(get(a)['score'],get(b)['score'],get(b)['stage'])
assert get(b)['stage']=='Review' and get(a)['score']-get(b)['score']==30
assert name not in {d['company'] for d in b['drafts']} and get(a)==get(baseline())
srv.shutdown()
