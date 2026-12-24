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
   der die Personalisierung ausgeschaltet hat. Auch gemerkt wird nichts: der
   Speicher der Seite wandert mit Androids Sicherung zu Google. Jeder Start
   fragt neu, und nach einem Fehler (kein Netz) wird bei der naechsten
   Gelegenheit noch einmal gefragt. 22.12.2026 */
const ALTER_MIN = 13;              // die einzige Stelle fuer diese Grenze
const ALTER_ERWACHSEN = 18;
const ALTER_WARTEN_MS = 8000;      // so lange warten Werbung und Cloud hoechstens
const ALTER_KONTAKT = 'https://zmaj-lernapp.github.io/kontakt.html';
const ALTER_LOESCHEN = 'https://zmaj-lernapp.github.io/konto-loeschen.html';

/* '' = keine Regel, 'jugend' oder 'gesperrt'. */
let alterGruppe = '';
let alterFehler = false;           // die letzte Abfrage brachte keine Antwort
let alterHaengt = false;           // die letzte Abfrage hat nach der Frist noch nichts gesagt
let alterNachgefragt = 0;          // so oft deswegen neu gefragt, siehe alterNochmalFragen()
let alterNr = 0, alterGilt = 0;    // laufende Nummer der Abfragen, und welche zuletzt galt
let alterOffen = false;            // die erste Abfrage laeuft noch, siehe cloudAbgleich()
let alterKarteDarf = false;        // erst nach dem Laden, vorher fehlen die Texte
let alterFrage = null;             // laufende Abfrage
let alterErste = null;             // die Abfrage vom Start, mit Frist

const alterGesperrt = () => alterGruppe === 'gesperrt';
const alterJugend = () => alterGruppe === 'jugend';
const alterPlugin = () => (window.Capacitor && window.Capacitor.Plugins
                           && window.Capacitor.Plugins.ZmajAlter) || null;

/* Aus der Antwort des Plugins die Gruppe. null heisst: nichts erfahren, es
   bleibt, was in dieser Sitzung galt. "oben" zaehlt mit (0 bis 12). Bei
   Apple heisst eine fehlende untere Grenze "unter der kleinsten Grenze",
   ZmajAlter.swift macht daraus ein klares oben = 12. Was nicht klar unter
   ALTER_MIN liegt, wird nicht gesperrt. */
function alterEinordnen(r){
  if(!r || r.ok !== true) return null;
  const zahl = x => typeof x === 'number' && isFinite(x) ? x : null;
  const unten = zahl(r.unten), oben = zahl(r.oben);
  if(unten === null && oben === null) return '';
  if(unten !== null && unten >= ALTER_ERWACHSEN) return '';
  if(oben !== null && oben < ALTER_MIN) return 'gesperrt';
  return 'jugend';
}

/* Fragen und anwenden. Wirft nie. Eine Antwort nach der Frist gilt trotzdem.
   Haengt das Plugin, darf nach der Frist neu gefragt werden. Kommen dann
   zwei Antworten, gilt die zur spaeteren Frage (24.12.2026). */
function alterPruefen(){
  if(alterFrage) return alterFrage;
  const P = alterPlugin();
  if(!P) return Promise.resolve();
  const nr = ++alterNr;
  alterHaengt = false;
  const frage = (async ()=>{
    let neu = null;
    try{ neu = alterEinordnen(await P.abfragen({grenzen: [ALTER_MIN, ALTER_ERWACHSEN]})); }catch(e){}
    if(nr === alterNr) alterHaengt = false;
    if(neu === null){ if(nr === alterNr) alterFehler = true; return; }
    if(nr < alterGilt) return;
    alterGilt = nr; alterFehler = alterHaengt = false;
    alterSetzen(neu);
  })();
  const frei = ()=>{ if(alterFrage === frage) alterFrage = null; };
  alterFrage = frage;
  frage.then(frei, frei);
  setTimeout(()=>{ if(alterFrage === frage){ alterHaengt = true; frei(); } }, ALTER_WARTEN_MS);
  return frage;
}
/* Fuer admobStart() und den ersten Cloud-Abgleich: loest auf, sobald die
   Antwort vom Start da ist, spaetestens nach ALTER_WARTEN_MS. */
function alterBereit(){
  if(!alterErste){
    alterOffen = !!alterPlugin();
    alterErste = Promise.race([alterPruefen(),
                               new Promise(f => setTimeout(f, alterPlugin() ? ALTER_WARTEN_MS : 0))])
      .finally(()=>{ alterOffen = false; });
  }
  return alterErste;
}

function alterSetzen(neu){
  const vorher = alterGruppe;
  alterGruppe = neu;
  if(neu === vorher) return;
  alterKarteZeigen();
  if(!alterKarteDarf) return;      // im Start laeuft alles Weitere ohnehin noch
  benPlanen();                     // Erinnerungen weg oder wieder da
  if(vorher === 'gesperrt'){ cloudAbgleich('start'); if(!admobDa()) werbungVorbereiten(); }
}

/* Die Karte: deckend ueber der ganzen App, wie beim Pflicht-Update. Sie
   traegt die Klasse nachfrage, damit alle anderen Fragen warten. Die
   Zurueck-Taste schliesst die App (zurueckTaste).
   Wer schon ein Konto oder ein Abo hat, kommt von hier nicht mehr in die
   Einstellungen. Darum steht der Weg zum Loeschen und zum Kuendigen auf der
   Karte selbst (Ajdin am 23.12.2026). */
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
      '<button type="button" class="btn ghost" id="alterLoeschen"></button>' +
      '<div class="txt" id="alterAbo"></div>' +
    '</div>';
  k.querySelector('h3').textContent = t('alter.titel', {alter: ALTER_MIN});
  k.querySelector('#alterText').textContent = t('alter.text', {alter: ALTER_MIN});
  k.querySelector('#alterAbo').textContent = t('alter.abo');
  const nochmal = k.querySelector('#alterNochmal'), kontakt = k.querySelector('#alterKontakt'),
        loeschen = k.querySelector('#alterLoeschen');
  nochmal.textContent = t('alter.nochmal');
  kontakt.textContent = t('alter.kontakt');
  loeschen.textContent = t('alter.loeschen');
  nochmal.addEventListener('click', async ()=>{
    nochmal.disabled = true;
    await Promise.race([alterPruefen(), new Promise(f => setTimeout(f, ALTER_WARTEN_MS))]);
    nochmal.disabled = false;
  });
  const seite = (knopf, adresse) => knopf.addEventListener('click', ()=>{
    try{ window.open(adresse, '_blank', 'noopener'); }catch(e){}
  });
  seite(kontakt, ALTER_KONTAKT);
  seite(loeschen, ALTER_LOESCHEN);
  document.body.appendChild(k);
  try{ nochmal.focus(); }catch(e){}
}

/* Aus init(), sobald die Texte da sind. */
function alterNachStart(){
  alterKarteDarf = true;
  alterKarteZeigen();
}
/* Gesperrt und zurueck in der App: vielleicht wurde das Alter inzwischen im
   Konto berichtigt. Nach einem Fehler ebenso, und sobald wieder Netz da ist.
   Hat die Abfrage gar nicht geantwortet (24.12.2026), wurde bis 2.1 erst beim
   naechsten Start wieder gefragt. Jetzt auch, aber nur nach einer Rueckkehr in
   die App und hoechstens zweimal: Vielleicht steht noch ein Fenster von Apple
   oder Google offen, und jede weitere Frage oeffnete ein zweites. */
const alterNochmalFragen = zurueck => {
  if(!skripteDa || document.hidden) return;
  if(alterGesperrt() || (alterFehler && !alterHaengt)){ alterPruefen(); return; }
  if(zurueck && alterHaengt && alterNachgefragt < 2){ alterNachgefragt++; alterPruefen(); }
};
document.addEventListener('visibilitychange', ()=> alterNochmalFragen(true));
window.addEventListener('online', ()=> alterNochmalFragen(false));
/* Mit einer Tastatur kommt man nicht an der Karte vorbei: Tasten erreichen
   die App dahinter nicht, und der Fokus bleibt auf ihren Knoepfen. */
window.addEventListener('keydown', e => {
  if(document.querySelector('.alterssperre')) e.stopImmediatePropagation();
}, true);
document.addEventListener('focusin', e => {
  const k = document.querySelector('.alterssperre');
  if(k && !k.contains(e.target)) try{ k.querySelector('#alterNochmal').focus(); }catch(x){}
});
var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
