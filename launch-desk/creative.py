"""Bella&Bona candidate sandbox. Offline rendering only."""
import csv, os, re, shutil, sys, tempfile, subprocess, math
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

os.chdir(Path(__file__).resolve().parent)
CITY = sys.argv[1] if len(sys.argv)>1 else 'Nürnberg'
ONE = int(sys.argv[2]) if len(sys.argv)>2 else None
ORDER = 'Admin Subsidy Choice Hybrid Reuse Canteen Onboarding Budget Price Pilot'.split()
INK, PAPER, RED, LIME, GOLD, TEAL = '#103c32','#fffbef','#f9714f','#deef85','#ffc753','#92dbcd'
PALETTE = dict(Office=GOLD,Finance=TEAL,HR='#ffb598',Workplace=LIME,Facility='#a8d7f0',CEO='#d1c2fb',Procurement='#f5cb92')
LABEL = dict(Office='OFFICE MANAGEMENT',Finance='FINANZEN',HR='PERSONAL',Workplace='BÜROPLANUNG',Facility='FACILITY MANAGEMENT',CEO='GESCHÄFTSFÜHRUNG',Procurement='EINKAUF')
@lru_cache(None)
def font(size,bold=True):
    return ImageFont.truetype('fonts/Lato_'+('700Bold' if bold else '400Regular')+'.ttf',size)
def check(test,msg):
    if not test: raise ValueError(msg)
def draw_scene(d,key,p,accent):
    # Animation progress controls the illustration, independent of the copy.
    def box(x,y,w,h,c,r=25):
        d.rounded_rectangle((x,y,x+w,y+h),r,fill=c)
    def dot(x,y,r,c):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    def txt(x,y,t,n=38,c=INK):
        d.text((x,y),t,c,font(n),anchor='mm')
    def plate(x,y,r,offset):
        dot(x+6,y+9,r,INK);dot(x,y,r,PAPER);dot(x,y,r-14,'#f4dbab')
        for k in range(10):
            a=k*.628+offset+p*.55
            u,v=x+math.cos(a)*r*.56,y+math.sin(a)*r*.56
            dot(u,v,r*.237,[RED,'#218966',GOLD][(k//4+offset)%3])
            dot(u-5,v-6,4,PAPER)
        dot(x,y,r*.32,PAPER);dot(x,y,r*.19,GOLD)
    if key=='list':
        box(135,319,810,338,PAPER)
        for k,name in enumerate(['Auswählen','Selbst bestellen','Gemeinsam essen']):
            y=387+100*k
            dot(218,y,31,INK)
            if p>(k+.5)/3: d.line([(203,y),(214,y+11),(234,y-12)],LIME,8)
            d.text((280,y),name,INK,font(43),anchor='lm')
        plate(815,487,105,1)
    elif key=='bill':
        box(175,315,730,353,PAPER)
        txt(540,370,'BEISPIEL   /   EIN TEAMTAG',29)
        txt(540,453,'30 Essen   ×   3 €',64)
        d.line((221,509,858,509),INK,3)
        txt(540,585,'90 €',int(60+42*p))
    elif key=='plates':
        for k in range(3): plate(232+305*k,495+int(45*math.sin(3*p+k*2)),137,k)
    elif key=='bars':
        box(109,321,862,340,PAPER)
        txt(540,376,'BEISPIEL   /   PERSONEN IM BÜRO',30)
        for k,t in enumerate(['Di','Fr']):
            y=432+k*111
            txt(191,y+35,t,42)
            box(255,y,round((554-277*k)*p)+5,71,INK,16)
            txt(875,y+35,str(60-30*k),43)
    elif key=='box':
        box(282,424,516,217,INK,55);box(305,440,470,176,PAPER,38)
        for k in range(3): dot(404+135*k,528,57,[RED,GOLD,'#419873'][k])
        y=321+round(111*p)
        box(255,y,570,99,INK,40);box(270,y+9,540,72,LIME,36)
        txt(540,y+44,'MEHRWEG',34)
    elif key=='compare':
        for k,t in enumerate(['Kantine','Zuschuss']):
            x=305+k*470
            box(x-209,330,418,315,[PAPER,INK][k])
            c=[INK,LIME][k]
            txt(x,395,t,44,c)
            for j in range(5):
                h=round((122 if not k else [45,120,68,101,43][j])*p)+3
                box(x-151+64*j,584-h,44,h,c,9)
            txt(x,610,['Eigene Kosten','Je Bestellung'][k],28,c)
    elif key=='badge':
        box(192,318,696,350,PAPER,47);box(469,339,142,18,INK,9)
        plate(367,506,118,0)
        txt(683,462,'Willkommen!',48)
        txt(683,535,'12 Uhr · Teamlunch',34)
    elif key=='grid':
        box(118,326,844,330,INK)
        for k in range(20):
            dot(195+k%5*70,389+k//5*65,24,LIME if k<round(p*20) else '#42665b')
        txt(710,437,'200',102,LIME)
        txt(710,540,'Essen à 3 €',38,PAPER)
        txt(710,593,'Zuschuss',35,PAPER)
    elif key=='price':
        box(121,320,838,342,PAPER)
        txt(540,381,'BEISPIEL   /   GERICHT FÜR 7,90 €',30)
        box(176,444,728,94,INK,26)
        box(176,444,round(271*p)+6,94,RED,26)
        txt(310,590,'3 € Firma',38);txt(679,590,'4,90 € selbst',38)
    elif key=='calendar':
        box(165,315,750,351,PAPER)
        for i,t in enumerate(['Mo','Di','Mi','Do','Fr']):
            x=260+i*140
            txt(x,366,t,35)
            for j in range(4):
                box(x-54,406+j*58,108,46,INK if i==1 and j<round(p*4) else '#e4e6d9',12)
                if i==1 and j<round(p*4):dot(x,429+j*58,12,GOLD)
    else: raise ValueError('Unknown scene '+key)

def render(b,mode,step=0,p=1):
    accent=PALETTE.get(b['persona'],LIME)
    bg=[accent,PAPER,accent][step]
    im=Image.new('RGB',(1080,1080),bg)
    d=ImageDraw.Draw(im)
    def text(x,y,s,n,anchor='lm',color=INK):
        d.text((x,y),s,color,font(n),anchor=anchor)
    def paragraph(s,y,maxsize,height,bold=True):
        for size in range(maxsize,31,-2):
            f=font(size,bold)
            lines=['']
            for word in s.split():
                trial=(lines[-1]+' '+word).strip()
                if d.textlength(trial,f)>950: lines.append(word)
                else: lines[-1]=trial
            if len(lines)*size*1.14<=height and all(d.textlength(line,f)<=950 for line in lines):
                for i,line in enumerate(lines):
                    d.text((540,y+(i-(len(lines)-1)/2)*size*1.14),line,INK,f,anchor='mm')
                return
        raise ValueError('Shorten copy: '+s)
    text(60,64,'Bella&Bona',43)
    label=LABEL.get(b['persona'],b['persona'].upper())+'   /   '+CITY.upper()
    check(d.textlength(label,font(26))<680,'Shorten city or persona')
    text(1020,66,label,26,'rm')
    d.line((60,111,1020,111),INK,3)
    head=[b['hook'],b['question'],'Was kostet Ihr Bürolunch?'][step]
    paragraph(head,210,76,176)
    if step==2:
        # Show the inputs to the calculator, without inventing a result.
        d.rounded_rectangle((123,313,957,670),38,INK)
        for k,t in enumerate(['Teamgröße','Bürotage','Zuschuss']):
            y=389+k*101
            text(179,y,t,40,'lm',PAPER)
            x=488
            end=x+int((312,197,254)[k]*p)
            d.rounded_rectangle((x,y-6,887,y+6),6,'#52776c')
            d.rounded_rectangle((x,y-6,end+1,y+6),6,LIME)
            d.ellipse((end-20,y-20,end+20,y+20),fill=GOLD)
    else:
        draw_scene(d,b['scene'],p,accent)
    body=b['body'] if mode=='png' or step==1 else (b['tip'] if step==2 else '')
    if body: paragraph(body,772,46,155,False)
    elif mode=='pdf': text(540,770,'Weiter zum Beispiel',39,'mm')
    else: text(540,770,'BÜROLUNCH   /   '+CITY.upper(),30,'mm')
    action=b['action'] if mode=='png' or step==2 else ['So funktioniert’s','Jetzt weiterrechnen'][step]
    check(d.textlength(action,font(41))<720,'CTA too long')
    d.rounded_rectangle((105,872,975,978),53,INK)
    text(508,921,action,41,'mm',PAPER)
    d.line([(875,925),(921,925)],PAPER,6)
    d.line([(903,907),(922,925),(903,943)],PAPER,6)
    if mode=='pdf':text(540,1024,f'{step+1}   /   3',27,'mm')
    if mode=='mp4': d.rectangle((0,1063,round(360*(step+p)),1079),INK)
    return im

def movie(b,path):
    ff=shutil.which('ffmpeg')
    if not ff:
        import imageio_ffmpeg
        ff=imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','10','-i','-',
        '-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','ultrafast','-crf','18','-threads','3','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for step in range(3):
            for frame in range(40):
                if frame<=18:
                    progress=1-(1-frame/18)**2
                    data=render(b,'mp4',step,progress).tobytes()
                proc.stdin.write(data)
        proc.stdin.close()
        check(proc.wait()==0,'Video failed')

def main():
    with open('briefs.csv',encoding='utf-8-sig',newline='') as h: rows=list(csv.DictReader(h))
    check([b['angle'] for b in rows]==ORDER,'Keep dashboard angle IDs in original order')
    check(len({b['hook'].strip().lower() for b in rows})==10,'Duplicate hook')
    check(len({b['scene'] for b in rows})==10,'Duplicate scene')
    check(ONE is None or 1<=ONE<=10,'Choose 1 to 10')
    records=[]
    dest=Path('preview' if ONE else 'creatives')
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        for i,b in enumerate(rows,1):
            if ONE and ONE!=i:continue
            check(None not in b and all(x and x.strip() for x in b.values()),'Check CSV row '+str(i))
            check(b['format'] in ['all','png','pdf','mp4'],'Unknown format')
            check(not re.search(r'[„“”"★]|bewertungen|kunden sagen|garantiert|kostenlos|steuerfrei|%|testimonial|marktführer|studie zeigt',' '.join(b.values()),re.I),'Review claim in row '+str(i))
            for ext in (['png','pdf','mp4'] if b['format']=='all' else [b['format']]):
                name=f"{i:02}-{b['angle']}.{ext}"
                file=Path(tmp)/name
                if ext=='png':render(b,ext).save(file)
                elif ext=='pdf':
                    cards=[render(b,ext,j) for j in range(3)]
                    cards[0].save(file,save_all=True,append_images=cards[1:],resolution=144,quality=95)
                else:movie(b,file)
                records.append({**b,'format':ext,'city':CITY,'path':(dest/name).as_posix(),'checks':'Layout and copy filter passed. Manual brand and claim review pending.'})
                print(name,flush=True)
        for f in Path(tmp).iterdir():os.replace(f,dest/f.name)
    with open('preview.csv' if ONE else 'manifest.csv','w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=records[0]);w.writeheader();w.writerows(records)
    print(len(records),'assets')
if __name__=='__main__':main()
