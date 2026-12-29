import re,math,collections
examples={'canteen':'canteen cafeteria meals provider existing restaurant caterer already lunch kitchen','cost':'expensive pricey budget cost costs price afford costly euros pricing high money','stop':'stop unsubscribe remove goodbye decline disinterested','yes':'yes sure okay book tasting demo agreed works please','no':'no thanks later maybe unsure busy'}
counts={k:collections.Counter(v.split()) for k,v in examples.items()}
vocab=set().union(*(set(c) for c in counts.values()))
def classify(s):
 s=s.lower()
 if re.search(r'not interested|do not call|don.t call|no thanks|never call|\bstop\b|unsubscribe|remove me',s):return 'stop'
 if re.search(r"don.t book|do not book|not now|\bno\b|not sure|maybe|cannot|can.t|not ready",s):return 'no'
 words=re.findall('[a-z]+',s)
 tokens=[w for w in words if w in vocab]
 if not tokens:return 'other'
 return max(counts,key=lambda k:sum(math.log((counts[k][w]+1)/(len(vocab)+sum(counts[k].values()))) for w in tokens))
intro="Hi, I'm Bella and Bona's AI assistant in a simulated call. We deliver individually ordered lunches to offices in reusable packaging. How do you handle lunch today?"
def respond(s,offered):
 k=classify(s)
 if k=='stop':return k,'Thanks for telling me. I will close this enquiry and stop here.','Suppressed'
 if k=='no':return k,'Of course. I will leave it there. Thanks for your time.','Closed'
 if k=='canteen':return k,'That makes sense. We could complement your canteen on busy days. Is there a gap in the current lunch service, or another concern?',None
 if k=='cost':return k,'Meals range from seven euros ninety to ten euros forty. A subsidy is optional. Three euros per meal for thirty people costs the company ninety euros. Would Tuesday at eleven work for a tasting?',None
 if k=='yes' and offered and re.fullmatch(r'(yes|sure|please book it|yes please|yes that works|yes book it|tuesday works|yes tuesday works|okay|book it|yes please book it)[.! ]*',s.lower().strip().replace(',','')):return 'book','Your mock tasting is reserved for Tuesday at eleven. No invitation has been sent.','Tasting reserved • simulation'
 return 'offer','Would a tasting on Tuesday at eleven help you decide? Please say yes or no.',None
if __name__=='__main__':
 import subprocess,tempfile,pathlib
 script=[intro];offer=False
 for s in ['We already have a canteen.','It sounds too expensive.','Yes please.']:
  k,reply,state=respond(s,offer);offer=k in ('cost','offer');script.extend([s,reply])
 assert state.startswith('Tasting')
 with tempfile.TemporaryDirectory() as t:
  args=['ffmpeg','-loglevel','error','-y']
  for i,s in enumerate(script):
   p=pathlib.Path(t)/f'{i}.txt';p.write_text(s)
   args+=['-f','lavfi','-i',f"flite=textfile={p}:voice={'rms' if i%2 else 'slt'},aresample=24000,apad=pad_dur=0.45"]
  subprocess.run(args+['-filter_complex','concat=n=7:v=0:a=1','synthetic-rehearsal.mp3'],check=True)
