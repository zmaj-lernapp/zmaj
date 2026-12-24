/* =================== STARTSEITE =================== */
/* Zurueck aus einem Level soll dort landen, wo man im Lernpfad war, sonst
   scrollt man in einer langen Sektion nach jedem Zurueck neu hinunter
   (Pruefbericht 1.3, G11). openLevel() merkt sich die Stelle, und sie gilt
   einmal, nur auf dem Weg aus dem Level. Von anderswo oeffnet der Pfad
   weiterhin oben, siehe LERNPFAD. */
let pfadStelle = 0;
function showHome(){
  uhrAus();
  if(anmeldungSperre()) return;     // Pflicht-Anmeldung, 28.10.2026
  const stelle = homeMode === 'words' && sichtbar('levelView') ? pfadStelle : 0;
  pfadStelle = 0;
  /* Die Mindesthoehe aus stufeWaehlen() nur behalten, wenn es gleich an die
     alte Stelle zurueckgeht - sonst oeffnet die Startseite oben, und ein
     kurzer Reiter braucht keinen leeren Bildschirm darunter. */
  if(!stelle) $('wordsHome').style.minHeight = '';
  $('storiesHome').style.minHeight = '';   // ebenso aus geschStufeWaehlen()
  showView('pfad'); setzeZurueck('', null);
  $('modeWords').setAttribute('aria-selected', homeMode==='words'); $('modeStories').setAttribute('aria-selected', homeMode==='stories');
  $('modeTopf').setAttribute('aria-selected', homeMode==='topf');
  $('wordsHome').style.display = homeMode==='words' ? 'block' : 'none';
  $('storiesHome').style.display = homeMode==='stories' ? 'block' : 'none';
  /* '' statt 'block' seit 2.0 (18.12.2026): der Stil legt die drei Kacheln
     in ein Raster (karta.css, #topfHome), das 'block' ueberschriebe */
  $('topfHome').style.display = homeMode==='topf' ? '' : 'none';
  erfolgeNachreichen();   // Erfolge (13.11.2026): still nachtragen, vor der Leiste in renderHero()
  renderHero(); renderLives();
  if(homeMode==='words') showPath(); else if(homeMode==='topf') showTopf(); else showStoryPath();
  serieKarte(); karteModus();   // Design 1.6: Serienkarte, Feste, Liste oder Karte
  reiterEng();
  einstufungAnbieten();
  kartenNachreichen();
  if(einstufungBereit) agbHinweis();
  if(stelle) window.scrollTo({top: stelle, behavior: 'instant'});
  else if(homeMode === 'words') karteZurStation();
}
/* Die drei Namen in der Leiste unten ganz zeigen (24.12.2026). Bei grosser
   Systemschrift schnitt der Stil sie mit "..." ab, schon bei 130 % etwa
   "Læringssporet" (Durchsicht, Fund 9). Umbrechen hilft einem einzelnen Wort
   nicht, also wird die Schrift so weit kleiner, dass das laengste passt -
   in allen dreien gleich. Bei normaler Schrift aendert sich nichts. */
function reiterEng(){
  if(!skripteDa) return;      // die Schrift kann vor den letzten Skripten da sein
  const namen = [...document.querySelectorAll('#pfad > .mode button [data-t]')];
  namen.forEach(n => { n.style.fontSize = ''; });
  if(!sichtbar('pfad')) return;
  let faktor = 1;
  namen.forEach(n => {
    /* Zwei Messungen, jede fuer sich verglichen: auf Tablets ist die Seite
       vergroessert (GROSS), und nur die Rechtecke zaehlen das mit. */
    if(!n.clientWidth) return;
    const g = document.createRange(); g.selectNodeContents(n);
    const platz = n.getBoundingClientRect().width, text = g.getBoundingClientRect().width;
    if(text > platz + .1) faktor = Math.min(faktor, platz / text);
    if(n.scrollWidth > n.clientWidth) faktor = Math.min(faktor, n.clientWidth / n.scrollWidth);
  });
  if(faktor < 1) namen.forEach(n => { n.style.fontSize = Math.floor(11 * faktor * .98 * 10) / 10 + 'px'; });
}
window.addEventListener('resize', reiterEng);
if(document.fonts){
  document.fonts.ready.then(reiterEng);
  if(document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', reiterEng);
}
/* Der Laden ist keine Lernsache, deshalb steht er oben bei Profil und
   Einstellungen und nicht in der Reiterleiste. */
function showLaden(){
  uhrAus();
  if(anmeldungSperre()) return;
  /* Seit dem 14.12.2026 steht die ganze Kopfleiste auch im Laden, mit der
     Flamme (Ajdin: "Beim laden sieht man die streak nicht"). Ein Tipp auf
     die Muenzen oder auf "Im Laden" in den Blaettern von Flamme und Herz
     fuehrt dann aus dem Laden in den Laden: der Weg zurueck bleibt, wie er
     war - sonst fuehrte Zurueck nach Profil -> Laden -> Muenzen nicht mehr
     ins Profil, sondern auf die Startseite. */
  const schonDa = sichtbar('shopView');
  showView('shopView'); $('kopfLeiste').style.display='';
  ladenOffen = false;
  if(!schonDa) setzeZurueck(t('btn.zurueck'), showHome);
  $('tag').textContent = t('laden.titel');
  if(ladenZiel) ladenReiter = 'vorrat';
  renderLaden();
  ladenHinZiel();
}
$('modeWords').addEventListener('click', ()=>{ homeMode='words'; showHome(); });
$('modeStories').addEventListener('click', ()=>{ homeMode='stories'; showHome(); });
$('modeTopf').addEventListener('click', ()=>{ homeMode='topf'; showHome(); });
$('btnShop').addEventListener('click', async ()=>{
  if(!await lektionDarfWeg()) return;
  await saveProgress(); showLaden();
});
$('btnBack').addEventListener('click', ()=>{ if(backTarget) backTarget(); });
$('muenzBar').addEventListener('click', ()=>{ $('btnShop').click(); });

/* =================== LERNPFAD =================== */
/* Der Pfad sprang frueher beim Oeffnen zur aktuellen Lektion. Das kam aus
   der Zeit vor dem Knopf "Weitermachen" oben, der genau dorthin fuehrt.
   Jetzt oeffnet der Pfad oben und bleibt dort - showView() setzt ohnehin
   window.scrollTo(0), gespart wird also nicht das Scrollen an sich,
   sondern der Sprung mitten in die Liste hinein.
   Ajdin am 29.09.2026: "braucht die app nicht zur aktuellsten stelle
   springen". */
/* ---- Die Reiterleiste (13.11.2026) ----
   Der Pfad oeffnet sich in dem Reiter, in dem Weitermachen steht
   (reiter.md). Tippt man einen anderen an, bleibt der stehen - bis
   Weitermachen selbst in einen anderen Reiter wandert, etwa nach dem
   letzten Level von A1: dann zeigt der Pfad wieder dorthin. Gemerkt wird
   das nur fuer diesen Start, wie die offene Sektion. */
let stufeGewaehlt = null;   // {st, bei}: gewaehlt, als Weitermachen in "bei" stand
function angezeigteStufe(){
  const jetzt = stufeVon(firstOpen());
  return (stufeGewaehlt && stufeGewaehlt.bei === jetzt && STUFEN.indexOf(stufeGewaehlt.st) >= 0)
    ? stufeGewaehlt.st : jetzt;
}
/* Die Sektion, die in einem Reiter beim Hineinschauen offen ist: im
   Reiter von Weitermachen dessen Sektion, sonst die mit dem ersten offenen,
   nicht bestandenen Level. Ist dort nichts zu tun (fertig oder zu), sind
   alle zugeklappt. */
function laufendeSektion(st){
  const next = firstOpen();
  if(CATEGORIES[next] && stufeVon(next) === st) return CATEGORIES[next].sektion;
  const k = reiterLevel(st).find(i => isUnlocked(i) && !passed.has(CATEGORIES[i].id));
  return k === undefined ? '' : CATEGORIES[k].sektion;
}
/* Wie weit ein Reiter ist: bald (noch keine Level), fertig, offen oder zu.
   Offen ist er, sobald die Kette sein erstes Level erreicht (inDerKette).
   Ein angefangenes Level (levelAngefangen) bleibt trotzdem offen, macht
   aber nicht den ganzen Reiter auf: wer in A1 lernt und in "Kueche & Bad"
   schon Woerter kennt, sieht A2 zu, mit Sprung-Test, und kommt in
   "Kueche & Bad" trotzdem hinein. */
function stufeStand(st){
  const L = reiterLevel(st);
  if(!L.length) return {art: 'bald', done: 0, n: 0};
  const done = L.filter(i => passed.has(CATEGORIES[i].id)).length;
  const art = done === L.length ? 'fertig' : (inDerKette(L[0]) ? 'offen' : 'zu');
  return {art, done, n: L.length};
}
/* Ein Tipp auf einen Reiter wechselt nur, was darunter steht - die Leiste
   selbst bleibt genau da, wo der Finger sie getroffen hat. Ajdin am
   14.11.2026: "wenn man auf B1 zb tippt dann springt das bild so komisch
   wieder nach oben mach das raus".
   Warum es sprang: showPath() leert erst die Sektionen. Fuer einen Augenblick
   ist die Seite kuerzer als der Bildschirm, der Browser klemmt die Stelle
   auf 0, und als die neuen Sektionen dastanden, stand man oben. In einen
   kurzen Reiter (C1 "kommt bald", ein Reiter mit allen Sektionen zu) ginge
   es auch ohne das Leeren nicht anders: die Seite reichte nicht bis dahin.
   Deshalb wie bei sektionAufklappen(): Lage der Leiste vorher merken, und
   damit die Stelle erreichbar bleibt, bekommt #wordsHome eine Mindesthoehe -
   ab der Leiste ein Bildschirm abzueglich ihrer Lage. Ganz oben (scrollY 0)
   braucht es keine, die Stelle 0 gibt es immer. Danach um den Rest
   nachscrollen, ohne Fahrt (behavior 'instant'). Alles in einem Zug vor
   dem naechsten Bild, es ruckelt nichts. Die Mindesthoehe bleibt stehen,
   bis wieder ein Reiter gewaehlt wird oder die Startseite neu aufgeht
   (showHome); vorher wegnehmen hiesse, die Seite springt doch noch. */
function stufeWaehlen(st){
  /* Design 1.6: die Leiste ueber den Bildkarten der Startseite. Die zweite
     im Blatt mit der alten Liste gibt es seit dem 14.12.2026 nicht mehr. */
  leisteStehenLassen($('stufenLeiste'), $('wordsHome'), () => {
    stufeGewaehlt = {st, bei: stufeVon(firstOpen())};
    offeneSektion = laufendeSektion(st);
    showPath();
    sektionsFarbe();
  });
}
/* Seit dem 17.11.2026 haben die Geschichten dieselbe Leiste
   (geschStufeWaehlen), darum steht das Festhalten hier fuer beide: feld
   ist der Bereich unter der Leiste, neuZeichnen() zeichnet ihn neu. */
function leisteStehenLassen(leiste, feld, neuZeichnen){
  /* In Bildschirmpunkten, wie scrollBy und innerHeight - siehe rectFaktor() */
  const oben = () => leiste.getBoundingClientRect().top * rectFaktor();
  const vorher = (leiste && leiste.offsetParent) ? oben() : null;
  if(feld){
    feld.style.minHeight = '';
    /* innen: was im Bereich ueber der Leiste steht (bei den Geschichten
       seit 1.6 Festgruss und Weitermachen), sonst reichte die Hoehe nicht */
    const innen = vorher !== null ? (leiste.getBoundingClientRect().top - feld.getBoundingClientRect().top) * rectFaktor() : 0;
    if(vorher !== null && innerHeight > 0 && window.scrollY > 0)
      feld.style.minHeight = Math.ceil(Math.max(0, innerHeight - vorher + innen) / GROSS) + 'px';
  }
  neuZeichnen();
  if(vorher !== null){
    const versatz = oben() - vorher;
    if(Math.abs(versatz) > 0.5) scrollBy({top: versatz, behavior: 'instant'});
  }
}
/* Die Knoepfe einer Reiterleiste. stand(st) liefert {art, done, n} wie
   stufeStand(), waehlen(st) kommt beim Antippen. Seit dem 17.11.2026 auch
   fuer die Geschichten (geschStand, geschStufeWaehlen): dieselben Klassen,
   dieselben Texte, dasselbe Einpassen. */
function reiterKnoepfe(leiste, stufe, stand, waehlen){
  leiste.setAttribute('aria-label', t('reiter.leiste'));
  leiste.innerHTML = STUFEN.map(st => {
    const s = stand(st), an = st === stufe;
    /* Der Stand kurz als "11/31" (Pruefung vom 13.11.2026, siehe Stil
       .reiterleiste .sz); vorgelesen wird der ganze Satz. */
    /* Das Wort hinter dem Zeichen steht in .wort: passt die Zeile auch
       klein nicht, bleibt nur das Zeichen (reiterLeisteEinpassen). */
    const zeile = s.art === 'fertig' ? '✓<span class="wort"> ' + esc(t('reiter.fertig')) + '</span>'
                : s.art === 'offen'  ? s.done + '<span class="wort">/' + s.n + '</span>'
                : s.art === 'zu'     ? symbol('schloss') + '<span class="wort"> ' + esc(t('reiter.zu')) + '</span>'
                :                      esc(t('reiter.bald'));
    const sagt = st + ', ' + (s.art === 'fertig' ? t('reiter.fertig')
                            : s.art === 'offen'  ? t('reiter.stand', {done: s.done, n: s.n})
                            : s.art === 'zu'     ? t('reiter.zu') : t('reiter.bald'));
    const balken = s.n ? '<span class="sb"><i style="width:' + Math.round(s.done / s.n * 100) + '%"></i></span>' : '';
    return '<button type="button" role="tab" class="' + s.art + '" data-stufe="' + st + '" aria-selected="' + an + '"' +
           ' aria-label="' + esc(sagt) + '">' +
           '<span class="st">' + st + '</span><span class="sz"><span class="szi">' + zeile + '</span></span>' + balken + '</button>';
  }).join('');
  leiste.querySelectorAll('button').forEach(b => b.addEventListener('click', () => waehlen(b.dataset.stufe)));
  reiterLeisteEinpassen(leiste);
}
/* Zweite Pruefung vom 13.11.2026: bei 320 px oder grosser Systemschrift
   endete der Stand trotz der Kurzform in Puenktchen - "112/1…", "🔒 lock…",
   "binnenk…", genau die abgeschnittenen Zahlen, die die erste Pruefung
   verhindern sollte. Darum je Reiter messen, wie kaufkastenEinpassen():
   passt die Zeile nicht, wird sie in halben Pixeln kleiner, hoechstens
   bis 7 px. Reicht das nicht, zeigen "fertig" und "zu" nur ihr Zeichen
   (✓ bzw. Schloss) und "offen" nur die Zahl der bestandenen Level - der
   Balken darunter zeigt den Anteil, und der ganze Satz steht im
   aria-label. Abgeschnitten wird so nie eine Zahl. "Bald" hat kein
   Zeichen; dafuer ist das laengste Wort kurz (nl "volgt" statt
   "binnenkort", das bei 320 px und 130 % auch mit 7 px nicht passte).
   Gemessen wird am inneren .szi, nicht mit scrollWidth: das ist auf ganze
   Pixel gerundet und uebersah 45,7 px Text in 44,8 px.
   Mit grosser Systemschrift liefert getComputedStyle die schon
   vergroesserte Schrift; die Schleife sucht trotzdem die groesste, die
   passt, sie braucht nur ein paar Schritte mehr.
   Eine versteckte Leiste misst nichts; die Schrift laedt nach und das
   Handy wird gedreht, darum auch bei fonts.ready und resize. */
function reiterLeisteEinpassen(el){
  /* Ohne Leiste (resize und fonts.ready geben ein Ereignis oder nichts mit)
     beide, Lernpfad und Geschichten - gemessen wird nur die sichtbare. */
  const leisten = (el && el.nodeType === 1) ? [el] : [$('stufenLeiste'), $('geschReiter')];
  leisten.forEach(leiste => { if(leiste && leiste.offsetParent) leisteEinpassen(leiste); });
}
function leisteEinpassen(leiste){
  leiste.querySelectorAll('.sz').forEach(sz => {
    const innen = sz.querySelector('.szi'); if(!innen) return;
    sz.style.fontSize = ''; sz.classList.remove('nurzeichen');
    const zuBreit = () => innen.getBoundingClientRect().width > sz.getBoundingClientRect().width + 0.01;
    const kleiner = () => {
      let px = parseFloat(getComputedStyle(sz).fontSize) || 11;
      while(zuBreit() && px > 7){ px = Math.max(7, px - 0.5); sz.style.fontSize = px + 'px'; }
    };
    kleiner();
    if(zuBreit() && sz.querySelector('.wort')){ sz.style.fontSize = ''; sz.classList.add('nurzeichen'); kleiner(); }
  });
}
window.addEventListener('resize', reiterLeisteEinpassen);
if(document.fonts) document.fonts.ready.then(reiterLeisteEinpassen);
/* Der Lernpfad. Bis zum 14.12.2026 zeichnete er hier noch die alte Liste
   (Stand, Reiterleiste, Karte mit dem Sprung-Test und alle Sektionen mit
   ihren Leveln) fuer das Blatt auf der Karte. Das Blatt ist weg (Ajdin:
   "die soll raus dafür ist ja die neue Welt ja gebaut worden um das zu
   ersetzen"); Reiter, Sprung-Test und Sektionen zeichnet karteZeichnen()
   auf der Startseite (sektionKartenZeichnen) und auf der Karte. */
function showPath(){
  $('tag').textContent=t('app.tag');
  const stufe = angezeigteStufe();
  /* Beim Zahnarzt: eine eigene Sektion am Ende, nur wenn freigeschaltet, im
     Reiter, in dem gerade gelernt wird (karteSektionen) */
  const sektionenHier = karteSektionen(stufe);
  /* Beim ersten Zeichnen ist die Sektion offen, in der gerade gelernt wird.
     Danach bleibt die stehen, die der Nutzer gewaehlt hat - auch nach einer
     Lektion. Erst wenn es sie nicht mehr gibt, faellt es zurueck - seit den
     Reitern auch, wenn sie in einem anderen Reiter steht. Auf der Karte
     zaehlt die Sektion der Karte, auch in einem anderen Reiter. */
  const aufKarte = karteOffen && weltSektionen().some(x => x.s.id === offeneSektion);
  if(!aufKarte && (offeneSektion === null || (offeneSektion && !sektionenHier.some(s => s.id === offeneSektion))))
    offeneSektion = laufendeSektion(stufe);
  karteZeichnen();     // Design 1.6: Bildkarten der Startseite und die Weltkarte (js/karte.js)
  geschenkNachreichen();
}

var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
