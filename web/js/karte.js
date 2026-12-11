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

  const nr = (si % 9) + 1;
  const karte = KARTEN && KARTEN.karten[String(nr)];
  feld.dataset.karte = nr;
  if(!karte){ feld.innerHTML = ''; return; }
  const max = Math.max(1, karte.max || 10);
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
    const lage = karte.stationen[String(teil.length)] || [];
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
    return '<div class="kstueck" data-stueck="' + k + '" style="aspect-ratio:1 / ' + (karte.seite || 1.79) + '">' +
      '<img class="kbild tag" src="karten/' + esc(karte.tag) + '" alt="" aria-hidden="true" loading="lazy" decoding="async">' +
      '<img class="kbild nacht" src="karten/' + esc(karte.nacht) + '" alt="" aria-hidden="true" loading="lazy" decoding="async">' +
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
  k.innerHTML = symbol('ziel') + '<span>' + esc(t('quest.titel')) + '</span>' +
    qs.map(q => '<i class="' + (questFertig(q) ? 'voll' : '') + '"></i>').join('');
  k.setAttribute('aria-label', t('quest.titel') + ' ' + fertig + '/' + qs.length);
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
function karteBlattZu(){ return blattZu() || sektionenZu(); }
/* Ansichtswechsel (showView): Wer aus dem offenen Sektionsblatt ein Level
   oder den Sprung-Test startet, kommt danach wieder ins Blatt, an dieselbe
   Stelle der Liste - wie frueher zurueck in die Liste (pfadStelle). Nur
   auf dem Weg aus Level oder Sprung-Test; von anderswo bleibt es zu. */
let sektionenStelle = null, karteVon = '', sektionenNachher = null;
function karteAnsicht(id){
  const b = $('sektionsBlatt'), von = karteVon;
  karteVon = id;
  blattZu();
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
  const heute = new Date(); heute.setHours(12, 0, 0, 0);
  const mo = new Date(heute); mo.setDate(heute.getDate() - ((heute.getDay() + 6) % 7));
  let fmt; try{ fmt = new Intl.DateTimeFormat(SPRACHE, {weekday: 'short'}); }catch(e){ fmt = new Intl.DateTimeFormat('en', {weekday: 'short'}); }
  const woche = [0, 1, 2, 3, 4, 5, 6].map(k => {
    const d = new Date(mo); d.setDate(mo.getDate() + k);
    const key = dayKey(d), istHeute = key === today();
    const art = days.has(key) ? 'v' : (frost.has(key) ? 'f' : (istHeute ? 'hz' : ''));
    return '<div class="' + art + '">' + esc(fmt.format(d).replace(/\.$/, '')) + '</div>';
  }).join('');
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

$('karteBand').addEventListener('click', sektionenAuf);
$('heuteKnopf').addEventListener('click', heuteAuf);
$('kopfFlamme').addEventListener('click', flammeAuf);
$('sektionsZu').addEventListener('click', sektionenZu);
$('sektionsBlatt').addEventListener('click', e => { if(e.target === $('sektionsBlatt')) sektionenZu(); });
kartenHolen();   // gleich beim Laden, damit die Karte beim ersten Zeichnen schon da ist

var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
