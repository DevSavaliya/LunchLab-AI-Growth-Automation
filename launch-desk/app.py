from pipeline import *
from agent import intro,respond
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
os.chdir(base)
class App(SimpleHTTPRequestHandler):
 def do_GET(self):
  u=urllib.parse.urlsplit(self.path)
  if u.path!='/run':return super().do_GET()
  q=dict(urllib.parse.parse_qsl(u.query));p=q.get('p','Office');city=q.get('city','Nürnberg')
  try:
   rows,note=market(city,p,q.get("live")=="1")
   result=dict(rows=rows,note=note,drafts=list(drafts(rows,p)),intro=intro)
  except Exception as e:result=dict(error=str(e))
  self.answer(result)
 def answer(self,obj):
  self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(json.dumps(obj).encode())
 def do_POST(self):
  if self.path=='/evidence':
   try:
    length=int(self.headers.get('Content-Length','0'))
    if not 0<length<5000 or self.headers.get_content_type()!='application/json':raise ValueError()
    v=json.loads(self.rfile.read(length))
    if not all(isinstance(v.get(k),str) and v[k].strip() for k in ('city','name','p','note','source')):raise ValueError()
    if not any(r['market']==v['city'] and r['name']==v['name'] for r in db) or v['p'] not in actions:raise ValueError()
    if not v['source'].startswith('https://') or not urllib.parse.urlsplit(v['source']).hostname or len(v['note'])>380:raise ValueError()
    rows,note=market(v['city'],v['p'],patch=v)
    return self.answer(dict(rows=rows,note=note,drafts=list(drafts(rows,v['p'])),intro=intro))
   except Exception:return self.answer({'error':'Check the source URL and profile, then click Run market.'})
  if self.path!='/turn' or int(self.headers['Content-Length'])>3000:return self.send_error(400)
  d=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  self.answer(respond(d['s'],d['offer']))
if __name__=='__main__':
 print('Open http://127.0.0.1:8765')
 ThreadingHTTPServer(('127.0.0.1',8765),App).serve_forever()
