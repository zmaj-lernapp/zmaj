/* =================== WIEDERHOLEN ===================
   Der Sammeltopf fuer falsch Beantwortetes - der zweite Wunsch der Tester
   vom 24.09.2026: gezielt wiederholen, ohne sich durch Gekonntes zu
   klicken. Festgelegt von Ajdin am 30.09.2026: ein eigener Reiter, Fehler
   aus Lektionen und Level-Tests, zehn Aufgaben je Runde, raus nach zweimal
   hintereinander richtig, und eine Runde zaehlt wie eine Lektion - Leben,
   Serie, Tagesaufgaben, Muenzen. Fuer alle, auch ohne Vollversion.

   Gemerkt wird nur ein Schluessel, nie die Aufgabe selbst. Die Texte sind
   je Sprache verschieden, die Schluessel nicht:
     w:<Wort-Kennung>             das Wort, wie in known
     s:<Level>|<bosnischer Satz>  ein Lueckensatz
     k:<Level>|<bosnischer Satz>  ein Satz aus Kacheln (seit 13.10.2026)
                                  Bei s: und k: immer der Satz aus vokabeln.py,
                                  auch wenn er mit einer anderen Zahl kam
                                  (task.v, 25.10.2026). Umbenannte Saetze:
                                  SAETZE_UMBENANNT.
     g:<Level>|<Nummer>           eine Grammatikaufgabe. Die Nummer statt
                                  der Loesung, weil sechs Loesungen mit
                                  uebersetzt werden ("weiblich (ona)").
   Dazu die Aufgabenart, in der es schiefging, und wie oft es seitdem
   hintereinander richtig war.

   Eine richtige Antwort direkt nach dem Fehler - die Wiederholung am Ende
   derselben Lektion - zaehlt nicht: da stand die Loesung eben noch auf dem
   Bildschirm. */
const TOPF_RUNDE = 10, TOPF_RAUS = 2, TOPF_MAX = 300;
function topfSchluessel(task){
  if(!task) return '';
  /* Luecke aus einem Beispielsatz (24.12.2026): Den Satz gibt es nur als
     Eintrag im Wortschatz, gemerkt wird das gefragte Wort. */
  if(task.s && task.s.eintrag) return task.w ? 'w:' + task.w.id : '';
  if(task.typ === 'gap' && task.s) return 's:' + task.s.kat + '|' + task.s.text;
  if(task.typ === 'kacheln' && task.s) return 'k:' + task.s.kat + '|' + task.s.bs;
  if(task.typ === 'gram' && task.g && task.g._lv) return 'g:' + task.g._lv + '|' + task.g._nr;
  /* Beim Zahnarzt: kein Schluessel heisst kein Fehler-Topf. Einen Stern
     bekommen seine Woerter seit 1.5 trotzdem, ueber sternSchluessel(). */
  if(task.w && task.w.id) return istZa(task.w.id) ? '' : 'w:' + task.w.id;
  return '';
}
/* Der Schluessel fuer den Stern (1.5, K1). Wie topfSchluessel(), nur
   bekommen auch die Woerter beim Zahnarzt einen: "w:za|<bosnisch>". Ajdin
   am 20.11.2026: "pack die zahnarzt wörter mit in den normalen stern topf
   wo alle anderen drin sind das ist nicht schlimm also theoretisch gesehen
   nur stern funktion beim zahnarzt einfügen mehr nicht". Also derselbe
   Topf und dieselbe Runde "Markiert" wie fuer alle Woerter, aber weiter
   kein Fehler-Topf und keine Kartei: die gehen ueber topfSchluessel() und
   wortNachId() und sehen den Teil nie. */
function sternSchluessel(task){
  if(task && task.w && istZa(task.w.id)) return 'w:' + task.w.id;
  return topfSchluessel(task);
}
const istZaStern = k => typeof k === 'string' && k.startsWith('w:') && istZa(k.slice(2));
function topfMerken(task, ok){
  const k = topfSchluessel(task);
  if(!k) return;
  const e = topf[k], typ = task.s && task.s.eintrag ? 'mc' : task.typ;   // siehe topfSchluessel: dort steht das Wort
  if(ok){
    if(!e || task.retry) return;
    e.n = (e.n || 0) + 1;
    if(e.n >= TOPF_RAUS){ delete topf[k]; entferntMerken('topf', k, e.z); }
    return;
  }
  topf[k] = {typ, n: 0, z: Date.now()};
  delete entfernt.topf[k];
  /* Deckel, damit der Lernstand nicht ohne Ende waechst. Es fallen die
     aeltesten Fehler weg. */
  const alle = Object.keys(topf);
  if(alle.length > TOPF_MAX){
    alle.sort((a, b) => (topf[a].z || 0) - (topf[b].z || 0))
        .slice(0, alle.length - TOPF_MAX).forEach(x => { delete topf[x]; });
  }
}
let _wortNachId = null;
function wortNachId(id){
  if(!_wortNachId){
    _wortNachId = new Map();
    CATEGORIES.forEach(c => c.words.forEach(w => { if(!_wortNachId.has(w.id)) _wortNachId.set(w.id, {w, c}); }));
  }
  return _wortNachId.get(id) || null;
}
/* Die Woerter beim Zahnarzt, nur fuer die Sterne (1.5, K1). Getrennt von
   wortNachId(), das nur den Lernpfad kennt: daran haengen Kartei,
   Fehler-Topf und Lektion, und die sollen den Teil weiter nie sehen. Neu
   gebaut, sobald ladeDaten() ein anderes ZA setzt (Sprachwechsel). Ohne
   den Teil (iPhone, siehe ladeDaten) immer null. */
let _zaNachId = null, _zaNachIdVon = null;
function zaWortNachId(id){
  if(!ZA || !istZa(id)) return null;
  if(_zaNachIdVon !== ZA){
    _zaNachIdVon = ZA;
    _zaNachId = new Map();
    zaLevel().forEach(c => c.words.forEach(w => { if(!_zaNachId.has(w.id)) _zaNachId.set(w.id, {w, c}); }));
  }
  return _zaNachId.get(id) || null;
}
/* Aus dem Schluessel wieder eine Aufgabe. null, wenn es den Inhalt nicht
   mehr gibt - dann fliegt der Eintrag raus. mitZa: auch ein Wort beim
   Zahnarzt, nur fuer die Sterne (sternRunde, 1.5, K1). Es kommt mit den
   Woertern seines Levels als Auswahl, wie ein faelliges Wort aus einem
   anderen Level in buildLesson(). Fehler-Topf und Kartei fragen ohne
   mitZa, dort fuehrt so ein Schluessel wie bisher zu keiner Aufgabe. */
function topfAufgabe(k, e, mitZa){
  const art = k.slice(0, 2), rest = k.slice(2);
  if(art === 'w:'){
    const f = wortNachId(rest) || (mitZa ? zaWortNachId(rest) : null);
    if(!f) return null;
    let typ = e.typ;
    if(typ === 'listen' && !canListen) typ = 'mc';
    if(typ === 'type' && !typable(f.w)) typ = 'mcrev';
    if(['mc', 'mcrev', 'type', 'listen'].indexOf(typ) < 0) typ = 'mcrev';
    return {typ, w: f.w, pool: f.c.words, rep: f.c.label};
  }
  if(art === 's:'){
    const s = SENTENCES.find(x => 's:' + x.kat + '|' + x.text === k);
    if(!s) return null;
    const c = byId(s.kat);
    return {typ:'gap', s, rep: c ? c.label : ''};
  }
  /* Ohne diesen Zweig raeumte topfAufraeumen() jeden falsch gelegten Satz
     gleich wieder weg - er fuehrte ja zu keiner Aufgabe. */
  if(art === 'k:'){
    const s = SATZBAU.find(x => 'k:' + x.kat + '|' + x.bs === k);
    if(!s) return null;
    const c = byId(s.kat);
    return {typ:'kacheln', s, rep: c ? c.label : ''};
  }
  if(art === 'g:'){
    const teile = rest.split('|');
    const g = ((GRAMMAR[teile[0]] || {}).uebungen || [])[Number(teile[1])];
    if(!g) return null;
    const c = byId(teile[0]);
    return {typ:'gram', g, rep: c ? c.label : ''};
  }
  return null;
}
/* Umbenannte Woerter im Fehler-Topf auf ihre neue Kennung ziehen, nach
   derselben Regel wie sternUmschreiben(): UMBENANNT, sonst das bosnische
   Wort, wenn genau ein Wort es traegt. Anders als dort faellt hier nichts
   weg - was zu keiner Aufgabe mehr fuehrt, raeumt wie bisher
   topfAufraeumen() ab. Treffen alter und neuer Eintrag zusammen, gilt der
   juengere Fehler: topfMerken() setzt bei jedem Fehler neu auf n = 0.
   Ueber eine Map und Object.fromEntries wie in standUebernehmen(), damit
   ein Schluessel "__proto__" aus einer Sicherung nichts verbiegt.
   Gibt zurueck, ob sich etwas geaendert hat. 22.10.2026. */
function topfUmschreiben(nachWort){
  if(!CATEGORIES.length) return false;
  const neu = new Map();
  let geaendert = false;
  Object.keys(topf).forEach(k => {
    let ziel = k;
    if(k.slice(0, 2) === 'w:' && !wortNachId(k.slice(2))){
      const id = k.slice(2);
      const kand = (UMBENANNT[id] && wortNachId(UMBENANNT[id])) ? [UMBENANNT[id]]
                 : ((nachWort && nachWort.get(id.slice(id.lastIndexOf(':') + 1))) || []);
      if(kand.length === 1){ ziel = 'w:' + kand[0]; geaendert = true; }
    }
    else if(satzUmbenannt(k)){ ziel = SAETZE_UMBENANNT[k]; geaendert = true; }   // 25.10.2026
    const e = topf[k], da = neu.get(ziel);
    neu.set(ziel, (da && (da.z || 0) >= (e.z || 0)) ? da : e);
  });
  if(geaendert) topf = Object.fromEntries(neu);
  return geaendert;
}
function topfAufraeumen(){
  if(!CATEGORIES.length) return;
  let weg = false;
  Object.keys(topf).forEach(k => { if(!topfAufgabe(k, topf[k])){ delete topf[k]; weg = true; } });
  if(weg) saveProgress();
}
const topfAnzahl = () => Object.keys(topf).length;
/* Die aeltesten zuerst - was einmal richtig war, steht damit bald wieder
   an, und frisch Falsches bekommt etwas Abstand.
   Steht derselbe Satz als Luecke (s:) und als Kacheln (k:) im Topf, kommt
   in eine Runde nur die Luecke - wie in buildLesson(), sonst verraet die
   eine Aufgabe die andere. Die Kacheln bleiben im Topf und kommen in einer
   spaeteren Runde. Review vom 14.10.2026. */
function topfRunde(){
  return rundeAus(Object.keys(topf).map(k => ({k, e: topf[k]}))
    .sort((a, b) => (a.e.z || 0) - (b.e.z || 0))
    .map(x => topfAufgabe(x.k, x.e)).filter(Boolean));
}
/* Aus einer schon sortierten Liste von Aufgaben eine Runde: die ersten
   TOPF_RUNDE, ohne Luecke und Kacheln desselben Satzes, gemischt. Seit
   19.10.2026 ein eigenes Stueck, weil die Markiert-Runde (sternRunde)
   dieselbe Regel braucht. */
function rundeAus(liste){
  const runde = [], belegt = new Set();
  const doppelt = a => a.typ === 'kacheln' && [a.s.bs, ...(a.s.auch || [])].some(x => belegt.has(kachelNorm(x)));
  for(const a of liste){
    if(runde.length >= TOPF_RUNDE) break;
    if(a.typ === 'gap'){
      lueckeFertig(a.s).forEach(x => belegt.add(x));
      // Lag die Kachel-Fassung schon in der Runde (sie war aelter), muss sie raus.
      for(let i = runde.length - 1; i >= 0; i--) if(doppelt(runde[i])) runde.splice(i, 1);
    } else if(doppelt(a)) continue;
    runde.push(a);
  }
  return shuffle(runde);
}
/* Der Reiter Wiederholen entscheidet beim Zeichnen zwischen "Runde
   starten" und "keine Leben". Wachsen Leben nach, waehrend er offen ist,
   zeichnet nur das hier ihn neu - der Takt alle 30 Sekunden und die
   Rueckkehr aus dem Hintergrund rufen es auf. */
function topfNachziehen(){
  /* Nur den Kasten und den Weitermachen-Knopf neu zeichnen, nicht die
     ganze Startseite: showHome() springt an den Seitenanfang, und dieser
     Aufruf kommt nicht vom Nutzer. */
  /* Der Kasten "Markiert" (19.10.2026) hat denselben Knopf und dieselbe
     Sperre ohne Leben, ebenso "Heute faellig" (29.10.2026). */
  faelligNachziehen();   // der Kartei-Tag um 4 Uhr, fuer den roten Zaehler (O10)
  if(sichtbar('pfad') && homeMode === 'topf' &&
     ((topfAnzahl() && (livesNow() > 0) !== !!$('topfLos')) ||
      (sternAnzahl() && (livesNow() > 0) !== !!$('sternLos')) ||
      (karteiHeute().length && (livesNow() > 0) !== !!$('karteiLos')))){ renderHero(); showTopf(); }
}
/* Wie showLevelHome() die Lektion wegraeumen. Ohne das blieb #lesson
   sichtbar geschaltet und Lx halb durchgelaufen stehen: lektionDarfWeg()
   hielt die abgebrochene Runde weiter fuer laufend, und Laden, Muenzen und
   Zahnrad fragten auf der Startseite "Lektion abbrechen?". Gefunden in der
   Gegenpruefung am 01.10.2026. */
function topfSeite(){
  homeMode = 'topf';
  $('lesson').style.display = 'none';
  $('lBody').innerHTML = '';
  $('zmajLesson').innerHTML = '';   // wie showLevelHome (19.10.2026)
  showHome();
}
/* Nach dem Ende einer Lektion oder Runde: wohin zurueck. */
function lektionVerlassen(){ if(Lx && Lx.topf) topfSeite(); else showLevelHome(); }
/* Der Reiter Wiederholen: der Kasten fuer Fehler, darunter seit 19.10.2026
   der Kasten "Markiert" (sternKasten). "Heute faellig" (karteiKasten) kam
   am 29.10.2026 als dritter dazu und steht seit dem 20.11.2026 ganz oben
   (O10, Ajdin: "ja mach die heute fällig ganz nach oben"). Die Kaesten
   selbst bauen sich wie vorher; nur der Hinweis ohne Leben steht jetzt
   zuerst bei "Heute faellig", siehe karteiKasten.
   Seit 2.0 (Ajdin 15.12.2026: "die 3 jetzigen etwas kleiner machen", am
   18.12.2026 Fassung B aus Release/Design_1.6/meine_woerter) sind die drei
   Kaesten drei kleine Kacheln nebeneinander, in derselben Reihenfolge.
   Darunter steht einmal der Hinweis ohne Leben (lebenKasten) und die Karte
   "Meine Woerter" (meineWoerter). */
function showTopf(){
  karteiKasten();
  topfKasten();
  sternKasten();
  lebenKasten();
  meineWoerter();
}
/* Eine Kachel (2.0): Bild, Zahl, kurzer Name, und die ganze Kachel ist der
   Knopf. Die langen Erklaerungen der alten Kaesten (.desc) stehen nicht
   mehr da, die Seite soll kurz bleiben. Mit etwas darin und mit Leben
   startet sie die Runde und heisst wie der alte Knopf karteiLos, topfLos
   oder sternLos - topfNachziehen() fragt nach diesen Kennungen. Sonst sagt
   sie beim Antippen kurz, warum nichts kommt: leer den Satz von frueher
   (leer), ohne Leben den Hinweis, der darunter im lebenKasten steht.
   Vorgelesen wird alles in einem: "Heute fällig: 12 Wörter warten". */
function kachelZeigen(box, n, name, wort, losId, start, leer){
  const los = n > 0 && livesNow() > 0;
  box.innerHTML = '<button type="button" class="kachel"' + (los ? ' id="' + losId + '"' : '') +
    ' aria-label="' + esc(name + ': ' + n + ' ' + wort) + '"><span class="kachelbild" aria-hidden="true"></span>' +
    '<span class="topfzahl" aria-hidden="true">' + n + '</span><span class="topfwort" aria-hidden="true">' + esc(name) + '</span></button>';
  box.firstChild.addEventListener('click', los ? () => start()
    : n ? () => kurzMeldung(t('level.keine_leben', {zeit: fmtMin(nextLifeIn())})) : () => leer());
}
/* Die Kachel "Fehler" (bis 2.0 der Kasten "Wiederholen"). */
function topfKasten(){
  const box = $('topfBox');
  if(!box) return;
  topfAufraeumen();
  const n = topfAnzahl();
  kachelZeigen(box, n, t('topf.kachel'), tp('topf.anzahl', n), 'topfLos', startTopf, () => kurzMeldung(t('topf.leer')));
}
/* Ohne Leben dieselben zwei Wege wie in der Levelansicht (Video,
   Muenzen). Bis 1.5 stand der Hinweis in einem der drei Kaesten, nie in
   mehreren (Pruefung vom 29.10.2026: sonst derselbe lange Text bis zu
   dreimal), seit dem 20.11.2026 zuerst bei "Heute faellig" (O10). Seit
   2.0 steht er einmal ueber die ganze Breite unter den Kacheln, sobald eine
   von ihnen etwas hat. Die Kennungen karteiAd, karteiCoin und karteiVoll
   bleiben: zeigeWerbung() zeichnet nach dem Video ueber karteiAd den
   Reiter neu. */
function lebenKasten(){
  const box = $('lebenBox');
  if(!box) return;
  if(livesNow() > 0 || !(karteiHeute().length || topfAnzahl() || sternAnzahl())){
    box.hidden = true;
    box.innerHTML = '';
    return;
  }
  const herz = VERBRAUCH.find(w => w.id === 'herz');
  const perVideo = werbungErlaubt(true);
  const perMuenzen = muenzen() >= herz.preis && herz.geht();
  box.innerHTML = '<div class="note">' + esc(t('level.keine_leben', {zeit: fmtMin(nextLifeIn())})) + '</div>' +
    ((perVideo || perMuenzen) ?
      '<div class="row schmal">' +
        (perVideo ? '<button class="btn ghost" id="karteiAd"></button>' : '') +
        (perMuenzen ? '<button class="btn ghost" id="karteiCoin"></button>' : '') +
      '</div>' : '') +
    vollZeileLeben('karteiVoll');
  box.hidden = false;
  if($('karteiAd')){ $('karteiAd').innerHTML = mitSymbol('herz', esc(t('werbung.leben_holen'))); $('karteiAd').addEventListener('click', werbungFuerLeben); }
  if($('karteiCoin')){
    $('karteiCoin').innerHTML = t('lektion.leben_muenzen', symbolTexte({n: herz.preis}));
    $('karteiCoin').addEventListener('click', ()=>{ kaufe('herz'); renderLives(); showTopf(); });
  }
  vollZeileHorchen('karteiVoll');
}
/* Ohne Argumente: beide haengen auch direkt als Klick-Horcher und als
   onclick des Weitermachen-Knopfs, und der Klick kaeme sonst als Quelle an. */
function startTopf(){ rundeStarten('topf'); }
function startStern(){ rundeStarten('stern'); }
/* quelle: 'topf' (Fehler), 'stern' (Markiert, seit 19.10.2026) oder
   'kartei' (Heute faellig, seit 29.10.2026). Alle Runden laufen gleich -
   Leben, Serie, Tagesaufgaben, Muenzen -, Lx.topf bleibt fuer alle
   gesetzt, Lx.quelle sagt, woher die Aufgaben kommen. */
function rundeStarten(quelle){
  if(anmeldungSperre()) return;
  const aufgaben = (livesNow() > 0) ? (quelle === 'stern' ? sternRunde() : (quelle === 'kartei' ? karteiRunde() : topfRunde())) : [];
  if(!aufgaben.length){ topfSeite(); return; }
  interstitialVorladen();   // eine Runde zaehlt wie eine Lektion, also auch hier
  showView('levelView');
  setzeZurueck(t('btn.zurueck'), topfSeite);
  $('tag').textContent = t(quelle === 'stern' ? 'stern.titel' : (quelle === 'kartei' ? 'kartei.titel' : 'topf.titel'));
  stilleBitte();
  $('levelHome').style.display = 'none'; $('test').style.display = 'none'; $('lesson').style.display = 'block';
  nurHerz(true);
  $('tBody').innerHTML = '';   // siehe showLevelHome: gleiche ids in beiden Feldern
  $('zmajTest').innerHTML = '';   // siehe startLesson
  uhrNeu();
  const zl = $('zmajLesson'); zl.style.display = 'block'; $('lHerz').style.display = ''; zl.innerHTML = zmaj('happy'); setMood(zl, 'happy');
  abbrechenZeigen('lQuit', true);   // das Ergebnis davor blendet ihn aus (S18)
  Lx = {queue: aufgaben, i:0, results:[], right:0, total: aufgaben.length, skipped:0, skipNachFehler:0,
        newWords: new Set(), retried: new Set(), topf: true, quelle: quelle};
  showLessonTask();
  window.scrollTo({top:0, behavior:'smooth'});
}
/* Das Ende einer Runde. Wie lessonEnd(), nur ohne Level: kein Fortschritt
   im Level, kein Test, der frei wird. Dafuer steht da, was noch uebrig ist -
   nach der Markiert-Runde, wie viele markiert sind. "Alles wiederholt"
   gibt es dort nicht: Sterne bleiben, bis man sie wegnimmt. Nach der
   Runde "Heute faellig" (29.10.2026), wie viele heute noch faellig sind. */
function topfEnde(){
  const mitStern = Lx.quelle === 'stern', mitKartei = Lx.quelle === 'kartei';
  stilleBitte(); uhrAus();
  const scored = Lx.results.filter(r => r !== 'intro' && r !== 'skip').length;
  zaehle('lek');
  if(Lx.right === scored && scored > 0 && ohneUebersprungen()) zaehle('per');
  const newDay = markToday();
  const erfolgLob = erfolgZeile();   // Erfolge (13.11.2026): hakt ab, also vor dem Speichern
  saveProgress(); sound('done');
  cloudNachLernen();   // 17.11.2026, siehe dort
  const questLob = questZeilen();
  if(questLob) setTimeout(()=>sound('quest'), 850);
  const rest = mitStern ? sternAnzahl() : (mitKartei ? karteiHeute().length : topfAnzahl());
  $('lBar').innerHTML = ''; $('zmajLesson').style.display = 'none'; $('zmajLesson').innerHTML = ''; $('lHerz').style.display = 'none';   // kleiner Drache abgebaut, nicht nur versteckt - siehe showLevelHome (19.10.2026)
  abbrechenZeigen('lQuit', false);   // S18, siehe abbrechenZeigen
  $('lBody').innerHTML =
    '<div class="ergebnis-titel">' + mitKonfetti(t('topf.fertig')) + '</div><div class="celebrate"><div class="zmaj cheer">' + zmaj('cheer') + '</div></div>' +
    (Lx.right === scored && scored > 0 ? '<div class="ergebnis-lob">' + esc(t('lektion.fehlerfrei')) + '</div>' : '') +   // wie lessonEnd (13.12.2026)
    '<div class="result-big" data-label="' + esc(t('stat.richtig')) + '">' + Lx.right + ' / ' + scored + '</div>' +
    '<div class="stats"><div class="stat st-neu"><b>' + rest + '</b>' + esc(tp(mitStern ? 'stern.rest' : (mitKartei ? 'kartei.rest' : 'topf.rest'), rest)) + '</div>' +
      '<div class="stat st-serie"><b>' + flammeHtml() + ' ' + streak() + '</b>' + tp('stat.tage_folge', streak()) + '</div>' +
      '<div class="stat st-leben"><b>' + herzSymbol() + ' ' + (unlimited() ? '∞' : livesNow()) + '</b>' + t('stat.leben') + '</div></div>' +
    (rest === 0 && !mitStern ? '<div class="feedback ok">' + esc(t(mitKartei ? 'kartei.alles' : 'topf.alles')) + '</div>' : '') +
    (newDay ? '<div class="feedback ok">' + t('lektion.heute_geuebt') + '</div>' : '') +
    questLob + erfolgLob +
    '<div class="row"><button class="btn ghost" id="lHome"></button>' +
      (rest ? '<button class="btn know" id="lMore"></button>' : '') + '</div>';
  $('lHome').textContent = t('topf.zurueck');
  $('lHome').addEventListener('click', topfSeite);
  if($('lMore')){ $('lMore').textContent = t('topf.noch'); $('lMore').addEventListener('click', mitStern ? startStern : (mitKartei ? startKartei : startTopf)); }
  werbungZaehler++;
  werbungNachDemErgebnis('lesson', ()=> Lx);
}

/* =================== STERN ===================
   Aufgaben selbst zum Wiederholen markieren - festgelegt von Ajdin am
   19.10.2026. Anders als der Fehler-Topf entscheidet hier der Lernende:
   ein Stern bleibt, bis er ihn wieder wegnimmt, auch nach richtigen
   Antworten.
     - Markierbar ist jede Aufgabe mit einer Kennung aus sternSchluessel():
       Woerter (w:), Luecken (s:), Kacheln (k:) und Grammatik (g:). Ein
       Stern je Wort, egal in welcher Aufgabenart markiert. Keine Level.
       Seit 1.5 (K1) auch die Woerter beim Zahnarzt, im selben Topf und in
       derselben Runde - aber nur, solange der Teil an ist (sternSichtbar).
     - Der Knopf (Variante 1 "Ring" aus dem Entwurf, CSS bei .kastenkopf
       .stern) steht in der Kopfzeile der Lernkarte, rechts neben den
       Fortschrittspunkten, auf einer Linie mit dem Herz - seit dem
       26.10.2026 spaet, Ajdin: "nimm A". Vorher am selben Tag neben dem
       Drachen ("im moment steht es so mitten im nirgendwo"), bis dahin
       unten rechts in der Leiste, gegenueber von "Lektion abbrechen" bzw.
       "Test abbrechen" ("weil er zu schlecht sichtbar war").
       Er steht in der Lektion, in beiden Wiederhol-Runden und im
       Level-Test - nicht in der Einstufung, nicht auf dem Ergebnis und
       nicht auf dem Schirm ohne Leben.
     - stern[kennung] = {z: wann markiert, r: wann zuletzt in der
       Markiert-Runde geuebt, 0 = nie}. Hoechstens STERN_MAX; ist es voll,
       wird nichts still geloescht - der Stern geht nicht an, und eine
       kurze Meldung sagt warum.
     - Die Runde: bis zu TOPF_RUNDE, die am laengsten nicht geuebten
       zuerst (nie geuebte vor allen), sonst die zuerst markierten,
       gemischt. Woerter bekommen ihre Aufgabenart reihum wie in
       buildLesson(), Saetze und Grammatik bleiben, was sie sind. Nach
       jeder Antwort ist die Aufgabe "jetzt geuebt"; der Stern bleibt auch
       bei richtiger Antwort. Falsch kostet ein Leben, kommt am Ende noch
       einmal und landet im Fehler-Topf - wie in jeder Lektion.
     - Der grosse Weitermachen-Knopf oben bleibt, wie er war: er startet
       nie die Markiert-Runde, nur der Knopf im Kasten "Markiert". */
/* Sterne beim Zahnarzt zaehlen und kommen dran, solange der Teil an ist
   (zaAn). Ist er aus - ausgeblendet, oder auf dem iPhone, wo es ihn nicht
   gibt -, bleiben sie still im Stand: nicht gezaehlt und nicht in der
   Runde, aber auch nicht geloescht (sternUmschreiben). So gehen sie
   unveraendert ins Konto zurueck und sind auf Android nach dem naechsten
   Abgleich noch da, wie Schalter und Lernstand des Teils (ladeDaten).
   Die Obergrenze STERN_MAX zaehlt alle, auch die stillen: so viele haelt
   sternPruefen() hoechstens. */
const sternSichtbar = k => !istZaStern(k) || zaAn();
const sternAnzahl = () => Object.keys(stern).filter(sternSichtbar).length;
const STERN_ART = /^[wskg]:./;
/* Ein Stand von aussen - Geraetespeicher oder Sicherungsdatei - wird nur
   so uebernommen: Kennung ein Text mit gueltigem Anfang und hoechstens 200
   Zeichen, z und r endliche Zahlen ab 0 (r darf fehlen), hoechstens
   STERN_MAX Eintraege, bei mehr die zuletzt markierten. Kein Zeitpunkt
   nach jetzt - wie bei den Lerntagen -, sonst stuende ein Eintrag fuer
   immer hinten in der Runde; er wird auf jetzt gesetzt, nicht verworfen,
   denn eine falsch gestellte Uhr macht den Stern nicht kaputt. */
function sternPruefen(roh){
  if(!roh || typeof roh !== 'object' || Array.isArray(roh)) return {};
  const jetzt = Date.now();
  const zahl = x => (typeof x === 'number' && isFinite(x) && x >= 0) ? Math.min(x, jetzt) : null;
  const liste = [];
  Object.keys(roh).forEach(k => {
    const e = roh[k];
    if(k.length > 200 || !STERN_ART.test(k)) return;
    if(!e || typeof e !== 'object' || Array.isArray(e)) return;
    const z = zahl(e.z), r = e.r === undefined ? 0 : zahl(e.r);
    if(z === null || r === null) return;
    liste.push([k, {z, r}]);
  });
  if(liste.length > STERN_MAX) liste.sort((a, b) => b[1].z - a[1].z);
  return Object.fromEntries(liste.slice(0, STERN_MAX));
}
/* ---- ENTFERNT (2.2, 24.12.2026) ----
   Mit zwei Geraeten kam jeder weggenommene Stern und jeder geloeste Fehler
   zurueck: Das andere Geraet hatte ihn noch, und beim Zusammenfuehren gilt
   die Vereinigung. Darum merkt sich der Stand, wann etwas wegging:
     entfernt = {stern: {Schluessel: Zeitpunkt}, topf: {Schluessel: Zeitpunkt}}
   standZusammenfuehren() laesst weg, was nicht neuer ist. Wer danach wieder
   markiert oder den Fehler wieder macht, hat den neueren Zeitpunkt, und der
   gewinnt. Gelerntes haengt nicht daran, nur diese beiden Listen.
   Gemerkt wird nur, was der Lernende selbst wegnimmt - nicht, was
   topfAufraeumen() oder die Obergrenzen wegwerfen. Je Liste die neuesten
   ENTFERNT_MAX; faellt etwas heraus, gilt dort wieder das alte Verhalten.
   Ein Zeitpunkt weit in der Zukunft kommt von einer falschen Uhr und gilt
   nicht: Auf jetzt gekuerzt, naehme er auch weg, was eben markiert wurde. */
function entferntMerken(art, k, z){
  entfernt[art][k] = Math.max(Date.now(), z || 0);   // nie vor dem Markieren, auch bei zurueckgestellter Uhr
  entfernt = entferntPruefen(entfernt);
}
function entferntPruefen(roh){
  const objekt = x => (x && typeof x === 'object' && !Array.isArray(x)) ? x : {};
  const jetzt = Date.now();
  roh = objekt(roh);
  const liste = x => Object.fromEntries(Object.entries(objekt(x))
    .filter(([k, z]) => k.length <= 200 && STERN_ART.test(k) && typeof z === 'number' && isFinite(z) && z > 0 && z < jetzt + 864e5)
    .map(([k, z]) => [k, Math.min(z, jetzt)])
    .sort((p, q) => (q[1] - p[1]) || (p[0] < q[0] ? -1 : 1)).slice(0, ENTFERNT_MAX));
  return {stern: liste(roh.stern), topf: liste(roh.topf)};
}
/* Umbenanntes auch hier unter dem neuen Schluessel, sonst kaeme der Stern vom
   anderen Geraet zurueck. Nur die festen Listen, kein Raten ueber das Wort. */
function entferntUmschreiben(){
  if(!CATEGORIES.length) return false;
  let geaendert = false;
  ['stern', 'topf'].forEach(art => Object.keys(entfernt[art]).forEach(k => {
    const id = k.slice(2);
    const ziel = k.slice(0, 2) === 'w:' ? (!wortNachId(id) && UMBENANNT[id] && wortNachId(UMBENANNT[id]) ? 'w:' + UMBENANNT[id] : '')
                                        : (satzUmbenannt(k) ? SAETZE_UMBENANNT[k] : '');
    if(!ziel) return;
    entfernt[art][ziel] = Math.max(entfernt[art][k], entfernt[art][ziel] || 0);
    delete entfernt[art][k];
    geaendert = true;
  }));
  return geaendert;
}
/* Beide Seiten, je Schluessel der spaetere Zeitpunkt. */
function entferntVereint(x, y){
  const mischen = (p, q) => {
    const m = {...p};
    Object.keys(q).forEach(k => { m[k] = Math.max(q[k], Object.prototype.hasOwnProperty.call(m, k) ? m[k] : 0); });
    return m;
  };
  return {stern: mischen(x.stern, y.stern), topf: mischen(x.topf, y.topf)};
}
/* Beim Laden und Einlesen, aus altenFortschrittUmschreiben(): umbenannte
   Woerter auf ihre neue Kennung ziehen (UMBENANNT, sonst ueber das
   bosnische Wort, wenn es genau ein Wort damit gibt - bei "sto" fuer
   hundert und Tisch waere ein Stern auf beiden falsch). Was danach zu
   keiner Aufgabe mehr fuehrt, faellt still weg, wie in topfAufraeumen().
   Gibt zurueck, ob sich etwas geaendert hat. */
function sternUmschreiben(nachWort){
  if(!CATEGORIES.length) return false;
  const neu = {};
  let geaendert = false;
  Object.keys(stern).forEach(k => {
    /* Beim Zahnarzt (1.5, K1): nie auf ein Wort des Lernpfads umschreiben,
       wie bei known (altenFortschrittUmschreiben) - zubar steht in beiden.
       Weg nur, wenn der Teil geladen ist und das Wort darin fehlt. Ohne den
       Teil (iPhone) bleibt der Stern liegen, wie er ist. */
    if(istZaStern(k)){
      if(ZA && !zaWortNachId(k.slice(2))) geaendert = true;
      else neu[k] = stern[k];
      return;
    }
    let ziel = k;
    if(k.slice(0, 2) === 'w:' && !wortNachId(k.slice(2))){
      const id = k.slice(2);
      const kand = (UMBENANNT[id] && wortNachId(UMBENANNT[id])) ? [UMBENANNT[id]]
                 : ((nachWort && nachWort.get(id.slice(id.lastIndexOf(':') + 1))) || []);
      ziel = kand.length === 1 ? 'w:' + kand[0] : '';
    }
    else if(satzUmbenannt(k)) ziel = SAETZE_UMBENANNT[k];   // umbenannte Saetze, 25.10.2026
    if(!ziel || !topfAufgabe(ziel, {typ: 'mc'})){ geaendert = true; return; }
    if(ziel !== k) geaendert = true;
    const e = stern[k], da = neu[ziel];
    neu[ziel] = da ? {z: Math.min(da.z, e.z), r: Math.max(da.r, e.r)} : e;
  });
  if(geaendert) stern = neu;
  return geaendert;
}
/* Der Stern selbst, genau wie im Entwurf: ein regelmaessiger, verrundeter
   Fuenfzack, die viewBox um seinen Flaechenschwerpunkt. Leer ein Umriss
   (Strich 1,9), markiert gold gefuellt (Strich 1,25, Verlauf #sternGold
   unten im Dokument). px: 24 im Knopf (bis 26.10.2026 28), 22 vor dem Titel des Kastens,
   17 im Satz. bild: der Stern im Satz wird vorgelesen ("... auf Stern."),
   die anderen sind Schmuck neben einem Namen. */
const STERN_PFAD = 'M1.41 -9.701L3.403 -5.23A0.643 0.643 0 0 0 3.923 -4.853L8.791 -4.339A1.544 1.544 0 0 1 9.662 -1.657L6.026 1.62A0.643 0.643 0 0 0 5.827 2.231L6.843 7.02A1.544 1.544 0 0 1 4.561 8.677L0.321 6.232A0.643 0.643 0 0 0 -0.321 6.232L-4.561 8.677A1.544 1.544 0 0 1 -6.843 7.02L-5.827 2.231A0.643 0.643 0 0 0 -6.026 1.62L-9.662 -1.657A1.544 1.544 0 0 1 -8.791 -4.339L-3.923 -4.853A0.643 0.643 0 0 0 -3.403 -5.23L-1.41 -9.701A1.544 1.544 0 0 1 1.41 -9.701Z';
function sternSvg(an, px, bild){
  return '<svg class="sternsym' + (an ? ' an' : '') + '" viewBox="-12 -12 24 24" width="' + px + '" height="' + px + '" ' +
    (bild ? 'role="img" aria-label="' + esc(t('stern.symbol')) + '"' : 'aria-hidden="true"') +
    ' focusable="false"><path style="stroke-width:' + (an ? '1.25' : '1.9') + '" d="' + STERN_PFAD + '"/></svg>';
}
/* Den Knopf in der Kopfzeile auf diese Aufgabe stellen. Ohne Aufgabe
   oder ohne Kennung verschwindet er (hidden; sein Platz bleibt, siehe CSS
   bei .kastenkopf .stern). Der Name kommt jedes Mal neu, damit er nach
   einem Sprachwechsel stimmt. */
function sternKnopf(id, task){
  const b = $(id);
  if(!b) return;
  const k = task ? sternSchluessel(task) : '';
  b.dataset.k = k;
  b.hidden = !k;
  b.classList.remove('pop');
  if(!k) return;
  b.setAttribute('aria-label', t('stern.knopf'));
  sternZeigen(b, !!stern[k]);
}
function sternZeigen(b, an){
  b.setAttribute('aria-pressed', an ? 'true' : 'false');
  b.innerHTML = sternSvg(an, 24);
}
function sternUmschalten(e){
  const b = e.currentTarget, k = b.dataset.k;
  if(!k || b.hidden) return;
  if(stern[k]){
    const z = stern[k].z;
    delete stern[k];
    entferntMerken('stern', k, z);
    sternZeigen(b, false);
    ansagen(esc(t('stern.weg')));
  } else {
    if(Object.keys(stern).length >= STERN_MAX){ kurzMeldung(t('stern.voll', {n: STERN_MAX})); return; }   // alle, siehe sternSichtbar
    stern[k] = {z: Date.now(), r: 0};
    delete entfernt.stern[k];
    sternZeigen(b, true);
    ansagen(esc(t('stern.titel')));
  }
  /* Kurz aufploppen - nur mit Bewegung (Schalter "Animationen" und
     Geraeteeinstellung, wie beim Legen der Kacheln). Ohne Bewegung kaeme
     kein animationend, und .pop bliebe stehen. */
  if(!kachelnRuhig()){ b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop'); }
  buzz(12);
  saveProgress();
}
['lStern', 'tStern'].forEach(id => {
  $(id).addEventListener('click', sternUmschalten);
  $(id).addEventListener('animationend', e => e.currentTarget.classList.remove('pop'));
});
/* Nach jeder beantworteten Aufgabe der Markiert-Runde: jetzt geuebt. Nur,
   solange sie noch markiert ist - wer den Stern unterwegs wegnimmt, will
   sie nicht mehr sehen. */
function sternGeuebt(task){
  const e = stern[sternSchluessel(task)];
  if(e) e.r = Date.now();
}
function sternRunde(){
  const runde = rundeAus(Object.keys(stern).filter(sternSichtbar).map(k => ({k, e: stern[k]}))
    .sort((a, b) => (a.e.r - b.e.r) || (a.e.z - b.e.z))
    .map(x => topfAufgabe(x.k, {typ: 'mc'}, true)).filter(Boolean));
  /* Wie in buildLesson(), nur ohne Sprechen: das laesst sich ueberspringen,
     und dann zaehlte es nicht als geuebt. Schreiben nur bei tippbaren
     Woertern (artenReihum), Hoeren nur, wenn das Geraet vorlesen kann. */
  const types = ['mc', 'mcrev', 'type']; if(canListen) types.push('listen');
  const pick = artenReihum(types);
  runde.forEach(a => { if(a.w) a.typ = pick(a.w); });
  return runde;
}
/* Der Kasten "Markiert" im Reiter Wiederholen, gebaut genau wie der Kasten
   darueber (topfKasten): dieselben Klassen, dieselbe Zahl, derselbe Knopf.
   Neu ist nur der Stern vor dem Titel - gold, sobald etwas markiert ist.
   Ohne Leben wie der Kasten darueber: kein "Runde starten", dafuer der
   Hinweis und dieselben zwei Wege zu einem Leben.
   Seit 2.0 die dritte Kachel (kachelZeigen), der Hinweis ohne Leben steht
   im lebenKasten. Leer sagt sie beim Antippen den Satz des alten leeren
   Kastens, mit dem Stern als Bild darin (sternLeerMelden). */
function sternKasten(){
  const box = $('sternBox');
  if(!box) return;
  const n = sternAnzahl();
  kachelZeigen(box, n, t('stern.titel'), tp('stern.anzahl', n), 'sternLos', startStern, sternLeerMelden);
}
function sternLeerMelden(){
  const teile = t('stern.leer').split('{stern}');
  kurzMeldung(teile.join(t('stern.symbol')));
  /* {stern} im Text ist der Stern selbst, als Bild mit Namen */
  const el = document.querySelector('.kurznote');
  if(el && teile.length > 1) el.innerHTML = esc(teile[0]) + sternSvg(false, 17, true) + esc(teile.slice(1).join(''));
}

/* =================== LERNKARTEI ===================
   Zeitgesteuerte Wiederholung alter Woerter - festgelegt von Ajdin am
   28.10.2026: Verfahren A "feste Abstaende", die Lernkartei nach Leitner,
   spaeter vielleicht FSRS (Hintergrund in Release\Wiederholung_Vorschlag.md).
   Bis dahin kam ein gewusstes Wort nur ueber den Fehler-Topf, einen Stern
   oder zufaellig im Level-Test wieder.
     - Jedes gewusste Wort hat eine Stufe 0 bis 6 mit dem Abstand
       KARTEI_ABSTAENDE[stufe]: 1, 3, 7, 14, 30, 90, 180 Tage. Richtig: eine
       Stufe weiter, falsch: zwei zurueck, nie unter die erste. Der naechste
       Termin ist der Uebungstag plus der Abstand der neuen Stufe.
     - Gemerkt wird nur kartei = {tag, n, w}, ein eigenes Feld auf oberster
       Ebene (siehe STAND_FELDER): w[Wort-Kennung] = [stufe, faellig,
       zuletzt geuebt], die Tage als Zahl seit APP_START (karteiTag) statt
       als Datum - so klein wie moeglich, rund 40 Bytes je Wort. zuletzt ist
       0 fuer "noch nie in der Kartei geuebt" (der Umzug, siehe unten).
       tag und n: wie viele faellige Woerter an diesem Tag schon geuebt
       wurden, fuer die Tagesgrenze.
     - Jede Antwort auf ein Wort zaehlt: in der Lektion, im Level-Test und
       in allen drei Runden des Reiters Wiederholen. Nicht in der
       Einstufung, und nicht die Wiederholung einer falschen Antwort am Ende
       derselben Lektion - da stand die Loesung eben noch da (wie beim
       Fehler-Topf). Eine falsche Antwort setzt immer zwei Stufen zurueck.
       Eine richtige hebt die Stufe um eins, auch vor dem Termin - aber
       hoechstens einmal am Tag: Wurde das Wort heute schon geuebt, merkt
       sie sich nur den Uebungstag. Ajdin am 29.10.2026: "wenn man das Wort
       oefter richtig gemacht hat, dann kann man es" - an verschiedenen
       Tagen ja; dreimal am selben Tag ist Pauken und schickte das Wort an
       einem Tag auf zwei Wochen. Eine richtige Antwort holt einen Termin
       nie naeher heran (wichtig fuer die verteilten Umzugswoerter).
     - Ein Wort bekommt seinen Eintrag, sobald es gewusst ist: Stufe 0,
       morgen faellig. Gewusste Woerter ohne Eintrag - beim ersten Start mit
       v110 alle, spaeter die aus einer alten Sicherungsdatei oder von einem
       Geraet mit v109 - bekommen in karteiNachtragen() einen Termin,
       verteilt auf die naechsten Wochen, die aeltesten Level zuerst, nie
       alle am ersten Tag.
     - Hoechstens KARTEI_TAG_MAX faellige Woerter am Tag. Gezaehlt wird jede
       Antwort auf ein faelliges Wort, egal wo. Der Rest bleibt faellig und
       kommt an den naechsten Tagen. Zuerst kommt, was gemessen an seinem
       Abstand am weitesten ueber der Zeit ist (karteiHeute): ein gestern
       gelerntes Wort vor einem, das nach 90 Tagen ein paar Tage zu spaet
       dran ist.
     - Der Kartei-Tag beginnt um KARTEI_TAG_BEGINN Uhr morgens, nicht um
       Mitternacht (karteiTag).
     - Wo sie drankommen: in jeder Lektion auf bis zu KARTEI_IN_LEKTION der
       zehn Wortplaetze (buildLesson), und im Reiter Wiederholen im dritten
       Kasten "Heute faellig" mit eigener Runde (karteiKasten, karteiRunde).
       Leben, Serie, Muenzen und Tagesaufgaben wie in den anderen Runden:
       falsch kostet ein Leben, und das Wort kommt in den Fehler-Topf.
       Weitermachen bleibt, wie es ist. In der Kartei stehen nur Woerter; seit
       2.2 fragt die App sie moeglichst in einem Satz ab ("Faellige Woerter
       im Satz", weiter unten). */
const KARTEI_TAG_MAX = 30, KARTEI_IN_LEKTION = 5;
const KARTEI_LETZTE = KARTEI_ABSTAENDE.length - 1;
/* Der Umzug (karteiNachtragen): Stufe 3 - die Woerter sind schon eine Weile
   gewusst, und bis zum ersten Termin vergehen ohnehin Tage bis Wochen; eine
   richtige Antwort schickt sie damit einen Monat weg, eine falsche auf
   Stufe 1. Verteilt auf etwa KARTEI_UMZUG_TAGE Tage, aber mindestens
   KARTEI_UMZUG_MIN und hoechstens KARTEI_UMZUG_MAX je Tag. Mehr als die
   laengste Stufe weit wird nichts verteilt.
   29.10.2026, Pruefung: zuerst waren es Stufe 2 und bis zu 15 je Tag. Mit
   den Rueckkehrern nach zwei Wochen und nach einem Monat brauchte der
   Umzug allein bald mehr als KARTEI_TAG_MAX Plaetze am Tag. Mit Stufe 3
   kommt ein Umzugswort einmal weniger wieder, mit hoechstens 10 je Tag
   waechst der Rest langsamer. Tagessimulation dieses Codes, alle 1 740
   Woerter gewusst, 85 % richtig, jeden Tag bis zur Grenze geuebt: nach
   vier Monaten rund 90 faellige im Rueckstand statt rund 1 000. Der Umzug
   dauert dabei knapp sechs Monate. */
const KARTEI_UMZUG_STUFE = 3, KARTEI_UMZUG_TAGE = 28, KARTEI_UMZUG_MIN = 3, KARTEI_UMZUG_MAX = 10;
/* Der heutige Kartei-Tag als Zahl: Tage seit APP_START. Ueber den Mittag
   gerechnet wie laengsteSerie(), so stoert die Zeitumstellung nicht. Nie
   unter 0 - auch nicht bei einer Uhr, die vor APP_START steht.
   Er beginnt erst um KARTEI_TAG_BEGINN Uhr (29.10.2026, Pruefung): ab
   Mitternacht gerechnet war ein Wort, das um 23:55 gelernt wurde, um 00:05
   schon faellig, und eine richtige Antwort schickte es zehn Minuten nach
   dem Lernen auf drei Tage. Die erste Wiederholung soll aber gerade nicht
   gleich kommen. Wie "Naechster Tag beginnt um" in Anki, dort ebenfalls
   4 Uhr. Nur fuer die Kartei - Serie, Tagwerk und today() zaehlen weiter
   ab Mitternacht. */
const KARTEI_TAG_BEGINN = 4;
function karteiTag(){
  const d = new Date();
  if(d.getHours() < KARTEI_TAG_BEGINN) d.setDate(d.getDate() - 1);
  const n = Math.round((new Date(dayKey(d) + 'T12:00:00') - new Date(APP_START + 'T12:00:00')) / 86400000);
  return (isFinite(n) && n > 0) ? n : 0;
}
/* Ein Eintrag nur, wenn er wirklich da ist - w.constructor ist keiner. */
const karteiEintrag = (w, id) => Object.prototype.hasOwnProperty.call(w, id) ? w[id] : null;
/* Eine Kartei von aussen - Geraetespeicher, Sicherungsdatei, Cloud - wird
   nur so uebernommen: Kennung ein Text mit hoechstens 200 Zeichen und nie
   "__proto__", je Wort drei ganze Zahlen ab 0 (mehr wird nicht behalten,
   siehe STAND_FELDER), die Stufe hoechstens KARTEI_LETZTE. streng fuer
   alles, was von aussen kommt (sicherungPlausibel, karteiMischen): kein
   Uebungstag und kein Zaehlertag nach heute, kein Termin weiter weg als
   die laengste Stufe - sonst kaeme ein Wort nie wieder dran oder gewaenne
   jeden Abgleich. Im eigenen Geraetespeicher nicht: springt die Uhr zurueck,
   etwa nach leerem Akku, ginge sonst die Kartei verloren (wie die Lerntage
   in standUebernehmen). Kaputtes faellt still heraus. */
function karteiPruefen(roh, streng){
  const objekt = x => (x && typeof x === 'object' && !Array.isArray(x)) ? x : null;
  const ganz = x => (typeof x === 'number' && isFinite(x) && x >= 0) ? Math.floor(x) : null;
  const k = objekt(roh) || {}, rw = objekt(k.w) || {}, heute = karteiTag();
  const w = [];
  Object.keys(rw).forEach(id => {
    const e = rw[id];
    if(id.length > 200 || id === '__proto__' || !Array.isArray(e) || e.length < 3) return;
    let [s, f, l] = e.slice(0, 3).map(ganz);
    if(s === null || f === null || l === null) return;
    s = Math.min(s, KARTEI_LETZTE);
    if(streng){ l = Math.min(l, heute); f = Math.min(f, heute + KARTEI_ABSTAENDE[KARTEI_LETZTE]); }
    w.push([id, [s, f, l]]);
  });
  let tag = ganz(k.tag), n = ganz(k.n);
  if(tag === null || n === null || (streng && tag > heute)){ tag = 0; n = 0; }
  return {tag, n, w: Object.fromEntries(w)};
}
/* Zwei Karteien zusammenfuehren, fuer standZusammenfuehren(): je Wort, was
   zuletzt geuebt wurde, am selben Tag der fruehere Termin, dann die
   kleinere Stufe. Kommutativ und idempotent wie der Rest dort. */
function karteiMischen(a, b){
  const x = karteiPruefen(a, true), y = karteiPruefen(b, true);
  const ids = [...new Set(Object.keys(x.w).concat(Object.keys(y.w)))].sort();
  const w = Object.fromEntries(ids.map(id => {
    const p = karteiEintrag(x.w, id), q = karteiEintrag(y.w, id);
    if(!p || !q) return [id, p || q];
    if(p[2] !== q[2]) return [id, p[2] > q[2] ? p : q];
    if(p[1] !== q[1]) return [id, p[1] < q[1] ? p : q];
    return [id, p[0] <= q[0] ? p : q];
  }));
  const z = x.tag !== y.tag ? (x.tag > y.tag ? x : y) : (x.n >= y.n ? x : y);
  return {tag: z.tag, n: z.n, w};
}
/* Nach jeder beantworteten Wortaufgabe (Lektion, Runden, Level-Test), mit
   dem Ergebnis. Freie Saetze und Grammatik haben kein task.w und zaehlen
   nicht. Ein Satz fuer ein faelliges Wort traegt es als task.w (24.12.2026). */
function karteiAntwort(task, ok){
  const w = task && task.w;
  if(!w || typeof w.id !== 'string' || !known.has(w.id) || !wortNachId(w.id)) return;
  const heute = karteiTag(), e = karteiEintrag(kartei.w, w.id);
  /* Gerade gewusst - auch ueber die Wiederholung am Ende der Lektion,
     wenn die erste Antwort falsch war. */
  if(!e){ kartei.w[w.id] = [0, heute + KARTEI_ABSTAENDE[0], heute]; return; }
  if(task.retry) return;
  const faellig = e[1] <= heute;
  if(faellig){
    if(kartei.tag !== heute){ kartei.tag = heute; kartei.n = 0; }
    kartei.n++;
  }
  if(ok && !faellig && e[2] >= heute){ kartei.w[w.id] = [e[0], e[1], heute]; return; }
  const s = ok ? Math.min(e[0] + 1, KARTEI_LETZTE) : Math.max(e[0] - 2, 0);
  const termin = heute + KARTEI_ABSTAENDE[s];
  kartei.w[w.id] = [s, ok ? Math.max(termin, e[1]) : termin, heute];
}
/* Umbenannte Woerter auf ihre neue Kennung ziehen, nach derselben Regel
   wie topfUmschreiben(): UMBENANNT, sonst das bosnische Wort, wenn genau
   ein Wort es traegt. Treffen alter und neuer Eintrag zusammen, gilt der
   zuletzt geuebte. Was keine neue Kennung findet, bleibt stehen und faellt
   in karteiNachtragen() weg. Gibt zurueck, ob sich etwas geaendert hat. */
function karteiUmschreiben(nachWort){
  if(!CATEGORIES.length) return false;
  const neu = new Map();
  let geaendert = false;
  Object.keys(kartei.w).forEach(id => {
    let ziel = id;
    if(!wortNachId(id)){
      const kand = (UMBENANNT[id] && wortNachId(UMBENANNT[id])) ? [UMBENANNT[id]]
                 : ((nachWort && nachWort.get(id.slice(id.lastIndexOf(':') + 1))) || []);
      if(kand.length === 1){ ziel = kand[0]; geaendert = true; }
    }
    const e = kartei.w[id], da = neu.get(ziel);
    neu.set(ziel, (da && da[2] >= e[2]) ? da : e);
  });
  if(geaendert) kartei.w = Object.fromEntries(neu);
  return geaendert;
}
/* Die Kartei an known angleichen: Eintraege fuer Woerter, die es nicht mehr
   gibt oder die nicht gewusst sind, fallen weg - so ist die Kartei nie
   groesser als der Wortschatz. Gewusste Woerter ohne Eintrag bekommen
   einen (der Umzug), in Lernpfad-Reihenfolge ab morgen verteilt, siehe
   KARTEI_UMZUG_STUFE. Gibt zurueck, ob sich etwas geaendert hat. */
function karteiNachtragen(){
  if(!CATEGORIES.length) return false;
  let geaendert = false;
  Object.keys(kartei.w).forEach(id => {
    if(!known.has(id) || !wortNachId(id)){ delete kartei.w[id]; geaendert = true; }
  });
  const fehlen = [], gesehen = new Set();
  CATEGORIES.forEach(c => c.words.forEach(w => {
    if(gesehen.has(w.id)) return;
    gesehen.add(w.id);
    if(known.has(w.id) && !karteiEintrag(kartei.w, w.id)) fehlen.push(w.id);
  }));
  if(!fehlen.length) return geaendert;
  const n = fehlen.length, heute = karteiTag();
  const jeTag = Math.max(Math.min(KARTEI_UMZUG_MAX, Math.max(KARTEI_UMZUG_MIN, Math.ceil(n / KARTEI_UMZUG_TAGE))),
                         Math.ceil(n / KARTEI_ABSTAENDE[KARTEI_LETZTE]));
  fehlen.forEach((id, i) => { kartei.w[id] = [KARTEI_UMZUG_STUFE, heute + 1 + Math.floor(i / jeTag), 0]; });
  return true;
}
/* Die Kennungen der Woerter, die heute drankommen: faellig, gewusst und
   noch im Inhalt. Hoechstens so viele, wie bis KARTEI_TAG_MAX heute noch
   fehlen. Aendert nichts.
   Reihenfolge (29.10.2026, Pruefung): nach der Verspaetung im Verhaeltnis
   zum Abstand der Stufe, (heute - faellig + 1) / KARTEI_ABSTAENDE[stufe],
   die groesste zuerst - die Sortierung "relative overdueness" in Anki. Bei
   gleichem Wert die aus aelteren Leveln. Vorher kam einfach der aelteste
   Termin zuerst. Sobald mehr als KARTEI_TAG_MAX faellig sind - mit dem
   Umzug schon in den ersten Wochen, mit einer Lektion am Tag nach etwa
   drei Monaten (Release\Wiederholung_Vorschlag.md) -, stand damit jeder
   Rueckstand vor den frisch gelernten Woertern: ihre Wiederholung nach
   einem Tag kam in der Simulation im Mittel fast eine Woche zu spaet, jedes
   fuenfte bekam sie in zwei Monaten gar nicht. Einen Tag zu spaet wiegt
   nach einem Tag Abstand schwer, nach 90 Tagen kaum. Bleibt ein Berg,
   warten die Woerter mit langem Abstand entsprechend laenger.
   Ohne die Tagesgrenze: daran misst neuHoechstens() den Rueckstand (24.12.2026). */
function karteiFaellig(){
  const heute = karteiTag();
  const rang = new Map();
  CATEGORIES.forEach((c, i) => c.words.forEach((w, j) => { if(!rang.has(w.id)) rang.set(w.id, i * 100000 + j); }));
  const spaet = id => (heute - kartei.w[id][1] + 1) / KARTEI_ABSTAENDE[kartei.w[id][0]];
  return Object.keys(kartei.w)
    .filter(id => kartei.w[id][1] <= heute && rang.has(id) && known.has(id))
    .map(id => [id, spaet(id)])
    .sort((x, y) => (y[1] - x[1]) || (rang.get(x[0]) - rang.get(y[0])))
    .map(x => x[0]);
}
/* Die von heute: so viele davon, wie die Tagesgrenze noch zulaesst. alle:
   schon gerechnet (karteiFaellig), sonst rechnet es selbst. */
function karteiHeute(alle){
  const platz = KARTEI_TAG_MAX - (kartei.tag === karteiTag() ? kartei.n : 0);
  return platz > 0 ? (alle || karteiFaellig()).slice(0, platz) : [];
}
/* Wie viele neue Woerter eine Lektion hoechstens bringt (24.12.2026). Warten
   mehr als KARTEI_VIELE faellige, sind es nur noch LEKTION_NEU_MIN: 20 sind
   vier Lektionen mit je fuenf Plaetzen, so viel holt man in ein paar Tagen
   auf. Nachgerechnet mit dem echten Code ueber 120 Tage (neu angefangen, 1,
   2 und 4 Lektionen am Tag, 85 % richtig): Vorher warteten am Ende 584, 1165
   und 2380 Woerter, die Haelfte der neuen kam in den ersten 14 Tagen kein
   einziges Mal wieder. Jetzt sind es 228, 464 und 930, und jedes kommt
   wieder, im Schnitt zweimal. Der Preis: nur noch halb so viele neue Woerter
   am Tag. Drei statt zwei neue waeren schneller, aber dann kommen zwei von
   drei neuen Woertern hoechstens einmal wieder. Ob die Grenze bei 10, 20
   oder 40 liegt, aendert daran fast nichts. */
const KARTEI_VIELE = 20;
function neuHoechstens(wartend){ return wartend > KARTEI_VIELE ? LEKTION_NEU_MIN : LEKTION_NEU_MAX; }

/* ---- Faellige Woerter im Satz (24.12.2026, 2.2) ----
   Eine Testerin hatte Woerter dreimal richtig und vergass sie schnell
   wieder: sie kamen fast immer einzeln. Jetzt fragt die Lektion und die
   Runde "Heute faellig" ein faelliges Wort in einem Satz ab, als Luecke oder
   aus Kacheln, und jedes Mal in einem anderen Satz als zuletzt. Ohne
   passenden Satz bleibt es beim einzelnen Wort.
     - Welcher Satz zu welchem Wort gehoert (faelligSaetze), ergibt sich aus
       dem Inhalt, neue Saetze zaehlen von selbst mit: bei der Luecke das
       gefragte Wort (oder sein Grundwort wort, wenn es gebeugt ist), bei
       Kacheln jedes Wort des Satzes und jede Grundform aus grund ("kahvu"
       zu "kahva"). Verglichen wird mit Haekchen, sonst waere "sto" auch
       "što". Tragen mehrere Eintraege dasselbe Wort ("hundert:sto",
       "tisch:sto"), zaehlt nur der aus dem Level des Satzes, und gibt es
       dort keinen oder mehrere, keiner: lieber einzeln als die falsche
       Bedeutung gutschreiben.
     - Dazu die Beispielsaetze, die in B1 und B2 als eigene Eintraege hinter
       ihrem Wort stehen (w.luecke, vorab gerechnet in beispielsaetze.py).
       Sie kommen nur als Luecke, nie als Kacheln: zu ihnen gibt es keine
       Liste der anderen richtigen Reihenfolgen (auch), und "Svako jutro babo
       čita novine." kostete sonst ein Leben. Erst, wenn der Lernende den
       Satz selbst schon hatte. Der Satz hat eine eigene Karte in der Kartei:
       Eine Antwort zaehlt immer nur fuer eine Karte, hier fuer das gefragte
       Wort. Die Karte des Satzes bleibt faellig und kommt nicht in derselben
       Lektion oder Runde (belegt), sondern in der naechsten.
     - Im Satz steht nur, was schon dran war (satzPasst): gewusst, in dieser
       Lektion neu vorgestellt oder aus einem Level, das hinter dem Lernenden
       liegt (freiBis), wie bei kachelnFuerLektion().
     - Fuer die Kartei zaehlt die Luecke wie das einzelne Wort. Kacheln
       heben das Wort, wenn der Satz stimmt. Stimmt er nicht, faellt es nur
       zurueck, wenn seine eigene Kachel fehlte (wortSchuld). Lag sie da, war
       die Reihenfolge oder ein anderes Wort der Fehler, ebenso, wenn das
       Wort gebeugt im Satz steht und die App seine Kachel nicht kennt: der
       Eintrag bleibt, wie er ist, das Wort bleibt faellig und kommt beim
       naechsten Mal einzeln. Genauso nach dem Ueberspringen.
     - Der Fehler-Topf und der Stern merken sich wie immer den Satz, beim
       Beispielsatz das Wort.
     - Gemerkt wird je Wort nur eine kurze Zahl aus dem letzten Satz, nur auf
       diesem Geraet (SATZ_MERK), nicht im Lernstand. Fehlt sie, kommt
       schlimmstenfalls einmal derselbe Satz. */
const SATZ_MERK = 'zmaj_satz_zuletzt', SATZ_MERK_MAX = 1500;
let _faelligSaetze = null;
/* Einmal je Inhalt gerechnet: je (Kennung -> Saetze), zuSatz (Lueckensatz ->
   Kennung) und formen, die Loesungen aller Luecken mit ihrem Wort, aus denen
   lueckeAblenker() die falschen Antworten nimmt. */
function faelligSaetze(){
  let n = 0;
  for(const c of CATEGORIES) n += c.words.length;
  n += SENTENCES.length + SATZBAU.length;
  const alt = _faelligSaetze;
  if(alt && alt.kat === CATEGORIES && alt.l === SENTENCES && alt.k === SATZBAU && alt.n === n) return alt;
  const formen = new Map(), mitSe = new Map();     // Schreibweise -> Kennung -> Level, in denen sie steht
  const merke = (m, f, w, c) => {
    if(!m.has(f)) m.set(f, new Map());
    if(!m.get(f).has(w.id)) m.get(f).set(w.id, new Set());
    m.get(f).get(w.id).add(c.id);
  };
  CATEGORIES.forEach(c => c.words.forEach(w => String(w.bs).split(' / ').forEach(x => {
    const f = kachelNorm(x);
    if(f) merke(formen, f, w, c);
    if(/ se$/.test(f)) merke(mitSe, f.slice(0, -3), w, c);
  })));
  const wortZu = (m, form, kat) => {
    const je = m.get(form);
    if(!je) return null;
    const ids = je.size === 1 ? [...je.keys()] : [...je.keys()].filter(id => je.get(id).has(kat));
    return ids.length === 1 ? ids[0] : null;
  };
  const je = new Map(), zuSatz = new Map(), loesungen = [];
  const dazu = (id, typ, s, teil) => {
    if(!id) return;
    if(!je.has(id)) je.set(id, []);
    const l = je.get(id);
    if(!l.some(k => k.s === s)) l.push({typ, s, teil});
  };
  SENTENCES.forEach(s => {
    if(!s.wort){ String(s.answer).split(' / ').forEach(f => dazu(wortZu(formen, kachelNorm(f), s.kat), 'gap', s, null)); return; }
    /* "iseliti" steht im Wortschatz als "iseliti se", in der Luecke nur das Verb */
    const f = kachelNorm(s.wort), id = formen.has(f) ? wortZu(formen, f, s.kat) : wortZu(mitSe, f, s.kat);
    if(!id) return;
    dazu(id, 'gap', s, null);
    zuSatz.set(s, id);
    loesungen.push({form: s.answer, id});
  });
  SATZBAU.forEach(s => {
    const teile = kachelNorm(s.bs).split(' ');
    for(let i = 0; i < teile.length; i++) for(let j = i + 1; j <= teile.length; j++){
      const f = teile.slice(i, j).join(' ');
      dazu(wortZu(formen, f, s.kat), 'kacheln', s, f);
    }
    (s.grund || []).forEach(f => dazu(wortZu(formen, kachelNorm(f), s.kat), 'kacheln', s, null));
  });
  CATEGORIES.forEach(c => c.words.forEach((x, i) => {
    const w = x.luecke && c.words[i - x.luecke[0]];
    if(!w) return;
    const [, ab, lang] = x.luecke, answer = x.bs.slice(ab, ab + lang);
    const s = {kat: c.id, text: x.bs.slice(0, ab) + '___' + x.bs.slice(ab + lang), answer, de: x.de, eintrag: x.id};
    // Gebeugt: Auswahl. In der Grundform tippt man, dann gilt auch annehmbar(w).
    if(!String(w.bs).split(' / ').some(f => kachelNorm(f) === kachelNorm(answer))) s.wort = w.bs;
    dazu(w.id, 'gap', s, null);
    zuSatz.set(s, w.id);
    loesungen.push({form: answer, id: w.id});
  }));
  _faelligSaetze = {kat: CATEGORIES, l: SENTENCES, k: SATZBAU, n, je, zuSatz, loesungen};
  return _faelligSaetze;
}
/* Die fertigen Saetze einer Aufgabe, zum Vergleichen: der erste ist der Satz selbst. */
const satzFassungen = k => k.typ === 'gap' ? lueckeFertig(k.s) : [k.s.bs, ...(k.s.auch || [])].map(kachelNorm);
/* Ob in einem Satz nur steht, was der Lernende schon hatte. ids: gewusst und
   in dieser Lektion neu. Ein Beispielsatz: wenn er selbst gewusst ist.
   Sonst strenger als bei den freien Saetzen, weil diese hier aus jedem Level
   kommen koennen: jedes Wort muss dran gewesen sein, auch in der Luecke,
   nicht nur ihre Loesung. Ein Wort, das in keinem Level steht, ist eine
   gebeugte Form. Mit grund stehen die Grundformen dabei und werden
   mitgeprueft; ohne grund (die alten Luecken) gilt sie nur, wenn der Level
   des Satzes schon hinter dem Lernenden liegt. */
function satzPasst(ids){
  const gesehen = new Set(gesehenFormen(ids).formen.flatMap(f => f.trim().split(' ')));
  const erstes = kachelErsterLevel(), grenze = freiBis();
  const wo = new Map(CATEGORIES.map((c, i) => [c.id, i]));
  const teileVon = x => lueckeTeile(x).trim().split(' ').filter(Boolean);
  return k => {
    const s = k.s;
    if(s.eintrag) return known.has(s.eintrag);
    const i = wo.get(s.kat);
    if(i === undefined || i > grenze) return false;
    const frei = k.typ === 'kacheln' || !!s.grund || i < grenze;
    const da = x => gesehen.has(x) || (erstes.has(x) ? erstes.get(x) < grenze : frei);
    const satz = k.typ === 'gap' ? String(s.text).replace('___', s.wort ? ' ' : String(s.answer).split(' / ')[0]) : s.bs;
    return teileVon(satz).every(da) && (s.grund || []).concat(s.wort || []).flatMap(teileVon).every(da);
  };
}
/* ---- Luecken mit Auswahl (24.12.2026) ----
   Etwa vier von zehn neuen Luecken und gut die Haelfte der Beispielsaetze
   fragen eine gebeugte Form ("rade" zu "raditi"). Die hat der Lernende so nie
   gesehen, also tippt er sie nicht, er waehlt sie aus vier Woertern. Zum
   Tippen bleiben die Luecken in der Grundform, wie bisher, nur bei
   Beispielsaetzen kommen lange Loesungen auch als Auswahl (typable). */
function lueckeMitWahl(s){ return !!s.wort || (!!s.eintrag && String(s.answer).length > 14); }
/* Drei falsche Antworten zu einer Luecke mit Auswahl: Loesungen anderer
   Luecken, also ebenfalls gebeugte Woerter. Nie eine zweite richtige Antwort:
     - kein Wort mit derselben Bedeutung, kein Aspektpartner und keine andere
       Schreibweise (geschwister), auch nicht, wenn die Bedeutungen sich nur
       in einem Teil treffen oder die Bedeutung des anderen Worts in der
       Uebersetzung des Satzes steht;
     - keine andere Form desselben Worts und nichts mit demselben Anfang
       ("radi" neben "rade", "kupuje" neben "kupi");
     - nichts, was schon im Satz steht.
   Zuerst dieselbe Wortart und Endung, schon gewusst und aus einem anderen
   Level: in einem Level stehen oft Woerter, die fast dasselbe heissen
   ("skontao" und "uvidio"). */
function lueckeAblenker(s){
  const alle = faelligSaetze(), f = wortNachId(alle.zuSatz.get(s));
  const teileDe = x => String(x || '').replace(/\([^)]*\)/g, ' ').split(/[/,;]/).map(_bedeutung).filter(Boolean);
  const anfang = x => strip(x).slice(0, 4), klein = x => String(x).toLowerCase();
  const w = f && f.w, antwort = klein(s.answer), gleich = new Set(w ? geschwister(w).map(x => x.bs) : []);
  const im = new Set(kachelNorm(String(s.text).replace('___', s.answer)).split(' '));
  const deW = new Set(w ? teileDe(w.de) : []), deSatz = ' ' + _bedeutung(s.de).replace(/[^\p{L}\p{N}]+/gu, ' ') + ' ';
  const anfaenge = new Set([antwort, ...(w ? [w.bs, ...(w.auch || [])].flatMap(x => klein(x).split(' / ')) : [])].map(anfang));
  const raus = (form, x) => (w && x.id === w.id) || gleich.has(x.bs) || klein(form).split(' ').some(t => im.has(t)) ||
    klein(form).split(' ').some(t => anfaenge.has(anfang(t))) || klein(x.bs).split(' / ').some(t => anfaenge.has(anfang(t))) ||
    teileDe(x.de).some(d => deW.has(d) || deSatz.includes(' ' + d + ' '));
  const verb = x => /(ti|ći)( se)?$/.test(String(x).split(' / ')[0]);
  const rang = k => (verb(k.x.bs) === verb(w ? w.bs : s.answer) ? 0 : 3) + (klein(k.form).slice(-1) === antwort.slice(-1) ? 0 : 2) +
    (k.form.split(' ').length === antwort.split(' ').length ? 0 : 2) + (k.c === s.kat ? 4 : 0) + (known.has(k.x.id) ? 0 : 2);
  const gross = /^\p{Lu}/u.test(s.answer);
  const zeigen = form => (gross ? form.charAt(0).toUpperCase() : form.charAt(0).toLowerCase()) + form.slice(1);
  const out = [], schon = new Set([antwort]), bedeutungen = new Set();
  const nimm = liste => liste.forEach(k => {
    const b = _bedeutung(k.x.de);
    if(out.length >= 3 || (!gross && /^\p{Lu}/u.test(k.x.bs)) || schon.has(klein(k.form)) || bedeutungen.has(b) || raus(k.form, k.x)) return;
    schon.add(klein(k.form)); bedeutungen.add(b); out.push(zeigen(k.form));
  });
  nimm(shuffle(alle.loesungen.map(l => { const g = wortNachId(l.id); return {form: l.form, x: g.w, c: g.c.id}; }))
    .map(k => [k, rang(k)]).sort((a, b) => a[1] - b[1]).map(a => a[0]));
  if(out.length < 3) nimm(shuffle(CATEGORIES.flatMap(c => c.words)).filter(x => istWort(grundBedeutung(x)))
    .map(x => ({form: String(x.bs).split(' / ')[0], x})));
  return out;
}
/* Der Zettel "zuletzt in diesem Satz": je Wort eine kurze Zahl, dahinter "!",
   wenn das Wort als naechstes einzeln kommen soll, oder ".", wenn es seitdem
   einzeln dran war - dann darf auch sein einziger Satz wiederkommen. */
const satzZahl = x => 's' + saatAus(x).toString(36);
let _satzMerk = null;
function satzMerk(){
  if(!_satzMerk){
    let m = null;
    try{ m = JSON.parse(localStorage.getItem(SATZ_MERK) || 'null'); }catch(e){}
    _satzMerk = new Map(m && typeof m === 'object' && !Array.isArray(m) ? Object.entries(m).filter(e => typeof e[1] === 'string') : []);
  }
  return _satzMerk;
}
function satzMerkLeeren(){
  _satzMerk = null;
  try{ localStorage.removeItem(SATZ_MERK); }catch(e){}
}
/* Nach jeder Aufgabe mit einem Wort, auch der uebersprungenen. */
function satzMerken(task, res){
  if(!task.w || task.retry || istZa(task.w.id)) return;
  const m = satzMerk(), wer = satzZahl(task.w.id), alt = m.get(wer);
  let neu;
  if(task.s) neu = satzZahl(satzFassungen(task)[0]) + (res.skipped || (!res.ok && !wortSchuld(task, res)) ? '!' : '');
  else if(alt && !res.skipped) neu = alt.replace(/[!.]$/, '') + '.';
  if(!neu || neu === alt) return;
  m.delete(wer); m.set(wer, neu);     // hinten anstellen: vorn faellt weg, was am laengsten her ist
  while(m.size > SATZ_MERK_MAX) m.delete(m.keys().next().value);
  try{ localStorage.setItem(SATZ_MERK, JSON.stringify(Object.fromEntries(m))); }catch(e){}
}
/* War bei einer falschen Antwort das gefragte Wort der Fehler? Nur bei
   Kacheln fraglich: nein, solange seine Kachel dalag oder nicht bekannt ist. */
function wortSchuld(task, res){
  if(task.typ !== 'kacheln') return true;
  return !!task.teil && Array.isArray(res.gelegt) && task.teil.split(' ').some(x => !res.gelegt.includes(x));
}
/* Die ersten hoechstens n Aufgaben zu den faelligen Woertern ({w, c}).
   belegt: fertige Saetze, die schon vorkommen; die neuen kommen dazu. Ist ein
   faelliger Eintrag selbst so ein Satz, wartet er bis zur naechsten Lektion
   oder Runde und das naechste Wort rueckt nach.
   pick: die Aufgabenart, wenn das Wort einzeln kommt. */
function faelligAufgaben(faellig, n, ids, belegt, pick){
  const out = [];
  if(!faellig.length || n <= 0) return out;
  const je = faelligSaetze().je, m = satzMerk();
  let passt = null;
  for(const f of faellig){
    if(out.length >= n) break;
    const w = f.w, selbst = kachelNorm(w.bs);
    if(belegt.has(selbst)) continue;
    const a = {typ: '', w, pool: f.c.words, rep: f.c.label};
    out.push(a);
    const zuletzt = m.get(satzZahl(w.id)) || '';
    const alle = zuletzt.endsWith('!') ? [] : (je.get(w.id) || []);
    if(alle.length && !passt) passt = satzPasst(ids);
    const frei = alle.filter(k => passt(k) && !satzFassungen(k).some(x => belegt.has(x)));
    const andere = frei.filter(k => satzZahl(satzFassungen(k)[0]) !== zuletzt.replace('.', ''));
    const k = shuffle(andere.length ? andere : (zuletzt.endsWith('.') ? frei : []))[0];
    if(!k){
      a.typ = pick(w);
      if(selbst.includes(' ')) belegt.add(selbst);
      continue;
    }
    satzFassungen(k).forEach(x => belegt.add(x));
    a.typ = k.typ; a.s = k.s;
    if(k.teil) a.teil = k.teil;
    /* Ist das faellige Wort die Zahl, die im Satz wechselt, bleibt sie stehen
       (task.v = null, siehe zahlZiehen) - sonst stuende es gar nicht darin. */
    const z = k.s.zahl;
    if(z && (k.typ === 'gap' ? lueckeTeile(k.s.answer) : lueckeTeile(k.teil)).includes(lueckeTeile(z.wort))) a.v = null;
  }
  return out;
}
/* Die Runde "Heute faellig": bis zu TOPF_RUNDE der Woerter von heute, mit
   dem Hinweis auf ihr Level, gemischt. Im Satz, wo es geht (faelligAufgaben,
   seit 24.12.2026), sonst die Aufgabenart reihum wie in der Markiert-Runde
   (sternRunde), ohne Sprechen. */
function karteiRunde(){
  const types = ['mc', 'mcrev', 'type']; if(canListen) types.push('listen');
  return shuffle(faelligAufgaben(karteiHeute().map(wortNachId).filter(Boolean), TOPF_RUNDE, known, new Set(), artenReihum(types)));
}
function startKartei(){ rundeStarten('kartei'); }
/* "Heute faellig: n" im Reiter Wiederholen (Ajdin am 28.10.2026). Bis
   zum 20.11.2026 der dritte Kasten unter "Wiederholen" und "Markiert",
   dann ganz oben (O10, siehe showTopf). Seit 2.0 (18.12.2026) die erste
   der drei Kacheln (kachelZeigen); der Hinweis ohne Leben steht nicht
   mehr hier, sondern einmal darunter im lebenKasten. */
function karteiKasten(){
  const box = $('karteiBox');
  if(!box) return;
  const n = karteiHeute().length;
  kachelZeigen(box, n, t('kartei.titel'), tp('kartei.anzahl', n), 'karteiLos', startKartei, () => kurzMeldung(t('kartei.leer')));
}
/* Der rote Zaehler am Reiter Wiederholen (O10, Ajdin am 20.11.2026: "ja
   mach die heute fällig ganz nach oben und mach so eine rote mitteilung
   "12" das ist eine gute idee"). Er zeigt dieselbe Zahl wie der Kasten
   "Heute faellig" (karteiHeute), wie eine Mitteilung am App-Symbol: nur,
   wenn etwas faellig ist - eine Null waere eine Mitteilung ohne Nachricht -,
   und ab 100 "99+", damit er nicht breiter wird als der Reiter. Mit der
   Tagesgrenze (KARTEI_TAG_MAX) sind es heute hoechstens 30.
   Der Zaehler selbst ist fuer den Bildschirmleser stumm (aria-hidden); er
   hoert die Zahl im Namen des Reiters, "Wiederholen, 12 Woerter heute
   faellig". Ohne Zahl bekommt der Reiter seinen Namen wieder aus dem Text.
   renderHero() ruft das bei jedem showHome() auf - also nach jeder Runde,
   jeder Lektion (mit faelligen Woertern darin), nach dem Tageswechsel
   um Mitternacht (tagPruefen) und nach einem Sprachwechsel. */
let faelligTag = -1;   // der Kartei-Tag, fuer den der Zaehler zuletzt gezaehlt hat
function faelligZaehler(){
  const reiter = $('modeTopf'), z = $('faelligZahl');
  if(!reiter || !z) return;
  faelligTag = karteiTag();
  const n = karteiHeute().length;
  z.hidden = !n;
  z.textContent = !n ? '' : (n > 99 ? '99+' : String(n));
  if(n) reiter.setAttribute('aria-label', t('tab.wiederholen') + ', ' + tp('kartei.zaehler', n));
  else reiter.removeAttribute('aria-label');
}
/* Der Kartei-Tag beginnt um 4 Uhr (KARTEI_TAG_BEGINN), nicht um Mitternacht
   wie today() - diesen Wechsel merkt tagPruefen() nicht. Liegt die App
   ueber 4 Uhr hinaus auf der Startseite, zieht das hier Zaehler und Kasten
   nach, aus topfNachziehen(): alle 30 Sekunden und beim Zurueckkommen aus
   dem Hintergrund. Ohne showHome(), das an den Seitenanfang springt.
   Ist die Startseite nicht zu sehen, zaehlt der naechste showHome() neu. */
function faelligNachziehen(){
  if(faelligTag === karteiTag() || !sichtbar('pfad')) return;
  faelligZaehler();
  if(homeMode === 'topf') showTopf();
}

/* =================== MEINE WOERTER ===================
   Wunsch einer Nutzerin aus dem Formular vom 15.12.2026: alle gelernten
   Woerter an einer Stelle. Ajdin: "wir machen das in den update 2.0 weil
   es zum app design dazugehoert" und "die such funktion ist eine perfekte
   idee"; am 18.12.2026 Fassung B gewaehlt (Release/Design_1.6/
   meine_woerter): unter den drei Kacheln eine Karte mit Bild, Titel, Zahl
   und Suchfeld, darunter die Stufen-Reiter und die Themen der Stufe, jedes
   klappt auf.
   Gezeigt wird nur Gelerntes (known) ohne den Zahnarzt-Teil, in den Zeilen
   der Wortliste eines Levels (wortzeilen in start.js): dieselbe
   Uebersetzung, derselbe Ton wie dort. Der Stern ist der Stern der
   Aufgaben ('w:' + id), es gibt keinen zweiten Speicher.
   Ueber 8.000 Woerter: gezeichnet wird nur, was aufgeklappt ist, und von
   den Treffern je MW_STUECK; die Suche wartet MW_WARTE ms auf das naechste
   Zeichen, sonst rechnete jeder Tastendruck die ganze Liste. */
const MW_STUECK = 100, MW_WARTE = 160;
const mw = {stufe: null, offen: new Set(), filter: 'alle', such: '', zeigen: MW_STUECK, uhr: 0, daten: null, sprache: null};
const MW_ZEICHEN = /[̀-ͯ]/g;
const mwZahl = n => typeof zahlText === 'function' ? zahlText(n) : String(n);
/* Fuer die Suche: klein und ohne Akzente, "cevap" findet "ćevap", "cafe"
   findet "café". đ laesst sich nicht zerlegen und bleibt; mwMuster()
   laesst dafuer d und dj gelten. */
const mwGlatt = s => String(s == null ? '' : s).toLowerCase().normalize('NFD').replace(MW_ZEICHEN, '');
/* Aus der Eingabe ein Muster fuer den geglaetteten Text: d findet auch đ,
   dj und đ finden beide Schreibweisen (Djak, Đak), ss und ß ebenso.
   Mehrere Leerzeichen zaehlen wie eines. */
function mwMuster(q){
  const g = mwGlatt(q).replace(/\s+/g, ' ').trim();
  if(!g) return null;
  let s = '';
  for(let i = 0; i < g.length; i++){
    const c = g[i], n = g[i + 1];
    if(c === 'd' && n === 'j'){ s += '(?:đ|dj)'; i++; }
    else if(c === 's' && n === 's'){ s += '(?:ß|ss)'; i++; }
    else if(c === 'đ') s += '(?:đ|dj)';
    else if(c === 'ß') s += '(?:ß|ss)';
    else if(c === 'd') s += '[dđ]';
    else if(c === ' ') s += '\\s+';
    else s += c.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  }
  const re = new RegExp(s);
  re.ganz = new RegExp('^(?:' + s + ')$');   // fuer mwRang: genau dieses Wort
  return re;
}
/* Wo eine Fundstelle beginnt und endet, gilt im geglaetteten Text. Hier
   wird sie Zeichen fuer Zeichen auf den echten Text zurueckgelegt, damit
   <mark> genau "ćevap" umfasst, auch wenn ein Akzent als eigenes Zeichen
   dasteht. */
function mwMarke(text, re){
  text = String(text == null ? '' : text);
  if(!re) return esc(text);
  let g = '', i = 0;
  const von = [];
  for(const ch of text){
    const k = mwGlatt(ch);
    for(let j = 0; j < k.length; j++){ g += k[j]; von.push(i); }
    i += ch.length;
  }
  const m = re.exec(g);
  if(!m || !m[0]) return esc(text);
  const a = von[m.index], z = m.index + m[0].length;
  const e = Math.max(a + 1, z < von.length ? von[z] : text.length);
  return esc(text.slice(0, a)) + '<mark>' + esc(text.slice(a, e)) + '</mark>' + esc(text.slice(e));
}
/* 0: genau das Gesuchte (eine der Formen "kahva / kafa", ohne Klammer
   und Satzzeichen), 1: der Text beginnt damit, 2: ein Wort darin, 3: sonst
   irgendwo, 9: nicht gefunden. Wer "kafa" sucht, will "kahva / kafa" vor
   "kafana" (Pruefbild vom 18.12.2026), wer "Kaffee" sucht, "Kaffee
   (Akk.)" vor "Kaffeemaschine". */
const mwTeile = g => g.replace(/\([^)]*\)/g, ' ').split(/\s*[\/,;]\s*/)
  .map(x => x.replace(/^[\s"'„“”‚‘’¿¡.!?:…-]+|[\s"'„“”‚‘’.!?:…-]+$/g, '')).filter(Boolean);
function mwRang(re, g, teile){
  const m = re.exec(g);
  if(!m) return 9;
  if(teile.some(x => re.ganz.test(x))) return 0;
  return m.index === 0 ? 1 : (/[\s'’(\/-]/.test(g[m.index - 1]) ? 2 : 3);
}
/* Alles, was die Seite zeigt, einmal gerechnet und gemerkt, bis sich
   Inhalt, Sprache oder known aendern (nach jeder Lektion). Fuer alle
   Level etwa 25 ms. */
function mwDaten(){
  const d = mw.daten;
  if(d && d.kat === CATEGORIES && d.dict === DICT && d.known === known && d.n === known.size && d.sprache === SPRACHE) return d;
  const themen = [], stufen = {}, flach = [], doppelt = new Set(), gezaehlt = new Set();
  STUFEN.forEach(st => { stufen[st] = {gewusst: 0, alle: 0}; });
  CATEGORIES.forEach((c, i) => {
    const st = stufeVon(i), s = stufen[st] || (stufen[st] = {gewusst: 0, alle: 0});
    /* Die Zahl je Stufe zaehlt Eintraege wie das Profil (ohneZa(known)),
       jeden nur einmal, auch wenn er in zwei Leveln steht */
    c.words.forEach(w => {
      if(istZa(w.id) || gezaehlt.has(w.id)) return;
      gezaehlt.add(w.id); s.alle++;
      if(known.has(w.id)) s.gewusst++;
    });
    const alle = wortzeilen(c), zeilen = alle.filter(z => z.kann);
    zeilen.forEach(z => {
      z.i = i; z.wo = st + ' · ' + c.label;
      z.gb = mwGlatt(z.bs); z.gd = mwGlatt(z.de);
      z.tb = mwTeile(z.gb); z.td = mwTeile(z.gd);
      const k = z.bs + '|' + z.de;
      if(!doppelt.has(k)){ doppelt.add(k); flach.push(z); }
    });
    if(zeilen.length) themen.push({i, st, zeilen, n: alle.length});
  });
  return mw.daten = {kat: CATEGORIES, dict: DICT, known, n: known.size, sprache: SPRACHE, themen, stufen, flach};
}
const MW_LUPE = '<svg class="mwlupe" viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="8.5" cy="8.5" r="5.8"/><path d="M13 13l4.6 4.6"/></svg>';
const MW_KREUZ = '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M5 5l10 10M15 5L5 15"/></svg>';
const MW_PFEIL = '<svg class="mwpfeil" viewBox="0 0 12 12" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M1.8 4l4.2 4.2L10.2 4"/></svg>';
/* Das Geruest steht, solange die Sprache bleibt: so behaelt das Suchfeld
   beim Neuzeichnen (alle 30 Sekunden ueber topfNachziehen, nach jedem
   Stern) Fokus und Eingabe. */
function mwGeruest(box){
  mw.sprache = SPRACHE;
  box.innerHTML =
    '<div class="mwkarte">' +
      '<div class="mwtitel"><img class="mwbild" src="symbole/geschichten.webp" alt="" aria-hidden="true">' +
        '<div class="mwtitelz"><h2 id="mwTitel">' + esc(t('mw.titel')) + '</h2><p id="mwGelernt"></p></div></div>' +
      '<p class="mwleer" id="mwLeer" hidden>' + esc(t('mw.leer')) + '</p>' +
      '<div class="mwsuche" id="mwSucheFeld">' +
        '<label class="nurleser" for="mwSuche">' + esc(t('mw.suche_name')) + '</label>' + MW_LUPE +
        '<input id="mwSuche" type="search" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" placeholder="' + esc(t('mw.suche')) + '">' +
        '<button type="button" class="mwweg" id="mwWeg" aria-label="' + esc(t('mw.suche_weg')) + '" hidden>' + MW_KREUZ + '</button>' +
      '</div>' +
      '<div class="mwfilter" id="mwFilter" role="group" aria-label="' + esc(t('mw.filter')) + '">' +
        '<button type="button" data-filter="alle" aria-pressed="true">' + esc(t('mw.alle')) + '</button>' +
        '<button type="button" data-filter="stern" aria-pressed="false"><span class="mwfstern" id="mwFilterStern"></span>' +
          '<span class="mwfname">' + esc(t('stern.titel')) + '</span><b id="mwSternZahl">0</b></button>' +
      '</div>' +
    '</div>' +
    '<div class="reiterleiste kstufen mwstufen" id="mwStufen" role="tablist"></div>' +
    '<div class="mwblatt" id="mwBlatt"></div>';
  const feld = $('mwSuche');
  feld.value = mw.such;
  $('mwWeg').hidden = !mw.such;
  feld.addEventListener('input', () => {
    $('mwWeg').hidden = !feld.value;
    clearTimeout(mw.uhr);
    mw.uhr = setTimeout(() => mwSuchen(feld.value), MW_WARTE);
  });
  /* Enter sucht sofort und schliesst die Tastatur, die sonst die Treffer
     verdeckt */
  feld.addEventListener('keydown', e => {
    if(e.key !== 'Enter') return;
    e.preventDefault();
    clearTimeout(mw.uhr);
    mwSuchen(feld.value);
    feld.blur();
  });
  if(!box.dataset.horcht){
    box.dataset.horcht = '1';
    box.addEventListener('click', mwKlick);
    box.addEventListener('animationend', e => {
      const b = e.target.closest && e.target.closest('.mwstern');
      if(b) b.classList.remove('pop');
    });
  }
}
function meineWoerter(){
  const box = $('woerterBox');
  if(!box || !CATEGORIES.length) return;
  if(mw.sprache !== SPRACHE || !$('mwSuche')) mwGeruest(box);
  const d = mwDaten(), leer = !d.flach.length;
  $('mwGelernt').textContent = t('mw.gelernt', {n: mwZahl(ohneZa(known))});
  /* Noch nichts gelernt: nur Titel und ein kurzer Satz */
  $('mwLeer').hidden = !leer;
  ['mwGelernt', 'mwSucheFeld', 'mwFilter', 'mwStufen', 'mwBlatt'].forEach(id => { $(id).hidden = leer; });
  if(leer){ $('mwBlatt').innerHTML = ''; return; }
  mwFilterZeigen(d);
  mwListe();
}
function mwFilterZeigen(d){
  const n = d.flach.filter(z => z.id && stern['w:' + z.id]).length;
  $('mwSternZahl').textContent = mwZahl(n);
  $('mwFilterStern').innerHTML = sternSvg(n > 0, 16);
  $('mwFilter').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.filter === mw.filter ? 'true' : 'false'));
}
/* Suche oder "Markiert": eine Liste ueber alle Stufen, ohne Reiter.
   Sonst die Reiter und die Themen der gewaehlten Stufe. Gibt die Zahl
   der Treffer zurueck, ohne Liste -1. */
function mwListe(){
  const d = mwDaten(), blatt = $('mwBlatt'), leiste = $('mwStufen');
  const re = mwMuster(mw.such);
  if(re || mw.filter === 'stern'){
    leiste.hidden = true;
    blatt.removeAttribute('role'); blatt.removeAttribute('aria-labelledby');
    return mwTreffer(d, re);
  }
  /* Die Stufe, in der gerade gelernt wird; hat sie noch nichts, die
     letzte mit Woertern */
  const mit = STUFEN.filter(st => d.themen.some(x => x.st === st));
  if(mit.indexOf(mw.stufe) < 0){
    const jetzt = stufeVon(firstOpen());
    mw.stufe = mit.indexOf(jetzt) >= 0 ? jetzt : mit[mit.length - 1];
  }
  leiste.hidden = false;
  mwStufenZeigen(d);
  blatt.setAttribute('role', 'tabpanel');
  blatt.setAttribute('aria-labelledby', 'mwSt' + mw.stufe);
  blatt.className = 'mwblatt';
  blatt.innerHTML = '<ul class="mwthemen">' + d.themen.filter(x => x.st === mw.stufe).map(mwThema).join('') + '</ul>';
  return -1;
}
/* Die Reiter wie im Lernpfad (.reiterleiste.kstufen), nur Stufen mit
   Leveln. Die Zahl sind die gelernten Eintraege der Stufe, der Balken ihr
   Anteil. Eine Stufe ohne Gelerntes steht gestrichelt und laesst sich
   nicht waehlen. */
function mwStufenZeigen(d){
  const leiste = $('mwStufen');
  leiste.setAttribute('aria-label', t('reiter.leiste'));
  leiste.innerHTML = STUFEN.filter(st => reiterLevel(st).length).map(st => {
    const s = d.stufen[st] || {gewusst: 0, alle: 0}, an = st === mw.stufe, da = d.themen.some(x => x.st === st);
    const balken = s.gewusst && s.alle ? '<span class="sb"><i style="width:' + Math.max(4, Math.round(s.gewusst / s.alle * 100)) + '%"></i></span>' : '';
    return '<button type="button" role="tab" id="mwSt' + st + '" class="' + (da ? 'offen' : 'bald') + '" data-stufe="' + st + '"' +
      ' aria-selected="' + an + '" aria-controls="mwBlatt"' + (da ? '' : ' disabled') +
      ' aria-label="' + esc(st + ', ' + tp('mw.woerter', s.gewusst, {n: mwZahl(s.gewusst)})) + '">' +
      '<span class="st">' + st + '</span><span class="sz"><span class="szi">' + mwZahl(s.gewusst) + '</span></span>' + balken + '</button>';
  }).join('');
  if(leiste.offsetParent && typeof leisteEinpassen === 'function') leisteEinpassen(leiste);
}
function mwThema(x){
  const auf = mw.offen.has(x.i), k = x.zeilen.length;
  const zahl = k < x.n ? t('mw.von', {n: mwZahl(k), m: mwZahl(x.n)}) : tp('mw.woerter', k, {n: mwZahl(k)});
  return '<li class="mwthema' + (auf ? ' auf' : '') + '" data-i="' + x.i + '">' +
    '<button type="button" class="mwkopf" aria-expanded="' + auf + '" aria-controls="mwt' + x.i + '">' +
      '<span class="mwnr">' + levelNummer(x.i) + '</span>' +
      '<span class="mwname">' + esc(CATEGORIES[x.i].label) + '</span>' +
      '<span class="mwzahl">' + esc(zahl) + '</span>' + MW_PFEIL + '</button>' +
    '<ul class="mwliste" id="mwt' + x.i + '"' + (auf ? '>' + mwZeilen(x) : ' hidden>') + '</ul></li>';
}
const mwZeilen = x => x.zeilen.map((z, j) => mwZeile(z, 'mwb' + x.i + '_' + j)).join('');
/* Eine Zeile: Lautsprecher, Bosnisch gross, die Uebersetzung darunter,
   der Stern. Der Ton wie im Level (level.js): eigener Ton je Bedeutung,
   sonst das Wort. Zeilen aus einem Satz haben keine eigene Kennung und
   darum keinen Stern; ihr Platz bleibt, damit alles buendig steht. */
function mwZeile(z, id, re, wo){
  const ton = eigenerTon(z.bs, z.ton), k = z.id ? 'w:' + z.id : '', an = !!(k && stern[k]);
  return '<li class="mwwort">' +
    (hoerbar(ton) ? '<button type="button" class="mwton" data-ton="' + esc(ton) + '" aria-label="' + esc(nurWort(t('task.hoeren'))) +
        '" aria-describedby="' + id + '">' + symbol('lautsprecher') + '</button>' : '<span class="mwton leer" aria-hidden="true"></span>') +
    '<span class="mwtext"><span class="bs" lang="bs" id="' + id + '">' + mwMarke(z.bs, re) + '</span>' +
      '<span class="de">' + mwMarke(z.de, re) + '</span>' + (wo ? '<span class="wo">' + esc(z.wo) + '</span>' : '') + '</span>' +
    (k ? '<button type="button" class="mwstern" data-k="' + esc(k) + '" aria-label="' + esc(t('stern.knopf')) + '" aria-pressed="' + an +
        '" aria-describedby="' + id + '">' + sternSvg(an, 24) + '</button>' : '<span class="mwstern leer" aria-hidden="true"></span>') +
  '</li>';
}
function mwTreffer(d, re){
  const blatt = $('mwBlatt');
  let liste = d.flach;
  if(mw.filter === 'stern') liste = liste.filter(z => z.id && stern['w:' + z.id]);
  if(re){
    const t0 = [];
    liste.forEach((z, j) => { const r = Math.min(mwRang(re, z.gb, z.tb), mwRang(re, z.gd, z.td)); if(r < 9) t0.push({z, r, j}); });
    t0.sort((a, b) => (a.r - b.r) || (a.j - b.j));   // auch auf alten WebViews in fester Reihenfolge
    liste = t0.map(x => x.z);
  }
  const n = liste.length;
  if(!n){
    blatt.className = 'mwblatt mwnichts';
    blatt.innerHTML = '<p class="mwhinweis">' + esc(t(re ? 'mw.nichts' : 'mw.markiert_leer')) + '</p>';
    return 0;
  }
  blatt.className = 'mwblatt mwflach';
  blatt.innerHTML = (re ? '<p class="mwtreffer">' + esc(tp('mw.treffer', n, {n: mwZahl(n)})) + '</p>' : '') +
    '<ul class="mwliste">' + liste.slice(0, mw.zeigen).map((z, j) => mwZeile(z, 'mwf' + j, re, true)).join('') + '</ul>' +
    (n > mw.zeigen ? '<button type="button" class="mwmehr">' + esc(t('mw.mehr')) + '</button>' : '');
  return n;
}
function mwSuchen(q){
  if(q === mw.such) return;
  mw.such = q;
  mw.zeigen = MW_STUECK;
  const n = mwListe();
  /* Vorlesen, was die Suche ergab - die Liste selbst aendert sich still */
  if(n >= 0 && mwMuster(q)) ansagen(esc(n ? tp('mw.treffer', n, {n: mwZahl(n)}) : t('mw.nichts')));
}
function mwKlick(e){
  const b = e.target.closest('button');
  if(!b || !this.contains(b)) return;
  if(b.classList.contains('mwton')){ stilleBitte(); speak(b.dataset.ton); return; }
  if(b.classList.contains('mwstern')){
    sternUmschalten({currentTarget: b});
    /* Dasselbe Wort kann zweimal zu sehen sein (zwei Themen offen) */
    const an = !!stern[b.dataset.k];
    this.querySelectorAll('.mwstern[data-k]').forEach(x => { if(x !== b && x.dataset.k === b.dataset.k) sternZeigen(x, an); });
    sternKasten(); lebenKasten(); mwFilterZeigen(mwDaten());
    return;
  }
  if(b.classList.contains('mwkopf')){
    const li = b.parentNode, i = +li.dataset.i, liste = li.querySelector('.mwliste');
    const auf = b.getAttribute('aria-expanded') !== 'true', x = mwDaten().themen.find(y => y.i === i);
    if(auf) mw.offen.add(i); else mw.offen.delete(i);
    liste.innerHTML = auf && x ? mwZeilen(x) : '';
    liste.hidden = !auf;
    b.setAttribute('aria-expanded', auf ? 'true' : 'false');
    li.classList.toggle('auf', auf);
    return;
  }
  if(b.dataset.stufe){
    if(b.dataset.stufe !== mw.stufe){ mw.stufe = b.dataset.stufe; mwListe(); }
    return;
  }
  if(b.dataset.filter){
    if(b.dataset.filter === mw.filter) return;
    mw.filter = b.dataset.filter;
    mw.zeigen = MW_STUECK;
    mwFilterZeigen(mwDaten());
    mwListe();
    return;
  }
  if(b.classList.contains('mwmehr')){
    const vorher = mw.zeigen;
    mw.zeigen += MW_STUECK;
    mwListe();
    /* Weiter beim ersten neuen Wort, nicht wieder oben */
    const neu = this.querySelectorAll('#mwBlatt .mwwort')[vorher];
    const ziel = neu && neu.querySelector('button');
    if(ziel) ziel.focus({preventScroll: true});
    return;
  }
  if(b.id === 'mwWeg'){
    const feld = $('mwSuche');
    feld.value = '';
    b.hidden = true;
    clearTimeout(mw.uhr);
    mwSuchen('');
    feld.focus();
  }
}

var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
