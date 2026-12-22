/* =================== ALTERSGRUPPE ===================
   Gesetze in den USA (Texas seit 04.06.2026, Kalifornien ab 01.01.2027) und
   in Brasilien verlangen, dass Apps die Altersgruppe beachten, die Google
   oder Apple aus dem Konto kennen. Entschieden von Ajdin am 28.11.2026:
     unter ALTER_MIN        freundliche Sperre mit Weg fuer Einspruch
     ALTER_MIN bis 17       die App laeuft, Werbung nie personalisiert
     ab 18 oder kein Signal alles wie immer
   Gefragt wird das Plugin ZmajAlter (ZmajAlter.java, ZmajAlter.swift), und
   das antwortet nur dort, wo ein Gesetz gilt. Ueberall sonst, im Browser,
   auf alten Geraeten und bei Fehlern aendert sich nichts.

   WOHIN DAS ALTER GEHT: nirgends. Es steht nicht im Lernstand, nicht in der
   Sicherung und nicht in der Cloud, und auch das Werbe-SDK erfaehrt es
   nicht (kein tagForUnderAgeOfConsent) - es bekommt nur npa, wie bei jedem,
   der die Personalisierung ausgeschaltet hat. Auf dem Geraet gemerkt wird
   nur, dass jemand minderjaehrig ist, damit die Regel auch ohne Netz haelt.
   Bei Erwachsenen wird nichts gemerkt. 22.12.2026 */
const ALTER_MIN = 13;              // die einzige Stelle fuer diese Grenze
const ALTER_ERWACHSEN = 18;
const ALTER_WARTEN_MS = 8000;      // so lange warten Werbung und Cloud hoechstens
const ALTER_KONTAKT = 'https://zmaj-lernapp.github.io/kontakt.html';

/* '' = keine Regel, 'jugend' oder 'gesperrt'. */
let alterGruppe = '';
try{
  const v = localStorage.getItem('zmaj_alter');
  if(v === 'jugend' || v === 'gesperrt') alterGruppe = v;
}catch(e){}
let alterKarteDarf = false;        // erst nach dem Laden, vorher fehlen die Texte
let alterFrage = null;             // laufende Abfrage
let alterErste = null;             // die Abfrage vom Start, mit Frist

const alterGesperrt = () => alterGruppe === 'gesperrt';
const alterJugend = () => alterGruppe === 'jugend';
const alterPlugin = () => (window.Capacitor && window.Capacitor.Plugins
                           && window.Capacitor.Plugins.ZmajAlter) || null;

/* Aus der Antwort des Plugins die Gruppe. null heisst: nichts erfahren, es
   bleibt, was gemerkt ist. Google zaehlt "oben" mit (0 bis 12), bei Apple
   steht das nicht in der Anleitung und koennte auch 13 heissen - deshalb
   gilt genau ALTER_MIN als Kind, wenn die Gruppe darunter anfaengt. Was
   nicht klar darunter liegt, wird nicht gesperrt. */
function alterEinordnen(r){
  if(!r || r.ok !== true) return null;
  const zahl = x => typeof x === 'number' && isFinite(x) ? x : null;
  const unten = zahl(r.unten), oben = zahl(r.oben);
  if(unten === null && oben === null) return '';
  if(unten !== null && unten >= ALTER_ERWACHSEN) return '';
  if(oben !== null && oben <= ALTER_MIN && (unten === null || unten < ALTER_MIN)) return 'gesperrt';
  return 'jugend';
}

/* Fragen und anwenden. Wirft nie. Eine Antwort nach der Frist gilt trotzdem. */
function alterPruefen(){
  if(alterFrage) return alterFrage;
  const P = alterPlugin();
  if(!P) return Promise.resolve();
  alterFrage = (async ()=>{
    let neu = null;
    try{ neu = alterEinordnen(await P.abfragen({grenzen: [ALTER_MIN, ALTER_ERWACHSEN]})); }catch(e){}
    if(neu !== null) alterSetzen(neu);
  })().finally(()=>{ alterFrage = null; });
  return alterFrage;
}
/* Fuer admobStart() und den ersten Cloud-Abgleich: loest auf, sobald die
   Antwort vom Start da ist, spaetestens nach ALTER_WARTEN_MS. */
function alterBereit(){
  if(!alterErste){
    alterErste = Promise.race([alterPruefen(),
                               new Promise(f => setTimeout(f, alterPlugin() ? ALTER_WARTEN_MS : 0))]);
  }
  return alterErste;
}

function alterSetzen(neu){
  const vorher = alterGruppe;
  alterGruppe = neu;
  try{
    if(neu) localStorage.setItem('zmaj_alter', neu);
    else localStorage.removeItem('zmaj_alter');
  }catch(e){}
  if(neu === vorher) return;
  alterKarteZeigen();
  if(!alterKarteDarf) return;      // im Start laeuft alles Weitere ohnehin noch
  benPlanen();                     // Erinnerungen weg oder wieder da
  if(vorher === 'gesperrt'){ cloudAbgleich('start'); werbungVorbereiten(); }
}

/* Die Karte: deckend ueber der ganzen App, wie beim Pflicht-Update. Sie
   traegt die Klasse nachfrage, damit alle anderen Fragen warten. Die
   Zurueck-Taste schliesst die App (zurueckTaste). */
function alterKarteZeigen(){
  let k = document.querySelector('.alterssperre');
  if(!alterGesperrt()){ if(k) k.remove(); return; }
  if(!alterKarteDarf || k) return;
  try{ stilleBitte(); }catch(e){}
  k = document.createElement('div');
  k.className = 'nachfrage alterssperre';
  k.setAttribute('role', 'alertdialog');
  k.setAttribute('aria-modal', 'true');
  k.setAttribute('aria-labelledby', 'alterTitel');
  k.setAttribute('aria-describedby', 'alterText');
  k.innerHTML =
    '<div class="nachfragebox einstbox">' +
      '<div class="celebrate"><div class="zmaj idle">' + zmaj('happy') + '</div></div>' +
      '<h3 id="alterTitel"></h3><div class="txt" id="alterText"></div>' +
      '<button type="button" class="btn know" id="alterNochmal"></button>' +
      '<button type="button" class="btn ghost" id="alterKontakt"></button>' +
    '</div>';
  k.querySelector('h3').textContent = t('alter.titel', {alter: ALTER_MIN});
  k.querySelector('.txt').textContent = t('alter.text', {alter: ALTER_MIN});
  const nochmal = k.querySelector('#alterNochmal'), kontakt = k.querySelector('#alterKontakt');
  nochmal.textContent = t('alter.nochmal');
  kontakt.textContent = t('alter.kontakt');
  nochmal.addEventListener('click', async ()=>{
    nochmal.disabled = true;
    await Promise.race([alterPruefen(), new Promise(f => setTimeout(f, ALTER_WARTEN_MS))]);
    nochmal.disabled = false;
  });
  kontakt.addEventListener('click', ()=>{ try{ window.open(ALTER_KONTAKT, '_blank', 'noopener'); }catch(e){} });
  document.body.appendChild(k);
  try{ nochmal.focus(); }catch(e){}
}

/* Aus init(), sobald die Texte da sind. */
function alterNachStart(){
  alterKarteDarf = true;
  alterKarteZeigen();
}
/* Gesperrt und zurueck in der App: vielleicht wurde das Alter inzwischen im
   Konto berichtigt. */
document.addEventListener('visibilitychange', ()=>{
  if(skripteDa && !document.hidden && alterGesperrt()) alterPruefen();
});
var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
