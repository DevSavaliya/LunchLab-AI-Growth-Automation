import os, re, json, time, uuid, sqlite3
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Lunch Lab · Budgetplaner", layout="wide")
st.markdown("""<style>
.block-container{max-width:1070px;padding-top:4rem}
h1,h2,.brand{font-family:Georgia,serif!important;font-weight:400!important}
.brand{font-size:24px}.brand i{color:#bb5528}
.plan{background:#103e34;color:white;padding:32px;border-radius:22px;margin-top:3px}
.sum{color:#ffe187;font:normal 48px Georgia;margin:12px 0 30px}
.line{display:flex;justify-content:space-between;border-bottom:1px solid #ffffff36;padding:13px 0}
.track{background:#95dab5;border-radius:14px;overflow:hidden;margin-bottom:16px}
.track div{height:12px;background:#ffe187}
</style><div class="brand"><b>Bella&Bona</b> <i>/</i> Lunch Lab</div>""",unsafe_allow_html=True)
st.caption("Unabhängiger Bewerbungsprototyp · Nur Testdaten · Kein Versand")
st.title("Was kostet euer Bürolunch?")
st.write("Plant den monatlichen Zuschuss für euer Team. Die Rechnung seht ihr direkt, ganz ohne Anmeldung.")
city=st.selectbox("Standort für die Modellrechnung",["Nürnberg","Hamburg","München","Berlin","Stuttgart"])
def number(v):
    return f"{v:,.2f}".translate(str.maketrans(".,",",."))
def eur(v):
    return number(v)+" €"
def count(v):
    return number(v).removesuffix(",00")

left,right=st.columns(2,gap="medium")
with left.container(border=True):
    st.header("Euer Team")
    x,y=st.columns(2)
    n=x.number_input("Personen am Standort",1,100000,120)
    days=y.number_input("Liefertage im Monat",1,31,20)
    a=st.slider("Täglich vor Ort",0,100,75,format="%d %%")
    u=st.slider("Davon bestellen",0,100,40,format="%d %%")
    price=st.slider("Preis je Essen",7.9,10.4,9.0,0.1,format="%.2f €")
    sub=st.slider("Zuschuss je Essen",0.0,price,3.0,0.1,format="%.2f €")
daily=n*a*u/10000
monthly=daily*days
budget=monthly*sub
rows=[("Bestellungen pro Tag",count(daily)),("Essen pro Monat",count(monthly)),("Eigenanteil pro Essen",eur(price-sub)),("Gesamtwert pro Monat",eur(monthly*price))]
lines="".join(f'<div class="line"><span>{k}</span><b>{v}</b></div>' for k,v in rows)
right.markdown(f"""<div class="plan">{city} · Planungsszenario
<div style="font:26px Georgia;margin-top:24px">Arbeitgeberbudget pro Monat</div>
<div class="sum">{eur(budget)}</div><div class="track"><div style="width:{100*sub/price}%"></div></div>
{lines}<br><small>{count(daily)} Bestellungen × {days} Tage × {eur(sub)} Zuschuss<br>Modellrechnung mit Durchschnittswerten</small></div>""",unsafe_allow_html=True)

url=os.getenv("DATABASE_URL")
if not url:
    try:
        url=st.secrets.get("DATABASE_URL")
    except FileNotFoundError:
        url=None

def save(record):
    if url:
        import psycopg
        db=psycopg.connect(url,connect_timeout=6)
    else:
        db=sqlite3.connect(Path.home()/"lunchlab_demo.sqlite3")
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS lunchlab_demo (id TEXT PRIMARY KEY, created BIGINT, details TEXT)")
            arg="%s" if url else "?"
            db.execute("DELETE FROM lunchlab_demo WHERE created < "+arg,(int(time.time())-604800,))
            result=db.execute(f"INSERT INTO lunchlab_demo SELECT {arg},{arg},{arg} WHERE (SELECT COUNT(*) FROM lunchlab_demo)<1000",
                (record["id"],int(time.time()),json.dumps(record,ensure_ascii=False)))
            return result.rowcount==1
    finally:
        db.close()

with st.expander("Probiertermin anfragen · Simulation"):
    st.caption(("Projektdatenbank" if url else "Temporärer Demospeicher · Daten können bei einem Neustart verloren gehen")+
               " · Löschung nach 7 Tagen beim nächsten Schreibzugriff. Kein Versand.")
    with st.form("demo"):
        x,y=st.columns(2)
        person=x.text_input("Name",placeholder="Alex Beispiel",max_chars=70).strip()
        company=y.text_input("Firmenname",placeholder="Musterteam GmbH",max_chars=90).strip()
        email=st.text_input("Test-E-Mail (nur @example.com)",placeholder="alex@example.com",max_chars=120).strip().lower()
        canteen=st.selectbox("Aktuelle Verpflegung",["Keine Kantine","Alternative gesucht","Gut versorgt","Unklar"])
        consent=st.checkbox("Ich verwende ausschließlich erfundene Testdaten. Es erfolgt keine Kontaktaufnahme.")
        if st.form_submit_button("Testanfrage speichern",type="primary"):
            if not (consent and person and company and re.fullmatch(r"[a-z0-9._+-]+@example\.com",email)):
                st.error("Bitte alle Felder mit Testdaten ausfüllen und die Bestätigung anklicken.")
            else:
                task="Standort und Bedarf prüfen" if n<50 or canteen=="Gut versorgt" or not daily else "Bedarf für Probiertermin prüfen"
                record=dict(id=str(uuid.uuid4()),city=city,company=company,person=person,email=email,
                    staff=n,days=days,attendance=a,uptake=u,price=price,subsidy=sub,budget=round(budget,2),
                    canteen=canteen,status="Simulation · nicht qualifiziert",task=task,approved=False)
                try:
                    if save(record):
                        st.session_state["latest"]=record
                        st.success("Testanfrage und Aufgabe gespeichert. Kein Versand.")
                    else:
                        st.error("Demospeicher voll.")
                except Exception:
                    st.error("Speichern fehlgeschlagen. Bitte Datenbankverbindung prüfen.")
if "latest" in st.session_state:
    r=st.session_state.latest
    with st.container(border=True):
        st.subheader("CRM · letzte Testanfrage")
        st.text(f"""{r['city']} · {r['company']}
{r['person']} · {r['email']}
{r['staff']} Personen · {eur(r['budget'])}
{r['status']}
Aufgabe für Sales: {r['task']}
Freigabe: gesperrt""")
        if st.button("Lokale Ansicht löschen"):
            del st.session_state["latest"]
            st.rerun()
