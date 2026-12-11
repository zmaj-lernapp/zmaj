/* =================== KARTE (Design 1.6, Stufe 1) =================== */
/* Die Startseite als gemalte Karte (Entwurf "A Karta", Ajdin 10.12.2026):
   je Sektion eine Karte, Tag im hellen und Nacht im dunklen Modus, die Level
   als Stationen auf dem Sandweg. Darueber das Band "A1 ▾ Name 4/10" und die
   Anzeige "Heute", oben in der Kopfleiste Herz, Muenzen und Flamme, unten
   Weitermachen und die Reiter.

   Was es vorher gab, bleibt: showPath() zeichnet weiter Reiterleiste,
   Sprung-Test und die Liste der Sektionen - die stehen jetzt in einem Blatt,
   das ein Tipp aufs Band oeffnet (#sektionsBlatt). Die Karte liest nur, was
   showPath() festgelegt hat (offeneSektion, angezeigteStufe) und zeichnet
   die Stationen mit denselben Regeln wie die Knoten der Liste.

   Welche Karte, welche Bilder und wo die Stationen sitzen, steht in
   karten/karten.json (karten_messen.py). 27 Sektionen, 9 Karten: Sektion k
   eines Reiters bekommt Karte ((k-1) mod 9) + 1. Hat eine Sektion mehr Level,
   als auf einer Karte Platz haben (karte.max, mindestens 86 Punkte
   Abstand), steht dieselbe Karte mehrmals untereinander. */
/* Jede Sektion ihre eigene Karte (Ajdin 11.12.: "jede sektion ein eigenes
   bild"): gezaehlt ueber alle Reiter, A1 Sektion 1 ist Karte 1, B2 Sektion 9
   Karte 27. Gibt es weniger Karten, wiederholen sie sich. */
function karteNr(sid){
  const alle = ['A1', 'A2', 'B1', 'B2', 'C1'].flatMap(st => reiterSektionen(st) || []);
  const i = Math.max(0, alle.findIndex(x => x.id === sid));
  const n = KARTEN && KARTEN.karten ? Object.keys(KARTEN.karten).length : 9;
  return (i % n) + 1;
}
/* Zu Weihnachten liegt Schnee auf jeder Karte (Ajdin 11.12.: "der winter
   hintergrund fehlt"): gemalte Winterkarte mit eigenen Stationen, weil sich
   der Weg beim Uebermalen leicht verschiebt. Nachts dieselbe Karte, im CSS
   abgedunkelt (.winter). */
function karteJetzt(karte){
  const w = karte.winter && festHeute() === 'weihnachten' ? karte.winter : null;
  return w ? {winter: true, tag: w.bild, nacht: w.bild, stationen: w.stationen, seite: w.seite, max: w.max}
           : {winter: false, tag: karte.tag, nacht: karte.nacht, stationen: karte.stationen, seite: karte.seite, max: karte.max};
}
let KARTEN = null;            // Inhalt von karten/karten.json, null bis geladen
let kartenLaden = null, kartenVersuche = 0;
function kartenHolen(){
  if(!kartenLaden && kartenVersuche < 4){
    kartenVersuche++;
    kartenLaden = fetch('karten/karten.json', {cache: 'no-cache'})
      .then(r => r.ok ? r.json() : null)
      .then(d => { KARTEN = d && d.karten ? d : null; if(!KARTEN) throw new Error('karten.json');
        if(sichtbar('pfad')) karteZeichnen(); })
      /* Nicht gekommen: beim naechsten Zeichnen noch einmal, nicht nie wieder */
      .catch(() => { KARTEN = null; kartenLaden = null; if(kartenVersuche < 4) setTimeout(() => { if(!KARTEN && sichtbar('pfad')) karteZeichnen(); }, 1500); });
  }
  return kartenLaden;
}

/* Die Sektionen des gezeigten Reiters, wie showPath() sie zeichnet. */
function karteSektionen(stufe){
  const zaDa = zaAn() && stufe === stufeVon(firstOpen());
  const hier = reiterSektionen(stufe);
  return zaDa ? hier.concat([ZA.sektion]) : hier;
}
/* Die gezeigte Sektion: dieselbe Wahl wie sektionsFarbe() - die
   aufgeklappte, sonst die von Weitermachen, sonst die erste des Reiters. */
function karteSektion(stufe, liste){
  if(offeneSektion && liste.some(s => s.id === offeneSektion)) return offeneSektion;
  const lauf = laufendeSektion(stufe);
  if(lauf && liste.some(s => s.id === lauf)) return lauf;
  return liste.length ? liste[0].id : '';
}
function karteLevel(s){
  if(ZA && s === ZA.sektion) return zaLevel().map((c, k) => ({c, i: CATEGORIES.length + k}));
  return CATEGORIES.map((c, i) => ({c, i})).filter(x => x.c.sektion === s.id);
}
/* "Sektion 4 · Sätze bauen 1" -> "Sätze bauen 1": die Nummer steht nicht im
   Band, dort steht der Reiter. */
function sektionKurz(label){
  const m = String(label || '').match(/^[^·]*·\s*(.+)$/);
  return m ? m[1] : String(label || '');
}

function karteZeichnen(){
  const feld = $('karteFeld'), band = $('karteBand');
  if(!feld || !band || !CATEGORIES.length) return;
  if(!KARTEN){ kartenHolen(); }
  const stufe = angezeigteStufe();
  sektionKartenZeichnen(stufe);
  const liste = karteSektionen(stufe);
  const sid = karteSektion(stufe, liste);
  const si = Math.max(0, liste.findIndex(s => s.id === sid));
  const s = liste[si];
  const levels = s ? karteLevel(s) : [];
  const fertig = levels.filter(x => passed.has(x.c.id)).length;
  const name = s ? sektionKurz(s.label) : t('reiter.bald_titel', {stufe});
  /* Das Band bleibt einzeilig: lange Namen eine Stufe kleiner, notfalls
     Puenktchen (Ajdin 11.12.: "Heute" soll ueberall gleich sitzen). */
  band.innerHTML =
    '<span class="kstufe">' + esc(stufe) + ' <i aria-hidden="true">▾</i></span>' +
    '<b class="kname' + (name.length > 20 ? ' lang' : '') + '">' + esc(name) + '</b>' +
    (levels.length ? '<span class="kzahl">' + fertig + ' / ' + levels.length + '</span>' : '');
  band.setAttribute('aria-label', stufe + ', ' + name + (levels.length ? ', ' + t('pfad.sektion_stand', {done: fertig, n: levels.length}) : ''));
  heuteZeichnen();
  const zur = $('karteZurueck');
  if(zur){ zur.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'; zur.setAttribute('aria-label', t('karte.zur_liste')); }

  const nr = karteNr(s ? s.id : '');
  const karte = KARTEN && KARTEN.karten[String(nr)];
  feld.dataset.karte = nr;
  if(!karte){ feld.innerHTML = ''; return; }
  const kw = karteJetzt(karte);
  feld.classList.toggle('winter', kw.winter);
  const max = Math.max(1, kw.max || 10);
  const stuecke = Math.max(1, Math.ceil(levels.length / max));
  const next = firstOpen();
  const zaNext = CATEGORIES.length + zaLevel().findIndex(c => !passed.has(c.id));
  /* Gleichmaessig auf die Karten verteilen: 23 Level bei hoechstens 8 je
     Karte werden 8, 8, 7 - nicht 8, 8, 7 mit einer fast leeren letzten. */
  const teile = [];
  let rest = levels.slice();
  for(let k = 0; k < stuecke; k++){
    const n = Math.ceil(rest.length / (stuecke - k));
    teile.push(rest.slice(0, n)); rest = rest.slice(n);
  }
  /* Der Weg laeuft von unten nach oben: das erste Level unten auf der
     untersten Karte. */
  feld.innerHTML = teile.map((teil, k) => {
    const lage = kw.stationen[String(teil.length)] || [];
    const st = teil.map(({c, i}, j) => {
      const d = passed.has(c.id), o = isUnlocked(i);
      const jetzt = !d && i === (i < CATEGORIES.length ? next : zaNext);
      const p = lage[j] || [50, 50];
      const art = d ? 'fertig' : (jetzt ? 'jetzt' : (o ? 'offen' : 'zu'));
      const innen = d ? symbol('stern') : (o ? levelNummer(i) : symbol('schloss'));
      const sagt = c.label + ', ' + (d ? t('zustand.bestanden') : (jetzt ? t('zustand.jetzt') : (o ? t('zustand.offen') : t('zustand.gesperrt'))));
      return '<button type="button" class="station ' + art + '" data-i="' + i + '" style="left:' + p[0] + '%;top:' + p[1] + '%"' +
             ' aria-label="' + esc(sagt) + '">' + innen + '</button>';
    }).join('');
    return '<div class="kstueck" data-stueck="' + k + '" style="aspect-ratio:1 / ' + (kw.seite || 1.79) + '">' +
      '<img class="kbild tag" src="karten/' + esc(kw.tag) + '" alt="" aria-hidden="true" loading="lazy" decoding="async">' +
      '<img class="kbild nacht" src="karten/' + esc(kw.nacht) + '" alt="" aria-hidden="true" loading="lazy" decoding="async">' +
      st + '</div>';
  }).reverse().join('');
  feld.querySelectorAll('.station').forEach(b => b.addEventListener('click', () => stationAntippen(b)));
}
/* Wie ein Knoten der Liste: offen fuehrt ins Level, zu sagt, was davor
   kommt. */
function stationAntippen(b){
  const i = +b.dataset.i;
  if(!isUnlocked(i)){
    const erstes = i < CATEGORIES.length && i > 0 && reiterLevel(stufeVon(i))[0] === i;
    kurzMeldung(erstes ? t('pfad.erst_stufe', {stufe: stufeVon(i - 1)}) : t('pfad.erst_level', {n: levelNummer(i - 1)}));
    return;
  }
  openLevel(i);
}
/* Die aktuelle Station in die Mitte holen, wenn sie hinter Kopf, Band oder
   Weitermachen laege. Nur beim Oeffnen der Startseite, nicht nach jedem
   Zeichnen - sonst springt die Seite unter dem Finger. */
function karteZurStation(){
  const st = document.querySelector('#karteFeld .station.jetzt') ||
             [...document.querySelectorAll('#karteFeld .station.offen')].pop();
  if(!st || !st.offsetParent) return;
  const r = st.getBoundingClientRect(), f = rectFaktor();
  const mitte = (r.top + r.bottom) / 2 * f;
  const oben = 170, unten = innerHeight - 190;
  if(mitte < oben || mitte > unten) window.scrollTo({top: Math.max(0, window.scrollY + mitte - innerHeight / 2), behavior: 'instant'});
}

/* ---- "Heute": die drei Tagesaufgaben als Punkte ---- */
function heuteZeichnen(){
  const k = $('heuteKnopf'); if(!k) return;
  if(!profil || !CATEGORIES.length){ k.hidden = true; return; }
  const qs = questsHeute(), fertig = qs.filter(questFertig).length;
  k.hidden = false;
  /* "Ziele" statt "Heute" (Ajdin 11.12.); oben das Wort, darunter die
     drei Punkte. */
  k.innerHTML = '<span class="kz-wort">' + symbol('ziel') + '<span>' + esc(t('karte.ziele')) + '</span></span><span class="kz-punkte">' +
    qs.map(q => '<i class="' + (questFertig(q) ? 'voll' : '') + '"></i>').join('') + '</span>';
  k.setAttribute('aria-label', t('karte.ziele') + ' ' + fertig + '/' + qs.length);
}

/* ---- Blaetter (unten aufgehend) ---- */
let blattOffen = null;
function blattZu(){
  if(!blattOffen) return false;
  const b = blattOffen; blattOffen = null;
  b.remove();
  return true;
}
function blattAuf(html, klasse){
  blattZu();
  const huelle = document.createElement('div');
  huelle.className = 'kblatt-huelle';
  huelle.innerHTML = '<div class="kabdunkeln"></div><div class="kblatt ' + (klasse || '') + '" role="dialog" aria-modal="true">' +
    '<div class="kgriff" aria-hidden="true"></div>' + html + '</div>';
  huelle.querySelector('.kabdunkeln').addEventListener('click', blattZu);
  document.body.appendChild(huelle);
  blattOffen = huelle;
  return huelle.querySelector('.kblatt');
}

/* Die Liste der Sektionen (Reiter, Sprung-Test, Level) - sie steht im DOM
   von #wordsHome und wird nur ein- und ausgeblendet. */
function sektionenAuf(stelle){
  blattZu();
  const b = $('sektionsBlatt'); if(!b) return;
  /* Schliessen: das gezeichnete Kreuz, vorgelesen "Lernpfad" */
  const zu = $('sektionsZu');
  zu.innerHTML = zeichen('zu');
  zu.setAttribute('aria-label', t('btn.zurueck_pfad').replace(/^←\s*/, ''));
  b.hidden = false;
  document.body.classList.add('sektionenOffen');
  reiterLeisteEinpassen($('reiterLeiste'));
  const liste = b.querySelector('.kblatt-liste');
  if(stelle !== undefined && liste){ liste.scrollTop = stelle; return; }
  const offen = b.querySelector('.section:not(.zu)');
  if(offen) offen.scrollIntoView({block: 'nearest'});
}
function sektionenZu(){
  const b = $('sektionsBlatt');
  if(!b || b.hidden) return false;
  b.hidden = true;
  document.body.classList.remove('sektionenOffen');
  return true;
}
function karteNachholen(){
  if(sektionenNachher === null || homeMode !== 'words') return;
  const s = sektionenNachher; sektionenNachher = null;
  sektionenAuf(s);
}
/* Zuruecktaste und Tipp daneben schliessen, was offen ist. */
function karteBlattZu(){ return blattZu() || sektionenZu() || karteSchliessen(); }
/* Ansichtswechsel (showView): Wer aus dem offenen Sektionsblatt ein Level
   oder den Sprung-Test startet, kommt danach wieder ins Blatt, an dieselbe
   Stelle der Liste - wie frueher zurueck in die Liste (pfadStelle). Nur
   auf dem Weg aus Level oder Sprung-Test; von anderswo bleibt es zu. */
let sektionenStelle = null, karteVon = '', sektionenNachher = null;
function karteAnsicht(id){
  const b = $('sektionsBlatt'), von = karteVon;
  karteVon = id;
  blattZu();
  /* Die offene Karte bleibt gemerkt (nach dem Level ist man wieder dort),
     nur ihr Aussehen gilt allein auf der Startseite. */
  if(id !== 'pfad') document.body.classList.remove('kartaKarte');
  /* Anmeldung: Zmaj als Standbild. Die App bekommt WebP, web/ hat PNG
     (wie zmaj() in drache.js), darum erst hier, wenn MASCOT bekannt ist. */
  const az = $('anmZmaj');
  if(id === 'profileView' && az && !az.getAttribute('src')){
    const f = ['zmaj-jubel.webp', 'zmaj-jubel.png', 'zmaj-frei.webp', 'zmaj-frei.png'].find(n => MASCOT.has(n));
    if(f){ az.src = 'maskottchen/' + f; az.hidden = false; }
  }
  if(id === 'pfad'){
    const s = sektionenStelle;
    if(von !== 'pfad') sektionenStelle = null;
    /* Geoeffnet wird erst am Ende von showHome() (karteNachholen), wenn
       die Liste wieder steht - sonst gilt die Stelle nicht. */
    sektionenNachher = (s !== null && (von === 'levelView' || von === 'einstufungView')) ? s : null;
    return;
  }
  if(b && !b.hidden){
    const liste = b.querySelector('.kblatt-liste');
    sektionenStelle = liste ? liste.scrollTop : 0;
    sektionenZu();
  }
}

function heuteAuf(){
  renderQuests();
  const box = $('questBox');
  blattAuf('<div class="kheute">' + (box ? box.innerHTML : '') + '</div>', 'heuteblatt');
}

/* Die Woche Mo-So: gelernt (v), geschuetzt (f), heute noch offen (hz).
   Fuer das Flammen-Blatt und die Serienkarte auf der Startseite. */
function wocheTage(){
  const heute = new Date(); heute.setHours(12, 0, 0, 0);
  const mo = new Date(heute); mo.setDate(heute.getDate() - ((heute.getDay() + 6) % 7));
  let fmt; try{ fmt = new Intl.DateTimeFormat(SPRACHE, {weekday: 'short'}); }catch(e){ fmt = new Intl.DateTimeFormat('en', {weekday: 'short'}); }
  return [0, 1, 2, 3, 4, 5, 6].map(k => {
    const d = new Date(mo); d.setDate(mo.getDate() + k);
    const key = dayKey(d), istHeute = key === today();
    return {art: days.has(key) ? 'v' : (frost.has(key) ? 'f' : (istHeute ? 'hz' : '')), name: fmt.format(d).replace(/\.$/, '')};
  });
}

/* ---- Flamme in der Kopfleiste ---- */
function kopfFlammeZeichnen(){
  const k = $('kopfFlamme'); if(!k) return;
  const n = streak(), z = flammeZustand(), schutz = schutzNow();
  k.innerHTML = '<span class="mitschutz"><img class="kfl" src="' + flammeBild(z) + '" alt="" aria-hidden="true">' +
    (schutz > 0 ? '<img class="kschutz" src="' + SCHUTZ_BILD + '" alt="" aria-hidden="true">' : '') + '</span><b>' + n + '</b>';
  k.className = 'kopfflamme ' + z;
  k.setAttribute('aria-label', tp('zeit.tage', n) + ', ' + t('laden.schutz') + ' ' + schutz + '/' + SCHUTZ_MAX);
}
function flammeAuf(){
  const n = streak(), schutz = schutzNow(), naechster = naechsterSchutzIn();
  /* Die Woche Mo-So: gelernt (Flamme), geschuetzt (Schutz), heute noch
     offen (gestrichelt). Die Tagesnamen kommen vom Browser in der Sprache
     der App. */
  const woche = wocheTage().map(w => '<div class="' + w.art + '">' + esc(w.name) + '</div>').join('');
  const anteil = naechster ? Math.round((1 - naechster / SCHUTZ_MS) * 100) : 100;
  const schilde = Array.from({length: SCHUTZ_MAX}, (_, k) => k < schutz
    ? '<span class="voll"><img src="' + SCHUTZ_BILD + '" alt=""></span>'
    : '<span class="leer"><img src="' + SCHUTZ_BILD + '" alt="">' + (k === schutz ? '<i style="height:' + anteil + '%"></i>' : '') + '</span>').join('');
  const b = blattAuf(
    '<div class="kbl-kopf"><img src="' + flammeBild(flammeZustand()) + '" alt=""><div><b>' + esc(tp('zeit.tage', n)) + '</b><span>' + esc(t('karte.am_stueck')) + '</span></div></div>' +
    '<div class="kwoche">' + woche + '</div>' +
    '<div class="ktrenn"></div>' +
    '<div class="kbl-abschnitt"><b>' + esc(t('laden.schutz')) + '</b><span class="rechts">' + esc(t('karte.von', {n: schutz, max: SCHUTZ_MAX})) + '</span></div>' +
    '<div class="kschilde">' + schilde +
      '<div class="kschild-text"><b>' + esc(naechster ? t('karte.schutz_naechster', {zeit: fmtTage(naechster)}) : t('serie.schutz_voll')) + '</b>' +
      '<div class="kbalken"><i style="width:' + anteil + '%"></i></div>' +
      '<span>' + esc(t('karte.schutz_regel', {tage: SCHUTZ_TAGE, max: SCHUTZ_MAX})) + '</span></div></div>' +
    '<p class="kerkl">' + esc(t('karte.schutz_erkl')) + '</p>' +
    '<button type="button" class="kbl-knopf" id="flammeLaden">' + esc(t('karte.schutz_laden')) + '</button>', 'flammeblatt');
  b.querySelector('#flammeLaden').addEventListener('click', () => { blattZu(); $('btnShop').click(); });
}

/* ---- Herz in der Kopfleiste ---- */
function herzAuf(){
  const n = livesNow(), frei = unlimited();
  const bis = nextLifeIn();
  const voll = frei || n >= LEBEN_MAX;
  const bisVoll = voll ? 0 : bis + (LEBEN_MAX - n - 1) * REFILL_MS;
  const anteil = voll ? 100 : Math.round((1 - bis / REFILL_MS) * 100);
  const herzen = Array.from({length: LEBEN_MAX}, (_, k) =>
    '<img class="' + (frei || k < n ? '' : 'leer') + '" src="symbole/' + (premium ? 'herzgold' : 'herz') + '.webp" alt="">').join('');
  const video = !voll && werbungErlaubt(true);
  const b = blattAuf(
    '<div class="kbl-kopf"><img src="symbole/' + (premium ? 'herzgold' : 'herz') + '.webp" alt=""><div><b>' +
      esc(frei ? lebenText(n) : t('karte.leben', {n, max: LEBEN_MAX})) + '</b><span>' + esc(t('karte.leben_unter')) + '</span></div></div>' +
    '<div class="kherzen">' + herzen + '</div>' +
    (voll ? '<p class="kerkl">' + esc(frei ? '' : t('leben.voll')) + '</p>' :
      '<div class="kbl-abschnitt"><b>' + esc(t('karte.naechstes_leben')) + '</b><span class="rechts">' + esc(t('karte.in', {zeit: fmtMin(bis)})) + '</span></div>' +
      '<div class="kbalken gross"><i class="rot" style="width:' + anteil + '%"></i></div>' +
      '<p class="kerkl">' + esc(tp('karte.leben_regel', Math.round(LEBEN_NACHFUELLEN_MIN / 60)) + ' ' + t('karte.voll_in', {zeit: fmtMin(bisVoll)})) + '</p>') +
    '<div class="kbl-zeile">' +
      (video ? '<button type="button" class="kbl-knopf" id="herzVideo" data-videoleben>' + esc(t('werbung.leben_holen')) + ' <small>+1</small></button>' : '') +
      '<button type="button" class="kbl-knopf" id="herzLaden">' + esc(t('karte.im_laden')) + '</button></div>', 'herzblatt');
  b.querySelector('#herzLaden').addEventListener('click', () => { blattZu(); $('btnShop').click(); });
  const v = b.querySelector('#herzVideo');
  if(v) v.addEventListener('click', e => { werbungFuerLeben(e); blattZu(); });
}

/* =========== Stufe 2 (11.12.2026): Liste, Serie, Feste =========== */
/* Die Startseite zeigt wieder den gewohnten Aufbau (Ajdin 11.12.: "das
   startlayout gleich aufgebaut bleibt wie jetzt nur das es im neuen stil
   ist und wenn man in eine sektion reingeht oeffnet sich die karte"):
   Serie mit Flamme und Zmaj, Weitermachen und Ziele, die Reiter A1-C1 und
   die Sektionen als Karten mit einem Stueck ihrer Landschaft. Ein Tipp
   auf eine Sektion oeffnet ihre Karte (body.kartaKarte). Gesperrte
   Sektionen bleiben zu, es kommt nur eine kurze Meldung (Ajdin 11.12.). */
let karteOffen = false;
/* Welcher Ausschnitt der Karte in der Sektionskarte steht: das
   Wahrzeichen, nicht der leere Weg. Unbekannte Karten: die Mitte. */
/* Je Karte die Hoehe des Wahrzeichens (11.12., Ajdin: die Bilder seien
   "so komisch abgeschnitten"): Bruecke, Burg, Wasserfall statt leerem Weg. */
const KARTE_AUSSCHNITT = {1: '50% 62%', 2: '50% 40%', 3: '50% 45%', 4: '50% 30%', 5: '50% 32%', 6: '50% 28%',
  7: '50% 30%', 8: '50% 32%', 9: '50% 45%', 10: '50% 40%', 11: '50% 45%', 12: '50% 35%', 13: '50% 30%',
  14: '50% 25%', 15: '50% 32%', 16: '50% 45%', 17: '50% 28%', 18: '50% 25%', 19: '50% 30%', 20: '50% 50%',
  21: '50% 40%', 22: '50% 32%', 23: '50% 32%', 24: '50% 92%', 25: '50% 15%', 26: '50% 55%', 27: '50% 40%'};
function karteModus(){
  document.body.classList.toggle('kartaKarte', karteOffen && homeMode === 'words' && sichtbar('pfad'));
}
function sektionKartenZeichnen(stufe){
  const box = $('sektionKarten'), leiste = $('stufenLeiste'), hinweis = $('stufenHinweis');
  if(!box) return;
  if(leiste) reiterKnoepfe(leiste, stufe, stufeStand, stufeWaehlen);
  /* Reiter zu oder "kommt bald": ein Hinweis. Der Sprung-Test selbst
     steht weiter im Sektionsblatt (#reiterKarte), der Knopf oeffnet es. */
  const st = stufeStand(stufe);
  if(hinweis){
    if(st.art === 'bald' || st.art === 'zu'){
      const vorher = sprungVorher(stufe), geht = st.art === 'zu' && !!vorher && stufeStand(vorher).art !== 'zu';
      hinweis.hidden = false;
      hinweis.innerHTML = '<b>' + esc(st.art === 'bald' ? t('reiter.bald_titel', {stufe}) : t('reiter.zu_titel', {stufe})) + '</b>' +
        (st.art === 'zu' && vorher ? '<span>' + esc(geht ? t('reiter.zu_text', {vorher}) : t('reiter.zu_erst', {vorher})) + '</span>' : '') +
        (geht ? '<button type="button" class="kbl-knopf" id="stufenSprung">' + esc(t('sprung.starten')) + '</button>' : '');
      const k = hinweis.querySelector('#stufenSprung');
      if(k) k.addEventListener('click', () => sektionenAuf());
    } else { hinweis.hidden = true; hinweis.innerHTML = ''; }
  }
  const liste = karteSektionen(stufe), next = firstOpen();
  const zaNext = CATEGORIES.length + zaLevel().findIndex(c => !passed.has(c.id));
  const fest = festHeute(), festBild = ['weihnachten', 'ostern', 'bajram'].indexOf(fest) >= 0;
  box.innerHTML = liste.map((s, si) => {
    const levels = karteLevel(s); if(!levels.length) return '';
    const fertig = levels.filter(x => passed.has(x.c.id)).length;
    const jetztL = levels.find(x => !passed.has(x.c.id) && x.i === (x.i < CATEGORIES.length ? next : zaNext));
    const offenL = levels.find(x => isUnlocked(x.i) && !passed.has(x.c.id));
    const art = fertig === levels.length ? 'fertig' : (jetztL ? 'jetzt' : (levels.some(x => isUnlocked(x.i)) ? 'offen' : 'zu'));
    const nr = karteNr(s.id), karte = KARTEN && KARTEN.karten && KARTEN.karten[String(nr)];
    const teil = String(s.label || '').match(/^([^·]*)·/);
    const oben = [teil ? teil[1].trim() : '', karte && karte.ort ? karte.ort : ''].filter(Boolean).join(' · ');
    const pin = art === 'fertig' ? symbol('stern') : (art === 'zu' ? symbol('schloss') : esc(String(levelNummer((jetztL || offenL || levels[0]).i))));
    const lage = KARTE_AUSSCHNITT[nr] || '50% 50%';
    /* Zum Fest liegt auf Mostar Schnee, Eier oder Laternen (gemalt) */
    const kw = karte ? karteJetzt(karte) : null;
    const bild = !karte ? '' : (kw.winter
      ? '<img class="ksbild winter" src="karten/' + esc(kw.tag) + '" alt="" loading="lazy" style="object-position:' + lage + '">'
      : festBild && nr === 1
      ? '<img class="ksbild" src="karten/fest_' + fest + '.webp" alt="" style="object-position:' + lage + '">'
      : '<img class="ksbild tag" src="karten/' + esc(karte.tag) + '" alt="" loading="lazy" style="object-position:' + lage + '">' +
        '<img class="ksbild nacht" src="karten/' + esc(karte.nacht) + '" alt="" loading="lazy" style="object-position:' + lage + '">');
    const zustand = art === 'fertig' ? t('zustand.bestanden') : (art === 'zu' ? t('zustand.gesperrt') : (art === 'jetzt' ? t('zustand.jetzt') : t('zustand.offen')));
    return '<button type="button" class="ksek ' + art + '" data-sid="' + esc(s.id) + '" data-si="' + si + '"' +
      ' aria-label="' + esc(s.label + ', ' + t('pfad.sektion_stand', {done: fertig, n: levels.length}) + ', ' + zustand) + '">' +
      '<span class="ksbilder" aria-hidden="true">' + bild + '<span class="ksblende"></span></span>' +
      '<span class="kst" aria-hidden="true"><small>' + esc(oben) + '</small><b>' + esc(sektionKurz(s.label)) + '</b>' +
      '<span class="ksbar"><span class="ksb"><i style="width:' + Math.round(fertig / levels.length * 100) + '%"></i></span><span class="ksz">' + fertig + '/' + levels.length + '</span></span></span>' +
      '<span class="kspin" aria-hidden="true">' + pin + '</span></button>';
  }).join('');
  box.querySelectorAll('.ksek').forEach(b => b.addEventListener('click', () => sektionAntippen(b)));
  festEier();
}
function sektionAntippen(b){
  if(b.classList.contains('zu')){
    const si = +b.dataset.si;
    const text = si > 0 ? t('pfad.sektion_gesperrt', {n: si}).replace(/^\s*·\s*/, '') : t('reiter.zu_titel', {stufe: angezeigteStufe()});
    kurzMeldung(text.charAt(0).toUpperCase() + text.slice(1));
    return;
  }
  karteOeffnen(b.dataset.sid, b);
}
/* Das Landschaftsbild der Sektion waechst zur ganzen Karte auf (Entwurf
   "Uebergang", etwa 0,4 s). Gerechnet in Prozent der Karte - so stimmt es
   auch bei grosser Schrift (zoom), wo getBoundingClientRect und CSS-Pixel
   auseinandergehen. */
function karteOeffnen(sid, von){
  const a = von ? von.getBoundingClientRect() : null;
  offeneSektion = sid; karteOffen = true;
  karteZeichnen(); karteModus();
  window.scrollTo({top: 0, behavior: 'instant'});
  karteZurStation();
  const feld = $('karteFeld');
  if(!a || !feld || kachelnRuhig() || !feld.animate) return;
  const b = feld.getBoundingClientRect();
  if(!b.height || !b.width) return;
  const p = (v, g) => Math.max(0, v / g * 100).toFixed(2) + '%';
  const start = 'inset(' + p(a.top - b.top, b.height) + ' ' + p(b.right - a.right, b.width) + ' ' + p(b.bottom - a.bottom, b.height) + ' ' + p(a.left - b.left, b.width) + ' round 18px)';
  try{ feld.animate([{clipPath: start}, {clipPath: 'inset(0% 0% 0% 0% round 0px)'}], {duration: 420, easing: 'cubic-bezier(.2,.7,.2,1)'}); }catch(e){}
  /* Erst das Bild, dann ploppen die Level von unten nach oben auf
     (Ajdin 11.12.: "erst kommt das bild dann ploppen die level auf") */
  const st = [...feld.querySelectorAll('.station')].filter(s => { const r = s.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; }).sort((x, y) => y.getBoundingClientRect().top - x.getBoundingClientRect().top);
  st.forEach((s, k) => { try{ s.animate([{scale: 0, opacity: 0}, {scale: 1.18, opacity: 1, offset: .7}, {scale: 1, opacity: 1}],
    {duration: 320, delay: 380 + Math.min(k, 12) * 60, easing: 'ease-out', fill: 'backwards'}); }catch(e){} });
  const zeile = document.querySelector('.kbandzeile');
  if(zeile) try{ zeile.animate([{opacity: 0, transform: 'translateY(-8px)'}, {opacity: 1, transform: 'none'}], {duration: 300, delay: 160, fill: 'backwards'}); }catch(e){}
}
function karteSchliessen(){
  const war = karteOffen && document.body.classList.contains('kartaKarte');
  karteOffen = false;
  if(!war) return false;
  karteModus();
  window.scrollTo({top: 0, behavior: 'instant'});
  const k = [...document.querySelectorAll('#sektionKarten .ksek')].find(x => x.dataset.sid === offeneSektion);
  if(k){
    const r = k.getBoundingClientRect(), f = rectFaktor();
    if(r.bottom * f > innerHeight - 90) window.scrollTo({top: Math.max(0, r.top * f - innerHeight / 2), behavior: 'instant'});
  }
  return true;
}

/* ---- Die Serie: "Tage", der Schutz als kleines Schild, die Woche ---- */
function serieKarte(){
  const n = streak(), w = $('serieWort'), sch = $('serieSchild'), wo = $('serieWoche');
  if(w) w.textContent = tp('zeit.tage', n).replace(String(n), '').trim();
  if(sch){
    const s = schutzNow();
    sch.hidden = false;
    sch.classList.toggle('leer', !s);
    sch.innerHTML = '<img src="' + SCHUTZ_BILD + '" alt="" aria-hidden="true"><span>' + s + '</span>';
    sch.setAttribute('aria-label', t('laden.schutz') + ' ' + s + '/' + SCHUTZ_MAX);
  }
  if(wo) wo.innerHTML = wocheTage().map(x => '<span><i class="' + x.art + '"></i>' + esc(x.name) + '</span>').join('');
  festBand();
  festSeite();
}

/* ---- Feste: die ganze Startseite verwandelt sich ----
   Ajdin 11.12.: zu Weihnachten eine Schneelandschaft, zu Halloween
   duester mit Nebel, zu Ostern liegen Eier herum, zu Bajram ist alles
   geschmueckt - "es muss scheinen und nicht nur dieser komische banner".
   Der Gruss aus festSchmuck() (drache.js) wird zum Festband mit den
   restlichen Tagen und dem Festziel. */
/* Festziel: so viele Lerntage im Fest (Ajdin 11.12.: "mit einbauen"),
   hoechstens so viele, wie das Fest Tage hat. */
const FESTZIEL = {weihnachten: 7, ostern: 5, halloween: 5, bajram: 3};
function festZeitHeute(id){
  const n = heuteNr(), j = new Date().getFullYear();
  const z = festZeiten(j - 1).concat(festZeiten(j)).find(x => x.id === id && x.von <= n && n <= x.bis);
  if(z) return z;
  /* Nur fuers Ansehen am Geraet (zmaj_fest_probe): ein Fest, das heute
     nicht ist, bekommt eine Probe-Woche um heute. */
  let probe = ''; try{ probe = localStorage.getItem('zmaj_fest_probe') || ''; }catch(e){}
  return probe === id ? {id, von: n - 2, bis: n + 4} : null;
}
function festZielStand(id, z){
  const ziel = Math.min(FESTZIEL[id] || 5, z.bis - z.von + 1);
  let gelernt = 0;
  for(let k = z.von; k <= Math.min(z.bis, heuteNr()); k++){
    const d = new Date(k * 864e5);
    if(days.has(dayKey(new Date(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())))) gelernt++;
  }
  return {gelernt: Math.min(gelernt, ziel), ziel};
}
function festBand(){
  const g = document.querySelector('#pfad .festgruss'), id = festHeute();
  if(!g || !FESTE[id]) return;
  const z = festZeitHeute(id);
  let chips = '';
  if(z){
    const rest = z.bis - heuteNr() + 1, fz = festZielStand(id, z), voll = fz.gelernt >= fz.ziel;
    const tage = tp('zeit.tage', rest);
    chips = '<span class="fchip" aria-label="' + esc(t('karte.fest_noch', {zeit: tage})) + '"><b>' + rest + '</b>' + esc(tage.replace(String(rest), '').trim()) + '</span>' +
      '<span class="fchip' + (voll ? ' geschafft' : '') + '" aria-label="' + esc(t('karte.festziel_sagt', {n: fz.gelernt, max: fz.ziel})) + '"><b>' + (voll ? '✓' : fz.gelernt + '/' + fz.ziel) + '</b>' + esc(t('karte.festziel')) + '</span>';
  }
  let c = g.querySelector('.fchips');
  if(!c){ c = document.createElement('span'); c.className = 'fchips'; g.appendChild(c); }
  if(c.dataset.html !== chips){ c.innerHTML = chips; c.dataset.html = chips; }
}
let festSeiteFuer = null;
function festSeite(){
  const el = $('festSeite'); if(!el) return;
  const id = FESTE[festHeute()] ? festHeute() : '';
  if(id) document.body.dataset.fest = id; else delete document.body.dataset.fest;
  if(id === festSeiteFuer) return;
  festSeiteFuer = id;
  if(!id){ el.hidden = true; el.innerHTML = ''; return; }
  const bild = id === 'halloween'
    ? '<img class="fsbild tag" src="karten/s1_tag.webp" alt=""><img class="fsbild nacht" src="karten/s1_nacht.webp" alt="">'
    : '<img class="fsbild" src="karten/fest_' + id + '.webp" alt="">';
  let vorn = '', hinten = '';
  /* Die Lichterkette haengt seit 11.12. am Serienkasten (css/karta.css) */
  if(id === 'weihnachten') vorn = '<i class="verweht"></i>';
  if(id === 'bajram') vorn = /* Laternen nur am Rand und in der Luecke vor Zmaj: die Zahl der Serie
     bleibt frei */
    [[2, 10], [67, 16], [98, 10]].map(([x, h]) => '<span class="laterne" style="left:' + x + '%"><i style="height:' + h + 'px"></i><b></b></span>').join('');
  if(id === 'ostern') hinten = [[5, 46], [93, 63], [90, 88], [8, 95]].map(([x, y]) => '<i class="blume" style="left:' + x + '%;top:' + y + '%"></i>').join('');
  /* Der Nebel zieht hinter den Kaesten durch, sonst waeren sie schlecht zu lesen */
  if(id === 'halloween') hinten = [[8, .6, 0], [26, 1, -14], [44, .9, -6], [62, 1, -20], [80, .8, -9]].map(([y, o, v]) => '<i class="nebel" style="top:' + y + '%;opacity:' + o + ';animation-delay:' + v + 's"></i>').join('');
  el.innerHTML = '<div class="fshinten">' + bild + '<div class="fstonung"></div>' + hinten + '</div><div class="fsvorn">' + vorn + '</div>';
  el.hidden = false;
}
/* Ostern: ein paar Eier liegen herum, halb hinter den Kaesten versteckt */
function festEier(){
  document.querySelectorAll('#pfad .festei').forEach(e => e.remove());
  if(festHeute() !== 'ostern') return;
  const ei = (farbe, dreh, wo) => '<i class="festei" aria-hidden="true" style="background:' + farbe + ';transform:rotate(' + dreh + 'deg);' + wo + '"></i>';
  const h = $('heuteKnopf'), sek = document.querySelectorAll('#sektionKarten .ksek');
  if(h) h.insertAdjacentHTML('beforeend', ei('hsl(330 70% 78%)', 14, 'right:-8px;bottom:-12px'));
  if(sek[0]) sek[0].insertAdjacentHTML('beforeend', ei('hsl(15 80% 74%)', -12, 'left:-9px;bottom:-8px'));
  if(sek[2]) sek[2].insertAdjacentHTML('beforeend', ei('hsl(200 70% 74%)', 10, 'left:-9px;top:20px'));
}

$('karteBand').addEventListener('click', sektionenAuf);
$('karteZurueck').addEventListener('click', karteSchliessen);
(function(){
  /* Ein Tipp auf die Serie zeigt Woche und Serienschutz, wie die Flamme
     oben auf der Karte */
  const b = document.querySelector('#pfad .serieblock'); if(!b) return;
  b.addEventListener('click', () => { if(document.body.classList.contains('karta')) flammeAuf(); });
})();
$('heuteKnopf').addEventListener('click', heuteAuf);
$('kopfFlamme').addEventListener('click', flammeAuf);
$('sektionsZu').addEventListener('click', sektionenZu);
$('sektionsBlatt').addEventListener('click', e => { if(e.target === $('sektionsBlatt')) sektionenZu(); });
kartenHolen();   // gleich beim Laden, damit die Karte beim ersten Zeichnen schon da ist

var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
