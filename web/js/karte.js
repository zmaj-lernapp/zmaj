/* =================== KARTE (Design 1.6, Stufe 1) =================== */
/* Die Startseite als gemalte Karte (Entwurf "A Karta", Ajdin 10.12.2026),
   seit dem 12.12. eine einzige Weltkarte ueber alle Reiter (weiter unten,
   "Stufe 3b"). Darueber das Band "A1 Name 4/10" fuer die Stelle, an der
   man gerade ist; oben in der Kopfleiste Herz, Muenzen und Flamme, unten
   Weitermachen und die Reiter.

   Die alte Liste der Sektionen (Reiterleiste, Sprung-Test, Level) stand
   bis zum 14.12.2026 in einem Blatt, das Band und Schilder oeffneten. Sie
   ist weg, die Karte ersetzt sie (Ajdin: "dafür ist ja die neue Welt ja
   gebaut worden um das zu ersetzen"). Reiter und Sprung-Test stehen auf
   der Startseite (sektionKartenZeichnen) und auf den Schildern der Karte. */
/* Jede Sektion ihr eigener Ort (Ajdin 11.12.: "jede sektion ein eigenes
   bild"): gezaehlt ueber alle Reiter, A1 Sektion 1 ist w1, B2 Sektion 9 w27. */
function karteNr(sid){
  const alle = ['A1', 'A2', 'B1', 'B2', 'C1'].flatMap(st => reiterSektionen(st) || []);
  const i = Math.max(0, alle.findIndex(x => x.id === sid));
  return (i % 27) + 1;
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

/* =========== Stufe 3b (12.12.2026): eine Weltkarte =========== */
/* Ajdin 12.12.: "es soll nur eine karte sein die immer weiter geht ohne
   abbruch wie bei candy crush". Erst eine Welt aus 27 Einzelbildern
   (karten/welt, bis v16e), seit dem Abend des 12.12. ein durchgehend
   gemaltes Band je Reiter (karten/band, siehe bandStuecke weiter unten).
   Die Startseite zeigt die Sektionen als Bildkarten, ein Tipp oeffnet die
   Karte an dieser Stelle. Braucht eine Sektion mehr Platz als ihre Stuecke,
   folgen dieselben noch einmal; je Stueck hoechstens 9 Level. */
let WELT = null, weltLaden = null, weltVersuche = 0, weltSchluessel = '';
function weltHolen(){
  if(!weltLaden && weltVersuche < 4){
    weltVersuche++;
    weltLaden = fetch('karten/band/band.json', {cache: 'no-cache'})
      .then(r => r.ok ? r.json() : null)
      .then(d => { WELT = d && d.stuecke && d.plan ? d : null; if(!WELT) throw new Error('band.json');
        weltSchluessel = ''; if(sichtbar('pfad')) karteZeichnen(); })
      .catch(() => { WELT = null; weltLaden = null; if(weltVersuche < 4) setTimeout(() => { if(!WELT && sichtbar('pfad')) karteZeichnen(); }, 1500); });
  }
  return weltLaden;
}
/* Die Sektionen in Wegrichtung: A1 Sektion 1 zuerst. Der Zahnarzt haengt
   an dem Reiter, in dem gerade gelernt wird (wie in showPath). */
function weltSektionen(){
  const aus = [];
  STUFEN.forEach(st => {
    const liste = karteSektionen(st);
    liste.forEach((s, si) => {
      const levels = karteLevel(s);
      if(levels.length) aus.push({s, st, si, levels, erste: si === 0});
    });
  });
  return aus;
}
/* Eine Linie (Punkte in Prozent, unten nach oben) an der Stelle f (0..1)
   ihrer Laenge. seite: Hoehe durch Breite, damit hoch und quer gleich
   zaehlen. */
function wegPunkt(weg, f, seite){
  const d = [0];
  for(let k = 1; k < weg.length; k++)
    d.push(d[k - 1] + Math.hypot(weg[k][0] - weg[k - 1][0], (weg[k][1] - weg[k - 1][1]) * seite));
  const ziel = f * d[d.length - 1];
  let k = 1; while(k < d.length - 1 && d[k] < ziel) k++;
  const a = weg[k - 1], b = weg[k], t0 = d[k] - d[k - 1] ? (ziel - d[k - 1]) / (d[k] - d[k - 1]) : 0;
  return [a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, k];
}
/* m Stationen auf einem Weg zwischen 16 % und 88 % seiner Laenge. Gleiche
   Abstaende auf dem Weg reichten nicht: in Kehren lagen zwei Kreise fast
   aufeinander. Darum der groesste Abstand in Luftlinie, bei dem alle m
   noch passen (halbiert gesucht). */
function weltPlaetze(weg, m, seite, von, bis){
  von = von == null ? 0.16 : von; bis = bis == null ? 0.88 : bis;
  /* Nur wo wirklich Sand ist: an Fluessen, Bruecken und Burgen unterbricht
     das Bild den Weg, dort lagen Kreise auf dem Wasser (weg.aus, gemessen
     mit weg_messen.py, 13.12.2026) */
  const aus = weg.aus || new Set();
  const frei = p => !aus.has(p[2]) && !aus.has(p[2] - 1);
  const N = 300, alle = [];
  for(let k = 0; k <= N; k++) alle.push(wegPunkt(weg, von + (bis - von) * k / N, seite));
  const gut = alle.filter(frei);
  if(m === 1){ const mitte = wegPunkt(weg, (von + bis) / 2, seite);
    return [frei(mitte) || !gut.length ? mitte : gut.reduce((a, c) => Math.abs(c[1] - mitte[1]) < Math.abs(a[1] - mitte[1]) ? c : a)]; }
  const pts = gut.length >= m * 3 ? gut : alle;
  const weit = (a, c) => Math.hypot(a[0] - c[0], (a[1] - c[1]) * seite);
  const legen = D => { const aus = [pts[0]];
    for(const p of pts){ if(weit(p, aus[aus.length - 1]) >= D){ aus.push(p); if(aus.length === m) break; } }
    return aus; };
  let lo = 0, hi = 100;
  for(let r = 0; r < 18; r++){ const mid = (lo + hi) / 2; if(legen(mid).length === m) lo = mid; else hi = mid; }
  return legen(lo);
}
/* Seit dem 12.12.2026 abends ein durchgehendes Band je Reiter (Ajdin:
   "am ende eines weges wird es duenn dann direkt wieder breit ... es muss
   ein perfekter uebergang geben" und "lass am besten vielleicht A2 A1 B1
   usw getrennt bei der karte"). Gemini hat jedes Stueck aus dem oberen Rand
   des vorigen weitergemalt (Release/Design_1.6/skripte/strip_malen.py), so
   gibt es keine Naht. karten/band/band.json (band_bauen.py) sagt, welches
   Stueck zu welcher Sektion gehoert (plan: Sektion 1 bis 27 wie karteNr),
   wo der Weg laeuft (ueber das ganze Band gemessen) und welche Stuecke es
   nachts und im Winter gibt. */
function bandStuecke(nr){
  const ks = [];
  WELT.plan.forEach((s, k) => { if(s === nr) ks.push(k); });
  return ks;
}
/* Die Stuecke einer Sektion der Karte. Der Zahnarzt steht oben am Reiter, der
   gerade dran ist, und hat dort sein eigenes Stueck, aus dem obersten des
   Reiters weitergemalt (13.12.2026: in A1 stand vorher ein Stueck aus A2).
   Fehlt es noch, wie bisher das Stueck von Sektion 9. */
function weltStuecke(s, st){
  if(ZA && s === ZA.sektion){
    const k = WELT.za && WELT.za[st];
    return k != null ? [k] : bandStuecke(9);
  }
  return bandStuecke(karteNr(s.id));
}
/* Schnee nur, wenn jedes Stueck des Reiters seinen Winter hat - eine halb
   verschneite Karte sah aus wie vergessen. Je Reiter, damit ein Reiter mit
   fertigen Winterbildern nicht auf den letzten warten muss. */
let weltStufeJetzt = '';
function weltWinter(stufe){
  if(festHeute() !== 'weihnachten' || !WELT) return false;
  const st = stufe || weltStufeJetzt || stufeVon(firstOpen());
  const ks = [];
  weltSektionen().filter(x => x.st === st).forEach(x => ks.push(...weltStuecke(x.s, x.st)));
  const da = (WELT.arten || {}).winter || [];
  return ks.length > 0 && ks.every(k => da.indexOf(k) >= 0);
}
function weltDunkel(){
  const th = document.documentElement.dataset.theme;
  return th === 'dark' || (th !== 'light' && !!(window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches));
}
function weltVariante(){ return weltWinter() ? 'winter' : (weltDunkel() ? 'nacht' : 'tag'); }
function bandNacht(k){ return ((WELT.arten || {}).nacht || []).indexOf(k) >= 0; }
function weltWeg(k, st, variante){
  let feld = 'weg';
  if(variante === 'winter' && st.wegWinter) feld = 'wegWinter';
  else if(variante === 'nacht' && st.wegNacht && bandNacht(k)) feld = 'wegNacht';
  const weg = st[feld];
  if(!weg.aus) weg.aus = new Set(st[feld + 'Aus'] || []);
  return weg;
}
function weltBilder(k){
  const q = 'karten/band/', n = '/c' + k + '.webp';
  /* Winter gilt Tag und Nacht (nachts im CSS abgedunkelt). Fehlt ein
     gemaltes Nachtbild, dunkelt das CSS das Tagbild ab (.ersatz). */
  if(weltWinter()) return '<img class="kbild winter" src="' + q + 'winter' + n + '" alt="" aria-hidden="true" loading="lazy" decoding="async">';
  const nacht = bandNacht(k);
  return '<img class="kbild tag" src="' + q + 'tag' + n + '" alt="" aria-hidden="true" loading="lazy" decoding="async">' +
    '<img class="kbild nacht' + (nacht ? '' : ' ersatz') + '" src="' + q + (nacht ? 'nacht' : 'tag') + n + '" alt="" aria-hidden="true" loading="lazy" decoding="async">';
}
/* Welcher Reiter auf der Karte steht: der der geoeffneten Sektion */
let karteStufe = '';
function karteZeichnen(){
  const feld = $('karteFeld'), band = $('karteBand');
  if(!feld || !band || !CATEGORIES.length) return;
  heuteZeichnen();
  sektionKartenZeichnen();
  if(!WELT){ weltHolen(); return; }
  const next = firstOpen();
  const zaNext = CATEGORIES.length + zaLevel().findIndex(c => !passed.has(c.id));
  const alle = weltSektionen();
  const stufe = alle.some(x => x.st === karteStufe) ? karteStufe : stufeVon(next);
  const sek = alle.filter(x => x.st === stufe);
  weltStufeJetzt = stufe;
  /* Nur neu zeichnen, wenn sich etwas geaendert hat - die Karte ist lang */
  const variante = weltVariante();
  const schluessel = [stufe, next, zaNext, passed.size, festHeute(), variante, sek.length, ALLE_FREI ? 1 : 0, sek.map(x => x.levels.filter(l => isUnlocked(l.i)).length).join(',')].join('|');
  if(schluessel === weltSchluessel && feld.children.length){ weltBandZeichnen(); return; }
  weltSchluessel = schluessel;
  const anfang = WELT.anfang || [];
  const teile = [];
  sek.forEach(x => {
    let ks = weltStuecke(x.s, x.st);
    if(!ks.length) ks = [0];
    /* Mehr Level, als die gemalten Stuecke fassen: dieselben noch einmal */
    const n = Math.max(ks.length, Math.ceil(x.levels.length / 9));
    let rest = x.levels.slice();
    for(let j = 0; j < n; j++){
      const m = Math.ceil(rest.length / (n - j));
      teile.push({x, j, k: ks[j % ks.length], levels: rest.slice(0, m)}); rest = rest.slice(m);
    }
  });
  /* Der Reiter davor und danach, mit einem Ausschnitt ihrer Karte: wo
     oben, wo unten - beim naechsten Reiter sein erstes Stueck, beim
     vorigen sein oberstes (dort kommt man an). */
  const reihe = STUFEN.filter(st => alle.some(x => x.st === st));
  const danach = reihe[reihe.indexOf(stufe) + 1], davor = reihe.indexOf(stufe) > 0 ? reihe[reihe.indexOf(stufe) - 1] : '';
  const vorschau = (st, oben) => {
    const xs = alle.filter(y => y.st === st && !(ZA && y.s === ZA.sektion));
    const x = oben ? xs[xs.length - 1] : xs[0];
    const ks = x ? weltStuecke(x.s, x.st) : [], k = ks.length ? ks[oben ? ks.length - 1 : 0] : null;
    if(k == null) return '';
    const art = weltWinter(st) ? 'winter' : (weltDunkel() && bandNacht(k) ? 'nacht' : 'tag');
    return '<span class="kws-bild" style="background-image:url(\'karten/band/' + art + '/c' + k + '.webp\')" aria-hidden="true"></span>';
  };
  const pfeil = d => '<svg viewBox="0 0 24 24" width="22" height="22"><path d="' + d + '" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const zurueck = davor ? '<button type="button" class="kweiter-stufe kzurueck-stufe" data-stufe="' + davor + '">' +
    vorschau(davor, true) + '<span class="kws-stufe">' + esc(davor) + '</span>' +
    '<b>' + esc(t('karte.zurueck_stufe', {stufe: davor})) + '</b>' +
    '<span class="kws-pfeil" aria-hidden="true">' + pfeil('M12 5v13M6 13l6 6 6-6') + '</span></button>' : '';
  const html = teile.map((tl, z) => {
    const st = WELT.stuecke['c' + tl.k] || WELT.stuecke.c0;
    const seite = st.seite || 1.78;
    const m = tl.levels.length;
    /* Unten am ersten Stueck jeder Sektion steht ihr Schild, ueber die Naht
       hinweg. Darunter und darueber keine Station (Ajdin 12.12.: Schilder
       verdeckten Level). Das Schild ganz unten am Reiter steht im Bild, dort
       beginnen die Stationen noch etwas hoeher. Sonst laufen sie fast bis an
       die Naht - dort geht der Weg ja weiter. */
    const ueber = teile[z + 1];
    const von = z === 0 ? 0.24 : (tl.j === 0 ? 0.17 : 0.05);
    const bis = !ueber || ueber.j === 0 ? 0.9 : 0.95;
    const plaetze = m ? weltPlaetze(weltWeg(tl.k, st, variante), m, seite, von, bis) : [];
    const stationen = tl.levels.map(({c, i}, j) => {
      const d = passed.has(c.id), o = isUnlocked(i);
      const jetzt = !d && i === (i < CATEGORIES.length ? next : zaNext);
      const p = plaetze[j];
      const art = d ? 'fertig' : (jetzt ? 'jetzt' : (o ? 'offen' : 'zu'));
      const innen = d ? symbol('stern') : (o ? levelNummer(i) : symbol('schloss'));
      const sagt = c.label + ', ' + (d ? t('zustand.bestanden') : (jetzt ? t('zustand.jetzt') : (o ? t('zustand.offen') : t('zustand.gesperrt'))));
      return '<button type="button" class="station ' + art + '" data-i="' + i + '" style="left:' + p[0].toFixed(1) + '%;top:' + p[1].toFixed(1) + '%"' +
             ' aria-label="' + esc(sagt) + '">' + innen + '</button>';
    }).join('');
    /* Die Bilder stehen in einer eigenen Huelle (.kbilder), die Stationen
       daneben (14.12.2026). Vorher schnitt das Stueck selbst (overflow,
       Maske, content-visibility) die Kreise an seinem Rand ab, und das
       naechste Stueck malte sich darueber - auf Ajdins Fotos fehlte B2 41,
       88, 101 und vielen anderen die untere Haelfte. Jetzt liegen alle
       Stationen ueber allen Bildern. */
    const stueck = '<div class="kstueck' + (z === 0 ? ' unten' : '') + '" data-sid="' + esc(tl.x.s.id) + '" data-stufe="' + tl.x.st + '" data-k="' + tl.k + '"' +
      ' style="aspect-ratio:1 / ' + seite + '"><div class="kbilder">' + weltBilder(tl.k) + '</div>' + stationen + '</div>';
    /* Unter dem untersten Stueck geht die Karte gespiegelt weiter, bis hinter
       Weitermachen und die Reiter. Vorher stand dort eine leere Flaeche, in
       B2 nachts dunkel (Ajdin 12.12.). Ab A2 steht darauf der Weg zurueck
       zum Reiter davor (14.12.2026, Ajdin: "Lass es auch möglich sein das
       man auch in der welt zurück zum vorherigen gehen kann also von B1 zu
       A2 zb"). */
    const boden = z === 0 ? '<div class="kboden' + (zurueck ? ' mitzurueck' : '') + '"><div class="kboden-bild" aria-hidden="true" style="aspect-ratio:1 / ' + seite + '">' +
      weltBilder(tl.k) + '</div>' + zurueck + '</div>' : '';
    return stueck + (tl.j === 0 ? weltSchild(tl.x, z === 0) : '') + boden;
  });
  /* Ganz oben: der naechste Reiter, ein Tipp oeffnet seine Karte */
  const bald = STUFEN.filter(st => stufeStand(st).art === 'bald');
  let ende = '';
  /* Ajdin 12.12.: "der Button fuer weiter mit B2 sieht haesslich aus das
     mit gelb usw das muss schoener". Jetzt eine Karte wie die Sektionen auf
     der Startseite: ein Ausschnitt der naechsten Karte, ihr Name, ein Pfeil. */
  if(danach){
    const zu = stufeStand(danach).art === 'zu';
    ende = '<div class="kende"><button type="button" class="kweiter-stufe' + (zu ? ' zu' : '') + '" data-stufe="' + danach + '">' +
      vorschau(danach, false) + '<span class="kws-stufe">' + esc(danach) + '</span>' +
      '<b>' + esc(t('karte.weiter_stufe', {stufe: danach})) + '</b>' +
      '<span class="kws-pfeil" aria-hidden="true">' + (zu ? symbol('schloss') : pfeil('M12 19V6M6 11l6-6 6 6')) + '</span></button></div>';
  } else if(bald.length) ende = '<div class="kende"><div class="kbald"><span class="kws-stufe">' + esc(bald[0]) + '</span><b>' + esc(t('reiter.bald_titel', {stufe: bald[0]})) + '</b></div></div>';
  /* Der Drache steht auf der Karte: vor dem Neuzeichnen in Sicherheit bringen */
  const drache = $('zmajHome'), heim = document.querySelector('#pfad .obenreihe');
  if(drache && heim && feld.contains(drache)) heim.appendChild(drache);
  /* Der Weg laeuft von unten nach oben: das erste Level ganz unten */
  feld.innerHTML = ende + html.reverse().join('');
  feld.dataset.stufe = stufe;
  feld.querySelectorAll('.station').forEach(b => b.addEventListener('click', () => stationAntippen(b)));
  feld.querySelectorAll('.kschild').forEach(b => b.addEventListener('click', () => schildAntippen(b)));
  feld.querySelectorAll('.kweiter-stufe').forEach(b => b.addEventListener('click', () =>
    b.classList.contains('kzurueck-stufe') ? stufeZurueckAufKarte(b.dataset.stufe) : stufeAufKarte(b.dataset.stufe)));
  weltNachLayout();
  weltBandZeichnen();
}
/* Oben auf der Karte zum naechsten Reiter: seine Karte von unten */
function stufeAufKarte(st){
  if(stufeStand(st).art === 'zu'){ kurzMeldung(t('pfad.erst_stufe', {stufe: sprungVorher(st) || st})); return; }
  const x = weltSektionen().find(y => y.st === st);
  if(x) karteOeffnen(x.s.id);
}
/* Unten auf der Karte zurueck zum Reiter davor: seine Karte an ihrem oberen
   Ende, dort, wo man von ihm hergekommen ist (14.12.2026) */
function stufeZurueckAufKarte(st){
  const xs = weltSektionen().filter(y => y.st === st && !(ZA && y.s === ZA.sektion));
  if(xs.length) karteOeffnen(xs[xs.length - 1].s.id, 'oben');
}
/* Was erst mit fertigem Umbruch geht: Schilder von den Kreisen wegruecken
   und Zmaj neben seine Station stellen. Laeuft nach dem Zeichnen, beim
   Oeffnen der Karte und wenn sich die Breite aendert. Ist die Karte nicht
   zu sehen, misst es nichts - dann beim naechsten Mal. */
function weltNachLayout(){
  const feld = $('karteFeld');
  if(feld && feld.offsetParent) weltSchilderRuecken();
  weltDracheSetzen();
}
/* Schild und Kreis duerfen sich nie ueberdecken (14.12.2026: in A1 lag
   "Dinge zum Anfassen 0/4" ueber dem grossen gelben Kreis von Level 15).
   Das Schild steht mitten auf der Naht; liegt dort ein Kreis, rueckt es
   so wenig wie moeglich nach oben oder unten, bis 12 Punkte Luft sind
   (der weisse Ring um den Kreis liegt ausserhalb seines Rechtecks). */
function weltSchilderRuecken(){
  const feld = $('karteFeld'); if(!feld) return;
  const kreise = [...feld.querySelectorAll('.station')].map(b => b.getBoundingClientRect());
  const f = rectFaktor(), luft = 12 / f * GROSS;
  feld.querySelectorAll('.kschild').forEach(s => {
    s.style.removeProperty('--kschild-dy');
    const r = s.getBoundingClientRect();
    if(!r.width) return;
    const trifft = dy => kreise.some(k => k.left < r.right + luft && k.right > r.left - luft &&
                                          k.top < r.bottom + dy + luft && k.bottom > r.top + dy - luft);
    if(!trifft(0)) return;
    const schritt = 2 / f * GROSS;
    for(let n = 1; n <= 60; n++){
      for(const dy of [n * schritt, -n * schritt]){
        if(!trifft(dy)){ s.style.setProperty('--kschild-dy', (dy * f / GROSS).toFixed(1) + 'px'); return; }
      }
    }
  });
}
/* Zmaj steht wie eine Spielfigur neben der Station, die dran ist - mit
   Haut und Kostuem aus dem Laden. Ohne ihn auf der Startseite saehe man
   gekauftes Gold und Kostueme nirgends mehr (12.12.2026). */
function weltDracheSetzen(){
  const drache = $('zmajHome'), feld = $('karteFeld');
  /* Startseite mit den Bildkarten (13.12.2026): Zmaj steht auf dem Bild der
     Sektion, die dran ist - sonst saehe man ihn erst auf der Karte */
  if(!karteOffen){ dracheAufSektion(); return; }
  /* Nur bei dem Level, bei dem Weitermachen steht, und nur auf dessen Karte
     (14.12.2026). Vorher nahm er die erste gelbe Station - in A1 die des
     Zahnarzt-Teils - oder, wenn alles offen ist, die hoechste offene: in B2
     stand er dann ganz oben bei 129, halb unter der Blende. Ajdin: "ich
     finde es gut das zmaj da steht wo man gerade ist". Ist alles fertig,
     gibt firstOpen() das letzte Level, er steht dann bei ihm. */
  const i = firstOpen();
  const st = feld && feld.dataset.stufe === stufeVon(i) ? feld.querySelector('.station[data-i="' + i + '"]') : null;
  if(!drache) return;
  if(!st){ dracheHeim(); return; }
  const stueck = st.parentElement;
  drache.classList.remove('aufbild', 'aufziele', 'auffest'); drache.classList.add('aufkarte');
  if(drache.parentElement !== stueck) stueck.appendChild(drache);
  const x = parseFloat(st.style.left), y = parseFloat(st.style.top);
  const p = weltDracheStelle(stueck, st);
  drache.style.left = (p ? p[0] : (x < 50 ? x + 22 : x - 22)) + '%';
  drache.style.top = (p ? p[1] : y) + '%';
}
/* Wo Zmaj neben seiner Station steht, in Prozent des Stuecks: links oder
   rechts davon, so dass er keinen Kreis und kein Schild verdeckt und nicht
   ueber den Rand ragt. Gemessen in Punkten der Seite (offsetWidth), die
   Kreise ueber getBoundingClientRect - das rechnet die Lupe (html.gross)
   heraus. Ohne Umbruch (Karte versteckt) null. */
function weltDracheStelle(stueck, st){
  const W = stueck.offsetWidth, H = stueck.offsetHeight;
  if(!W || !H) return null;
  const sr = stueck.getBoundingClientRect(), k = W / sr.width;
  const imStueck = r => ({l: (r.left - sr.left) * k, r: (r.right - sr.left) * k, o: (r.top - sr.top) * k, u: (r.bottom - sr.top) * k});
  const feld = $('karteFeld');
  const kreise = [...feld.querySelectorAll('.station')].map(b => imStueck(b.getBoundingClientRect()));
  const schilder = [...feld.querySelectorAll('.kschild, .kweiter-stufe, .kbald')].map(b => imStueck(b.getBoundingClientRect()));
  const x = parseFloat(st.style.left) / 100 * W, y = parseFloat(st.style.top) / 100 * H;
  /* Zmaj ist 84 Punkte gross, die Fuesse stehen bei 86 % (translate im
     Stil): ueber dem Fusspunkt 72 Punkte, darunter 12 */
  const box = (cx, cy) => ({l: cx - 42, r: cx + 42, o: cy - 72, u: cy + 12});
  const frei = b => b.l >= 4 && b.r <= W - 4 && b.o >= (stueck.previousElementSibling && stueck.previousElementSibling.classList.contains('kende') ? 4 : -H) &&
    [...kreise, ...schilder].every(z => z.r + 4 <= b.l || z.l - 4 >= b.r || z.u + 4 <= b.o || z.o - 4 >= b.u);
  const seiten = x < W / 2 ? [1, -1] : [-1, 1];
  for(const dy of [0, 12, -12, 24, -24, 40, -40])
    for(const dx of [84, 96, 110, 126])
      for(const s of seiten){
        const cx = x + s * dx, cy = y + dy;
        if(frei(box(cx, cy))) return [cx / W * 100, cy / H * 100];
      }
  return null;
}
/* Auf der Startseite steht Zmaj ueber Weitermachen auf der Ziele-Leiste
   (Ajdin 12.12.2026: "mach zmaj ueber weitermachen knopf"); vorher stand
   er auf dem Bild der aktuellen Sektion und hing dort mitten im Bild */
/* Im Fest steht er immer im Festband (Ajdin 14.12.2026: "Wenn man die app
   öffnet steht zmaj auf die Ziele drauf geht man zb in den laden rein und
   geht wieder zurück ist zmaj im Kasten von sretni praznici"). Gefragt
   wurde body.dataset.fest - das setzt festSeite() erst nach festBand(),
   beim ersten Zeichnen nach dem Start war es also noch leer. Jetzt zaehlt
   das Fest selbst und ob sein Platz im Band schon da ist. */
function dracheAufSektion(){
  const fest = FESTE[festHeute()] ? document.querySelector('#pfad .festgruss .fzmaj') : null;
  const drache = $('zmajHome'), platz = fest || $('zmajPlatz');
  if(!drache || !platz) return;
  document.body.classList.toggle('zmajImFest', !!fest);
  drache.classList.remove('aufkarte', 'aufbild', 'aufziele', 'auffest'); drache.classList.add(fest ? 'auffest' : 'aufziele');
  drache.style.left = ''; drache.style.top = '';
  if(drache.parentElement !== platz) platz.appendChild(drache);
}
/* Vor dem Neuzeichnen von Karte oder Bildkarten in Sicherheit bringen */
function dracheHeim(){
  const drache = $('zmajHome'), heim = document.querySelector('#pfad .obenreihe');
  if(drache && heim && drache.parentElement !== heim){ drache.classList.remove('aufkarte', 'aufbild', 'aufziele', 'auffest'); heim.appendChild(drache); }
}
/* Das Schild am Anfang jeder Sektion: am Anfang eines Reiters gross mit
   dem Reiter, sonst nur Name und Stand. Ein noch zugesperrter Reiter
   bietet hier den Sprung-Test an. */
function weltSchild(x, ganzUnten){
  const fertig = x.levels.filter(l => passed.has(l.c.id)).length;
  const stand = x.erste ? stufeStand(x.st) : null;
  const zu = !x.levels.some(l => isUnlocked(l.i));
  const sprung = stand && stand.art === 'zu' && sprungVorher(x.st) && stufeStand(sprungVorher(x.st)).art !== 'zu';
  return '<div class="kgrenze' + (ganzUnten ? ' start' : '') + '"><button type="button" class="kschild' + (x.erste ? ' reiter' : '') + (zu ? ' zu' : '') + '" data-sid="' + esc(x.s.id) + '" data-stufe="' + x.st + '"' +
    ' aria-label="' + esc(x.s.label + ', ' + t('pfad.sektion_stand', {done: fertig, n: x.levels.length})) + '">' +
    (x.erste ? '<span class="kschild-stufe">' + esc(x.st) + '</span>' : '') +
    '<span class="kschild-name">' + esc(sektionKurz(x.s.label)) + '</span>' +
    '<span class="kschild-zahl">' + (zu ? symbol('schloss') : fertig + '/' + x.levels.length) + '</span>' +
    (sprung ? '<span class="kschild-sprung">' + esc(t('sprung.starten')) + '</span>' : '') + '</button></div>';
}
/* Ein Tipp aufs Schild (14.12.2026). Bis dahin oeffnete es ein Blatt mit
   der Liste aller Sektionen; das ist weg, Ajdin: "die soll raus dafür ist
   ja die neue Welt ja gebaut worden um das zu ersetzen". Bietet das Schild
   den Sprung-Test an, startet er gleich; sonst ruht die Karte am Anfang
   der Sektion, bei einer gesperrten mit der kurzen Meldung dazu. */
function schildAntippen(b){
  if(b.querySelector('.kschild-sprung')){ sprungVonKarte(b.dataset.stufe); return; }
  const sx = weltSektionen().find(y => y.s.id === b.dataset.sid);
  if(!sx) return;
  if(b.classList.contains('zu')) kurzMeldung(sektionZuText(sx));
  offeneSektion = sx.s.id;
  karteZuSektion(sx, true);
  weltBandZeichnen();
}
/* Der Sprung-Test von der Karte aus. Ohne Leben geht er nicht los (wie
   sprungStarten); statt des Hinweises in der alten Liste geht das Blatt
   mit den Herzen auf, dort gibt es die Wege zu einem neuen Leben. */
function sprungVonKarte(st){
  if(livesNow() === 0){ herzAuf(); return; }
  sprungStarten(st);
}
/* Was eine gesperrte Sektion sagt, auf der Startseite und auf der Karte */
function sektionZuText(sx){
  const text = sx.si > 0 ? t('pfad.sektion_gesperrt', {n: sx.si}).replace(/^\s*·\s*/, '') : t('reiter.zu_titel', {stufe: sx.st});
  return text.charAt(0).toUpperCase() + text.slice(1);
}
/* Das Band oben sagt, wo man auf der Karte gerade ist */
let bandSektion = '';
function weltSichtbar(){
  const st = [...document.querySelectorAll('#karteFeld .kstueck')];
  if(!st.length) return null;
  const mitte = innerHeight / 2 / rectFaktor();
  return st.find(s => { const r = s.getBoundingClientRect(); return r.top <= mitte && r.bottom >= mitte; }) ||
         (st[0].getBoundingClientRect().top > mitte ? st[0] : st[st.length - 1]);
}
function weltBandZeichnen(){
  const band = $('karteBand'); if(!band) return;
  const s0 = weltSichtbar();
  const sid = s0 ? s0.dataset.sid : (CATEGORIES[firstOpen()] || {}).sektion;
  const x = weltSektionen().find(y => y.s.id === sid);
  if(!x){ band.innerHTML = ''; return; }
  const fertig = x.levels.filter(l => passed.has(l.c.id)).length;
  const name = sektionKurz(x.s.label);
  /* Ohne Pfeil: das Band oeffnet seit dem 14.12.2026 nichts mehr */
  const html = '<span class="kstufe">' + esc(x.st) + '</span>' +
    '<b class="kname' + (name.length > 20 ? ' lang' : '') + '">' + esc(name) + '</b>' +
    '<span class="kzahl">' + fertig + ' / ' + x.levels.length + '</span>';
  if(band.dataset.html !== html){ band.innerHTML = html; band.dataset.html = html; }
  band.dataset.sid = x.s.id; band.dataset.stufe = x.st;
  band.setAttribute('aria-label', x.st + ', ' + name + ', ' + t('pfad.sektion_stand', {done: fertig, n: x.levels.length}));
  bandSektion = x.s.id;
}
/* Andere Breite (Handy gedreht, geteilter Bildschirm, Tablet mit oder ohne
   Lupe) oder die Schrift kam spaeter: Schilder und Zmaj neu ausrichten.
   Ihre Abstaende sind in Punkten gerechnet; nach dem Wechsel von 800 auf
   412 Punkte stand Zmaj sonst auf einem Kreis (Pruefung 14.12.2026). */
let weltBreite = innerWidth;
window.addEventListener('resize', () => {
  if(innerWidth === weltBreite) return;
  weltBreite = innerWidth;
  if(document.body.classList.contains('kartaKarte')) requestAnimationFrame(weltNachLayout);
});
if(document.fonts && document.fonts.ready) document.fonts.ready.then(() => {
  if(document.body.classList.contains('kartaKarte')) weltNachLayout();
});
let bandWartet = false;
window.addEventListener('scroll', () => {
  if(bandWartet || !document.body.classList.contains('kartaKarte')) return;
  bandWartet = true;
  requestAnimationFrame(() => { bandWartet = false; weltBandZeichnen(); });
}, {passive: true});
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
   Zeichnen - sonst springt die Seite unter dem Finger. Seit dem 14.12.2026
   die Station von Weitermachen (wie Zmaj), nicht mehr die erste gelbe:
   das konnte die des Zahnarzt-Teils sein. */
function karteZurStation(){
  const st = document.querySelector('#karteFeld .station[data-i="' + firstOpen() + '"]');
  if(!st || !st.offsetParent) return;
  const r = st.getBoundingClientRect(), f = rectFaktor(), sicht = karteSicht();
  const mitte = (r.top + r.bottom) / 2 * f;
  if(mitte < sicht.oben + 40 || mitte > sicht.unten - 40) window.scrollTo({top: Math.max(0, window.scrollY + mitte - (sicht.oben + sicht.unten) / 2), behavior: 'instant'});
}
/* Der freie Teil des Bildschirms ueber der Karte: unter dem Band, ueber
   Weitermachen. In Bildschirmpunkten wie scrollTo und innerHeight. */
function karteSicht(){
  const f = rectFaktor(), zeile = document.querySelector('#wordsHome .kbandzeile'), wk = $('weiterKnopf');
  const oben = zeile && zeile.offsetParent ? zeile.getBoundingClientRect().bottom * f : 130;
  /* Weitermachen steht fest (position:fixed), da ist offsetParent immer
     null - sichtbar ist er, wenn er eine Hoehe hat */
  const unten = wk && wk.getBoundingClientRect().height ? wk.getBoundingClientRect().top * f : innerHeight - 160 * GROSS;
  return {oben: Math.max(0, oben), unten: Math.min(innerHeight, unten)};
}
/* Die Karte so hinschieben, wie karteOeffnen() es beschreibt. anfang: immer
   der Anfang der Sektion (Tipp aufs Schild). Zweimal, weil das Band erst
   nach dem ersten Schieben oben klebt und dann woanders steht. */
function karteZuSektion(sx, anfang){
  const feld = $('karteFeld'); if(!feld || !sx) return;
  const L = sx.levels, fertig = L.filter(l => passed.has(l.c.id)).length;
  const next = firstOpen(), zaNext = CATEGORIES.length + zaLevel().findIndex(c => !passed.has(c.id));
  let ziel = null;
  if(!anfang && fertig > 0 && fertig < L.length){
    const l = L.find(l => !passed.has(l.c.id) && l.i === (l.i < CATEGORIES.length ? next : zaNext)) ||
              L.find(l => isUnlocked(l.i) && !passed.has(l.c.id));
    ziel = l ? feld.querySelector('.station[data-i="' + l.i + '"]') : null;
  }
  const schild = feld.querySelector('.kschild[data-sid="' + sx.s.id + '"]');
  const erste = L.length ? feld.querySelector('.station[data-i="' + L[0].i + '"]') : null;
  /* Die erste Sektion ab A2: darunter steht "Zurueck zu A1". Halb hinter
     Weitermachen sah das unordentlich aus, darum ganz hinunter - dann steht
     die Karte ueber dem Knopf und Schild und Level 1 darueber. */
  const zurueck = !ziel && sx.erste ? feld.querySelector('.kzurueck-stufe') : null;
  if(!ziel && !schild && !erste) return;
  const f = rectFaktor();
  const um = () => {
    const sicht = karteSicht();
    if(ziel){ const r = ziel.getBoundingClientRect(); return (r.top + r.bottom) / 2 * f - (sicht.oben + sicht.unten) / 2; }
    if(zurueck) return zurueck.getBoundingClientRect().bottom * f - (sicht.unten - 16 * GROSS);
    /* Der untere Rand von Schild und Level 1 steht 14 Punkte ueber Weitermachen */
    const u = Math.max(schild ? schild.getBoundingClientRect().bottom : -1e9, erste ? erste.getBoundingClientRect().bottom : -1e9) * f;
    return u - (sicht.unten - 14 * GROSS);
  };
  for(let n = 0; n < 3; n++){
    const d = um();
    if(Math.abs(d) < 1) break;
    window.scrollTo({top: Math.max(0, window.scrollY + d), behavior: 'instant'});
  }
}

/* ---- "Heute": die drei Tagesaufgaben als Punkte ---- */
function heuteZeichnen(){
  const k = $('heuteKnopf'); if(!k) return;
  if(!profil || !CATEGORIES.length){ k.hidden = true; return; }
  const qs = questsHeute(), fertig = qs.filter(questFertig).length;
  k.hidden = false;
  /* Die Ziele stehen offen da (Ajdin 13.12.: "mach die Ziele auf das man
     die wieder direkt sieht"), mit der gemalten Rolle statt der Zielflagge
     ("mach statt dieser Ziel Flagge von WhatsApp wieder was eigenes").
     Je Aufgabe eine Zeile mit Balken; erledigt ist sie gruen mit Haken. */
  k.innerHTML = '<div class="kz-kopf">' + symbol('ziele') + '<b>' + esc(t('karte.ziele')) + '</b><span class="kz-zahl">' + fertig + '/' + qs.length + '</span></div>' +
    '<ul class="kz-liste">' + qs.map(q => {
      const n = Math.min(questStand(q.id), q.ziel), ok = n >= q.ziel;
      const zZiel = q.min ? Math.round(q.ziel / 60) : q.ziel, zN = q.min ? Math.floor(n / 60) : n;
      return '<li class="' + (ok ? 'voll' : '') + '"><span class="kz-haken" aria-hidden="true"></span>' +
        '<span class="kz-text">' + tp(q.txt, zZiel) + '</span><span class="kz-stand">' + (ok ? '' : zN + '/' + zZiel) + '</span>' +
        '<i class="kz-balken" aria-hidden="true"><u style="width:' + Math.round(n / q.ziel * 100) + '%"></u></i></li>';
    }).join('') + '</ul>';
  festEier();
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

/* Zuruecktaste und Tipp daneben schliessen, was offen ist. Das Blatt mit
   der Liste der Sektionen gibt es seit dem 14.12.2026 nicht mehr. Die
   Karte nur, wenn man sie sieht (Pruefung 14.12.2026): im Level, in der
   Lektion oder im Laden ist sie nur gemerkt. Vorher vergass die Taste dort
   die Karte - aus dem Level ging es auf die Startseite statt zurueck auf
   die Karte, in der Lektion tat der erste Druck sichtbar nichts. */
function karteBlattZu(){ return blattZu() || (document.body.classList.contains('kartaKarte') && karteSchliessen()); }
/* Ansichtswechsel (showView) */
function karteAnsicht(id){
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
  b.querySelector('#flammeLaden').addEventListener('click', () => { blattZu(); ladenZiel = 'schutz'; $('btnShop').click(); });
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
  b.querySelector('#herzLaden').addEventListener('click', () => { blattZu(); ladenZiel = 'herz'; $('btnShop').click(); });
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
/* Seit dem 12.12. ist die Karte immer da, wenn die Woerter gezeigt
   werden; die Liste der Sektionen steht nur noch im Blatt. */
/* Seit dem 12.12. nachts wieder vorn: die Sektionen als Bildkarten wie die
   Geschichten (Ajdin: "mach den startbildschirm bei den level so wie bei
   den geschichten jetzt so das man dahin springen kann"). Ein Tipp oeffnet
   die eine Weltkarte an dieser Sektion. */
let karteOffen = false;
function karteModus(){
  const an = karteOffen && homeMode === 'words' && sichtbar('pfad');
  document.body.classList.toggle('kartaKarte', an);
  if(homeMode === 'words' && sichtbar('pfad') && !sichtbar('levelView'))
    setzeZurueck(karteOffen ? t('btn.zurueck_pfad') : '', karteOffen ? () => { karteSchliessen(); } : null);
  /* Erst jetzt hat die Karte ihre Masse: Schilder und Zmaj nachziehen */
  if(an) weltNachLayout();
}
function sektionKartenZeichnen(){
  const box = $('sektionKarten'), leiste = $('stufenLeiste'), hinweis = $('stufenHinweis');
  if(!box || !CATEGORIES.length) return;
  const stufe = angezeigteStufe();
  if(leiste) reiterKnoepfe(leiste, stufe, stufeStand, stufeWaehlen);
  /* Reiter zu oder "kommt bald": ein Hinweis, beim zugesperrten mit dem
     Sprung-Test */
  const stand = stufeStand(stufe);
  if(hinweis){
    if(stand.art === 'bald' || stand.art === 'zu'){
      const vorher = sprungVorher(stufe), geht = stand.art === 'zu' && !!vorher && stufeStand(vorher).art !== 'zu';
      hinweis.hidden = false;
      /* Der Sprung-Test startet hier direkt (14.12.2026; vorher oeffnete der
         Knopf das Blatt mit der alten Liste, und dort stand er noch einmal).
         Ohne Leben stehen Hinweis und Wege zu einem Leben darunter
         (#sprungOhne, gefuellt von sprungStarten). */
      hinweis.innerHTML = '<b>' + esc(stand.art === 'bald' ? t('reiter.bald_titel', {stufe}) : t('reiter.zu_titel', {stufe})) + '</b>' +
        (stand.art === 'zu' && vorher ? '<span>' + esc(geht ? t('reiter.zu_text', {vorher}) : t('reiter.zu_erst', {vorher})) + '</span>' : '') +
        (geht ? '<button type="button" class="kbl-knopf" id="stufenSprung">' + esc(t('sprung.starten')) + '</button>' +
                '<span class="kregel">' + esc(t('sprung.regel', {n: SPRUNG_FRAGEN, vorher, ab: sprungNoetig(SPRUNG_FRAGEN), stufe})) + '</span>' +
                '<div id="sprungOhne"><div class="kregel" id="sprungNote" role="status"></div><div id="sprungLeben"></div></div>' : '');
      const k = hinweis.querySelector('#stufenSprung');
      if(k) k.addEventListener('click', () => sprungStarten(stufe));
    } else { hinweis.hidden = true; hinweis.innerHTML = ''; }
  }
  const next = firstOpen();
  const zaNext = CATEGORIES.length + zaLevel().findIndex(c => !passed.has(c.id));
  const hier = weltSektionen().filter(x => x.st === stufe);
  if(box.contains($('zmajHome'))) dracheHeim();
  box.innerHTML = hier.map((x, si) => {
    const levels = x.levels, fertig = levels.filter(l => passed.has(l.c.id)).length;
    const jetztL = levels.find(l => !passed.has(l.c.id) && l.i === (l.i < CATEGORIES.length ? next : zaNext));
    const offenL = levels.find(l => isUnlocked(l.i) && !passed.has(l.c.id));
    const art = fertig === levels.length ? 'done' : (jetztL ? 'current' : (levels.some(l => isUnlocked(l.i)) ? 'offen' : 'locked'));
    const kreis = art === 'done' ? symbol('stern') : (art === 'locked' ? symbol('schloss') : esc(String(levelNummer((jetztL || offenL || levels[0]).i))));
    const kw = weltBildFuer(x.s.id);
    const bild = !kw ? '' : '<img class="gbild tag' + (kw.winter ? ' winter' : '') + '" src="karten/' + esc(kw.tag) + '" alt="" aria-hidden="true" loading="lazy" decoding="async">' +
      (kw.winter ? '' : '<img class="gbild nacht' + (kw.nacht === kw.tag ? ' ersatz' : '') + '" src="karten/' + esc(kw.nacht) + '" alt="" aria-hidden="true" loading="lazy" decoding="async">');
    const teil = String(x.s.label || '').match(/^([^·]*)·/);
    const zustand = art === 'done' ? t('zustand.bestanden') : (art === 'locked' ? t('zustand.gesperrt') : (art === 'current' ? t('zustand.jetzt') : t('zustand.offen')));
    return '<button type="button" class="node ' + art + '" data-sid="' + esc(x.s.id) + '" data-si="' + si + '"' +
      ' aria-label="' + esc(x.s.label + ', ' + t('pfad.sektion_stand', {done: fertig, n: levels.length}) + ', ' + zustand) + '">' + bild +
      '<div class="circle" aria-hidden="true">' + kreis + '</div>' +
      '<div class="txt" aria-hidden="true"><div class="label"><span class="titel">' + esc(sektionKurz(x.s.label)) + '</span></div>' +
      '<div class="tipp">' + esc((teil ? x.st + ' · ' + teil[1].trim() + ' · ' : '') + t('pfad.sektion_stand', {done: fertig, n: levels.length})) + '</div>' +
      '<div class="mini"><i style="width:' + Math.round(fertig / levels.length * 100) + '%"></i></div></div>' +
      '<div class="state" aria-hidden="true">' + esc(zustand) + '</div></button>';
  }).join('');
  box.querySelectorAll('.node').forEach(b => b.addEventListener('click', () => sektionKarteAntippen(b)));
  box.querySelectorAll('img.gbild').forEach(im => im.addEventListener('error', () => im.remove()));
  if(!karteOffen) dracheAufSektion();
}
function sektionKarteAntippen(b){
  if(b.classList.contains('locked')){
    const sx = weltSektionen().find(y => y.s.id === b.dataset.sid);
    if(sx) kurzMeldung(sektionZuText(sx));
    return;
  }
  karteOeffnen(b.dataset.sid);
}
/* Die Karte geht an der Sektion auf (14.12.2026, Ajdin: "Wenn man in die
   Welt reingeht kommt man mitten drin rein dann muss man erst
   runterscrollen"). Vorher stand man oben am Ende der Sektion. Jetzt:
   noch nicht angefangen oder schon fertig - ihr Anfang, Schild und Level 1
   knapp ueber Weitermachen; angefangen - das Level, das dran ist, mitten
   zwischen Band und Weitermachen. wo === 'oben': der Reiter ganz oben (vom
   Knopf "Zurueck zu A1" unten auf der Karte). Danach ploppen die Stationen
   im Bild der Reihe nach auf. */
function karteOeffnen(sid, wo){
  karteOffen = true;
  offeneSektion = sid;
  const sx = weltSektionen().find(y => y.s.id === sid);
  if(sx) karteStufe = sx.st;
  karteZeichnen(); karteModus();
  const feld = $('karteFeld'); if(!feld) return;
  window.scrollTo({top: 0, behavior: 'instant'});
  if(wo !== 'oben' && sx) karteZuSektion(sx);
  weltBandZeichnen();
  if(kachelnRuhig() || !feld.animate) return;
  try{ feld.animate([{opacity: 0, transform: 'scale(1.04)'}, {opacity: 1, transform: 'none'}], {duration: 320, easing: 'cubic-bezier(.2,.7,.2,1)'}); }catch(e){}
  const st = [...feld.querySelectorAll('.station')].filter(s => { const r = s.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; })
    .sort((x, y) => y.getBoundingClientRect().top - x.getBoundingClientRect().top);
  st.forEach((s, k) => { try{ s.animate([{scale: 0, opacity: 0}, {scale: 1.18, opacity: 1, offset: .7}, {scale: 1, opacity: 1}],
    {duration: 300, delay: 200 + Math.min(k, 12) * 55, easing: 'ease-out', fill: 'backwards'}); }catch(e){} });
}
function karteSchliessen(){
  if(!karteOffen) return false;
  karteOffen = false;
  dracheAufSektion();
  if(!document.body.classList.contains('kartaKarte')) return false;
  karteModus();
  sektionKartenZeichnen();
  window.scrollTo({top: 0, behavior: 'instant'});
  const k = [...document.querySelectorAll('#sektionKarten .node')].find(x => x.dataset.sid === offeneSektion);
  if(k){ const r = k.getBoundingClientRect(), f = rectFaktor();
    if(r.bottom * f > innerHeight - 90) window.scrollTo({top: Math.max(0, r.top * f - innerHeight / 3), behavior: 'instant'}); }
  return true;
}
/* Welches Bild oben auf der Levelseite steht: das erste Stueck der
   Sektion, aus der Mitte. */
function weltBildFuer(sid){
  if(!WELT) return null;
  const sx = weltSektionen().find(y => y.s.id === sid);
  const ks = sx ? weltStuecke(sx.s, sx.st) : bandStuecke(karteNr(sid));
  if(!ks.length) return null;
  const k = ks[0], n = '/c' + k + '.webp';
  if(weltWinter(sx && sx.st)) return {winter: true, tag: 'band/winter' + n, nacht: 'band/winter' + n};
  return {winter: false, tag: 'band/tag' + n, nacht: bandNacht(k) ? 'band/nacht' + n : 'band/tag' + n};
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
function festZeitHeute(id){
  const n = heuteNr(), j = new Date().getFullYear();
  const z = festZeiten(j - 1).concat(festZeiten(j)).find(x => x.id === id && x.von <= n && n <= x.bis);
  if(z) return z;
  /* Nur fuers Ansehen am Geraet (zmaj_fest_probe): ein Fest, das heute
     nicht ist, bekommt eine Probe-Woche um heute. */
  let probe = ''; try{ probe = localStorage.getItem('zmaj_fest_probe') || ''; }catch(e){}
  return probe === id ? {id, von: n - 2, bis: n + 4} : null;
}
function festBand(){
  const g = document.querySelector('#pfad .festgruss'), id = festHeute();
  if(!g || !FESTE[id]) return;
  const z = festZeitHeute(id);
  let chips = '';
  if(z){
    const rest = z.bis - heuteNr() + 1;
    /* Nur noch "noch 27 Tage". Das Festziel ist weg (Ajdin 13.12.: "was
       soll diese festziele bedeuten mach die weg macht kein sinn"). */
    chips = '<span class="fnoch">' + esc(t('karte.fest_noch', {zeit: tp('zeit.tage', rest)})) + '</span>';
  }
  /* Die Tage stehen unter dem Gruss, rechts steht Zmaj (Ajdin 13.12.:
     "zmaj soll in den widget rein von stretni praznici") */
  const text = g.querySelector(':scope > div');
  let c = g.querySelector('.fchips');
  if(!c){ c = document.createElement('span'); c.className = 'fchips'; }
  if(text && c.parentElement !== text) text.appendChild(c);
  if(c.dataset.html !== chips){ c.innerHTML = chips; c.dataset.html = chips; }
  if(!g.querySelector('.fzmaj')) g.insertAdjacentHTML('beforeend', '<span class="fzmaj" aria-hidden="true"></span>');
  /* Erst jetzt gibt es den Platz im Band: Zmaj gleich hinein, auch beim
     allerersten Zeichnen nach dem Start (14.12.2026) */
  if(typeof karteOffen !== 'undefined' && !karteOffen) dracheAufSektion();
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
  const h = $('heuteKnopf');
  if(h) h.insertAdjacentHTML('beforeend', ei('hsl(330 70% 78%)', 14, 'right:-8px;bottom:-12px'));
}

(function(){
  /* Ein Tipp auf die Serie zeigt Woche und Serienschutz, wie die Flamme
     oben auf der Karte */
  const b = document.querySelector('#pfad .serieblock'); if(!b) return;
  b.addEventListener('click', () => { if(document.body.classList.contains('karta')) flammeAuf(); });
})();
$('kopfFlamme').addEventListener('click', flammeAuf);
/* Auf der Karte schwebt die Schutz-Meldung ueber Weitermachen: ein Tipp schliesst sie */
$('schutzMeldung').addEventListener('click', e => { if(document.body.classList.contains('karta')) e.currentTarget.hidden = true; });
weltHolen();   // gleich beim Laden, damit die Karte beim ersten Zeichnen schon da ist

/* Hell/dunkel gewechselt: die Stationen gehoeren auf den Weg des anderen
   Bildes */
function weltThemaNeu(){ if(WELT && sichtbar('pfad')) karteZeichnen(); }
if(window.matchMedia){ const mq = matchMedia('(prefers-color-scheme: dark)');
  if(mq.addEventListener) mq.addEventListener('change', weltThemaNeu); else if(mq.addListener) mq.addListener(weltThemaNeu); }
/* Hell/Dunkel in den Einstellungen setzt data-theme am Wurzelelement */
if(window.MutationObserver) new MutationObserver(weltThemaNeu).observe(document.documentElement, {attributes:true, attributeFilter:['data-theme']});

/* Wer die App wieder oeffnet, landet auf der Startseite, nicht mitten in
   einer Sektion (Ajdin 12.12.2026: "wenn man die app oeffnet lass immer den
   startbildschirm starten nicht direkt in der sektion"). Android laesst die
   App im Hintergrund weiterlaufen; nach einer Minute weg zaehlt das als neu
   geoeffnet. Eine angefangene Lektion bleibt, wie sie ist. */
let weltWegSeit = 0;
document.addEventListener('visibilitychange', () => {
  if(document.hidden){ weltWegSeit = Date.now(); return; }
  const lange = weltWegSeit && Date.now() - weltWegSeit > 60000;
  weltWegSeit = 0;
  if(lange && karteOffen && sichtbar('pfad') && !sichtbar('levelView')){ blattZu(); karteSchliessen(); }
});

var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
