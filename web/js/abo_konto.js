/* =================== ABO AUF BEIDEN GERAETEN (2.2, 24.12.2026) ===================
   Wer bei Google abonniert hat, soll mit demselben Zmaj-Konto auch auf dem
   iPhone die Vollversion haben, und umgekehrt. Google und Apple wissen
   nichts voneinander, darum fragt die App den eigenen kleinen Pruefdienst
   (Ordner zmaj-abo-dienst). Ajdins Ja: 23.12.2026.

   Vier Regeln:
   1. Ohne Adresse (ABO_DIENST, app_bauen.py) gibt es das alles nicht: keine
      Anfrage, kein Eintrag im Speicher, die App ist wie 2.1.
   2. Der Store auf dem eigenen Geraet zaehlt zuerst. zmaj_voll gehoert ihm
      allein, hier schreibt niemand hinein.
   3. Antwortet der Dienst nicht, aendert sich nichts. Nur ein klares Nein
      nimmt die Vollversion vom anderen Geraet wieder weg.
   4. Die letzte Antwort gilt ohne Netz hoechstens bis "laeuft bis" und nur
      fuer das Konto, fuer das sie kam. */
const ABO_DIENST_AN = CLOUD_AN && /^https:\/\/[a-z0-9-]+(\.[a-z0-9-]+)+$/.test(ABO_DIENST);
const ABO_KONTO_SCHLUESSEL = 'zmaj_abo_konto';   // {uid, bis, store}
const ABO_KONTO_ABSTAND = 6 * 3600000;           // so oft fragt auch der Dienst den Store
/* Laenger laeuft kein Abo. Faengt einen verdrehten Wert im Speicher ab. */
const ABO_KONTO_LAENGSTENS = 401 * 86400000;

function aboKontoStand(){
  if(!ABO_DIENST_AN) return null;
  let d = null;
  try{ d = JSON.parse(localStorage.getItem(ABO_KONTO_SCHLUESSEL) || 'null'); }catch(e){}
  const m = cloudMerker();
  return d && m && d.uid === m.uid && Number.isFinite(d.bis) ? d : null;
}
/* Laeuft ein Abo, das der Pruefdienst fuer dieses Konto kennt? */
function kontoAboLaeuft(){
  const d = aboKontoStand(), jetzt = Date.now();
  return !!d && d.bis > jetzt && d.bis <= jetzt + ABO_KONTO_LAENGSTENS;
}
/* Kommt die Vollversion nur vom Konto und nicht vom Store dieses Geraets?
   Dann fuehrt "Abo verwalten" hier ins Leere. */
const aboWoanders = () => kontoAboLaeuft() && !vollversionGemerkt();

/* Nach einer neuen Antwort, nach dem Abmelden oder wenn "laeuft bis"
   vorbei ist. Zeichnet nur, wenn sich etwas geaendert hat. */
function aboKontoAnwenden(){
  if(!ABO_DIENST_AN || !standGeladen) return;
  const an = vollversionGemerkt() || dauerVoll || kontoAboLaeuft();
  if(an !== premium){ premium = an; renderLives(); drachenNeu(); renderLaden(); }
  vollZeileZeigen();
}
function aboKontoVergessen(){
  if(!ABO_DIENST_AN) return;
  try{ localStorage.removeItem(ABO_KONTO_SCHLUESSEL); }catch(e){}
  aboKontoGefragt = null;
  aboKontoAnwenden();
}

/* Eine Anfrage an den Dienst. Der Ausweis steht im Kopf und nie in der
   Adresse. Gibt {status, daten} zurueck, ohne Antwort status 0. */
async function aboDienstFragen(methode, weg, ausweis, daten){
  const ab = new AbortController(), uhr = setTimeout(() => ab.abort(), 10000);
  try{
    const kopf = {Authorization: 'Bearer ' + ausweis};
    if(daten) kopf['Content-Type'] = 'application/json';
    const r = await fetch(ABO_DIENST + weg, {method: methode, headers: kopf, body: daten ? JSON.stringify(daten) : undefined,
      cache: 'no-store', credentials: 'omit', redirect: 'error', referrerPolicy: 'no-referrer', signal: ab.signal});
    let d = null;
    try{ d = await r.json(); }catch(e){}
    return {status: r.status, daten: d};
  }catch(e){ return {status: 0, daten: null}; }
  finally{ clearTimeout(uhr); }
}

let aboKontoGefragt = null;   // {uid, wann}: letzte brauchbare Antwort
let aboKontoVersuch = 0;      // letzter Versuch, auch ein gescheiterter
let aboKontoLauf = null;      // die Anfrage, die gerade unterwegs ist
/* Beim Dienst nachsehen und einen eigenen Kauf dabei gleich melden.
   sofort: auch wenn die letzte Antwort noch frisch ist (Kauf, Anmeldung,
   vor dem Kaufkasten). Wirft nie. */
function aboKontoNachsehen(sofort){
  if(!ABO_DIENST_AN) return Promise.resolve();
  /* Laeuft schon eine, reicht die - ausser es hat sich gerade etwas
     geaendert. Dann danach noch einmal. */
  if(aboKontoLauf) return sofort ? aboKontoLauf.then(() => aboKontoNachsehen(true)) : aboKontoLauf;
  const m = cloudMerker(), jetzt = Date.now();
  if(!m || m.art === 'anonym' || !standGeladen || navigator.onLine === false) return Promise.resolve();
  if(!sofort){
    const d = aboKontoStand(), alt = aboKontoGefragt && aboKontoGefragt.uid === m.uid ? jetzt - aboKontoGefragt.wann : Infinity;
    const abgelaufen = !!d && d.bis <= jetzt;
    if(alt < (abgelaufen ? 600000 : ABO_KONTO_ABSTAND) || Math.abs(jetzt - aboKontoVersuch) < 60000) return Promise.resolve();
  }
  aboKontoVersuch = jetzt;
  aboKontoLauf = aboKontoFragen(m).catch(() => {}).then(() => { aboKontoLauf = null; });
  return aboKontoLauf;
}
async function aboKontoFragen(m){
  const adapter = cloudAdapter();
  if(!adapter || !adapter.ausweis) return;
  const vorher = m.token, ausweis = await adapter.ausweis(m);
  if(m.token !== vorher){          // Firebase hat den Erneuerungsschluessel getauscht
    const n = cloudMerker();
    if(n && n.uid === m.uid && n.token === vorher){ n.token = m.token; cloudMerkerSetzen(n, true); }
  }
  /* Der Beleg kommt frisch aus der Huelle und wird nirgends aufgehoben.
     Eine Huelle ohne beleg() (vor 2.2) fragt nur ab. */
  const P = aboPlugin();
  let b = null;
  if(P && typeof P.beleg === 'function' && vollversionGemerkt()){
    try{ b = await Promise.race([P.beleg(), new Promise(f => setTimeout(f, 8000))]); }catch(e){}
  }
  let r = null;
  if(b && typeof b.beleg === 'string' && b.beleg){
    r = await aboDienstFragen('POST', '/v1/kauf', ausweis, {store: b.store, beleg: b.beleg});
  }
  /* 422: diesen Kauf nimmt der Dienst nicht (Testkauf, Familienfreigabe).
     Auf diesem Geraet gilt er weiter, das Konto kann trotzdem eins haben. */
  if(!r || r.status === 422) r = await aboDienstFragen('GET', '/v1/stand', ausweis);
  const d = r.daten, jetzt = cloudMerker();
  if(r.status !== 200 || !d || typeof d.aktiv !== 'boolean') return;
  if(!jetzt || jetzt.uid !== m.uid) return;      // inzwischen abgemeldet
  if(d.aktiv && !Number.isFinite(d.bis)) return;
  aboKontoGefragt = {uid: m.uid, wann: Date.now()};
  try{
    if(d.aktiv) localStorage.setItem(ABO_KONTO_SCHLUESSEL, JSON.stringify({uid: m.uid, bis: d.bis, store: d.store}));
    else localStorage.removeItem(ABO_KONTO_SCHLUESSEL);
  }catch(e){}
  aboKontoAnwenden();
}

/* Vor dem Kaufkasten noch einmal nachsehen, damit niemand doppelt zahlt.
   Hoechstens vier Sekunden: haengt der Dienst, darf man trotzdem kaufen. */
async function aboKaufStarten(){
  if(!ABO_DIENST_AN){ vollWahlZeigen(); return; }
  if(aboLaeuft) return;                          // Doppeltipp
  aboLaeuft = true; vollZeileZeigen();
  try{ await Promise.race([aboKontoNachsehen(true), new Promise(f => setTimeout(f, 4000))]); }
  finally{ aboLaeuft = false; }
  if(premium || !sichtbar('settingsView')){ vollZeileZeigen(); return; }
  vollWahlZeigen();
}

/* Beim Loeschen des Kontos, mit dem frischen Ausweis und bevor es das Konto
   nicht mehr gibt (loeschen() in cloud_adapter.js). Klappt es nicht, wird
   erst einmal gar nichts geloescht. Beim zweiten Versuch geht es ohne: ein
   abgeschalteter Dienst darf das Loeschen nicht fuer immer aufhalten, und
   der Eintrag verfaellt dort spaetestens 60 Tage nach dem Ende des Abos. */
let aboKontoLoeschVersuch = '';   // das Konto, bei dem es schon einmal nicht ging
async function aboKontoLoeschen(ausweis){
  const m = cloudMerker(), uid = m ? m.uid : '';
  if(!m || m.art === 'anonym') return;           // hat dort nie einen Eintrag
  const r = await aboDienstFragen('DELETE', '/v1/konto', ausweis);
  if(r.status === 200 || aboKontoLoeschVersuch === uid){ aboKontoLoeschVersuch = ''; return; }
  aboKontoLoeschVersuch = uid;
  const f = new Error('abo dienst'); f.grund = 'ABO_DIENST'; throw f;
}

if(ABO_DIENST_AN){
  document.addEventListener('visibilitychange', ()=>{
    if(!skripteDa || document.hidden) return;
    aboKontoAnwenden();                          // "laeuft bis" kann inzwischen vorbei sein
    aboKontoNachsehen(false);
  });
}

var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
