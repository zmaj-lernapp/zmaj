/* ---- Laden ----
   Münzen kommen aus den Tagesaufgaben. Die Vollversion gibt es hier
   ausdrücklich NICHT: `premium` darf der Browser nie setzen, der Server holt
   es immer aus der Datei zurück. Und die Abos sind die einzige Einnahme. */
/* Welcher Reiter offen ist. Gekauft wird auch ausserhalb des Ladens - vom
   Bildschirm ohne Leben aus -, deshalb steht der Wert hier draussen. */
let ladenReiter = 'vorrat';
/* Wohin der Laden beim Oeffnen springt: "schutz" aus dem Flammenblatt,
   "herz" aus dem Herzblatt (Ajdin 13.12.2026: "Wenn man Schutz im Laden
   drueckt dann soll man auch dahin geleitet werden"). Siehe ladenHinZiel(). */
let ladenZiel = null;
/* Jede Ware zeigt ihr eigenes Bild statt der Tuete (Ajdin 13.12.2026: "Lass
   beim laden statt die einkauftueten zb den Schal zu sehen sein damit man
   weiss was man holt"). Die Bilder sind die gemalten Teile, die der Drache
   traegt; bei den Farben sein Kopf in dieser Farbe. Herz, Schutz und
   Vollversion bekommen ihr Bild aus dem Stil. Ohne Bild steht keins da. */
function wareBild(w){
  const z = 'maskottchen/zierrat/' + w.id + '/';
  /* Kopf und Brille als Zmajs Kopf mit dem Teil (vorschau.webp, 18.12.2026):
     die Vorderebene allein hat Loecher fuer die Hoerner, der Fes sah darin
     wie eine rote Hose aus. */
  if(w.gruppe === 'kopf' || w.gruppe === 'brille') return z + 'vorschau.webp';
  if(w.gruppe === 'hals') return z + (w.id === 'umhang' ? 'mantel.webp' : 'rumpf.webp');
  /* Farben zeigen seit dem 20.12.2026 den ganzen Drachen (maskottchen/ganz/,
     aus der App aufgenommen), vorher nur den Kopf. Ajdin: "Meine Frau meinte
     das beim Shop wenn man den skin kaufen möchte nicht nur den Kopf sondern
     den ganzen Körper sieht". Die Garderobe behaelt die Koepfe (kopfBild). */
  if(w.gruppe === 'farbe') return hautSatz(w.id) ? 'maskottchen/ganz/' + w.id + '.webp' : '';
  if(w.id === 'funkeln') return z + 'stern_1.webp';
  return '';
}
function ladenHinZiel(){
  const id = ladenZiel; ladenZiel = null;
  const el = id && document.querySelector('#ladenWaren .ware[data-w="' + id + '"]');
  if(!el) return;
  el.scrollIntoView({block: 'center', behavior: 'instant'});
  el.classList.remove('hervor'); void el.offsetWidth; el.classList.add('hervor');
  setTimeout(() => el.classList.remove('hervor'), 2200);
}
function renderLaden(){
  const box=$('ladenWaren'); if(!box) return;
  /* "Gekauft." unter der Liste blieb nach einem Kauf stehen, in jedem
     Reiter und bei jedem neuen Besuch (Pruefung 14.12.2026). Jetzt nur
     direkt nach dem Kauf, siehe kaufe(). */
  if($('ladenNote')) $('ladenNote').textContent = '';
  renderLives();                      // die Muenzzahl oben stimmt sonst nach einem Kauf nicht
  /* Bis zum 19.12.2026 stand hier eine Aufklappliste (seit 18.09.2026, vorher
     fuenf Reiter), und der Laden oeffnete mit "Auffuellen". Die Kleidung lag
     versteckt in der Liste: Ajdin am 19.12.2026, nachdem er die App seiner
     Frau gezeigt hatte: "sie findet den laden noch zu unübersichtlich hätte
     ich jetzt nicht gesagt das man Kleidung kaufen kann hätte sie niemals es
     gefunden". Danach stand alles auf einer Seite untereinander, und
     man musste lange scrollen. Seit 20.12.2026 stehen oben sechs Kacheln
     mit Bild, eine je Bereich, Leben zuerst (Ajdin: "mach es doch so das
     es die verschiedenen bereiche sichtbar anklickbar sind weil so muss
     man lange runterscrollen und mach die leben als ersten nach oben").
     ladenReiter ist der gewaehlte Bereich. */
  /* Bei den Farben ein Tupfer neben dem Namen: sonst muesste man kaufen, um
     zu sehen, wovon die Rede ist. */
  /* Seit 13.12.2026 steht dort Zmajs Kopf in der Farbe (wareBild) - der
     Tupfer bleibt nur, wo es kein Bild gibt. */
  const tupfer = w => FARBEN[w.id] && !wareBild(w)
    ? '<span class="farbtupfer" style="background:#'+FARBEN[w.id][0]+'"></span>' : '';
  const zeile = (w, knopf, extra, unten) =>
    /* kopfteil: Bild ist Zmajs Kopf mit dem Teil; brillenteil darf groesser
       sein, ueber den Hoernern sitzt nichts (karta.css, 19.12.2026) */
    '<div class="ware'+(extra ? ' '+extra : '')+(w.gruppe && w.gruppe !== 'farbe' ? ' stueck' : '')+(w.gruppe === 'kopf' || w.gruppe === 'brille' ? ' kopfteil' : '')+(w.gruppe === 'brille' ? ' brillenteil' : '')+(w.gruppe === 'farbe' ? ' farbteil' : '')+'" data-w="'+w.id+'"'+
    /* Voller Pfad: ein url() in einer CSS-Variable loest der Browser relativ
       zur Datei auf, die sie benutzt (css/karta.css) - dort gibt es kein
       maskottchen/. */
    (wareBild(w) ? ' style="--wbild:url('+new URL(wareBild(w), document.baseURI).href+')"' : '')+'><div><div class="wt">'+tupfer(w)+t(w.titel)+'</div>'+
    '<div class="wd">'+t(w.sub)+'</div>'+(unten || '')+'</div>'+knopf+'</div>';
  /* Jeder Knopf nennt seinen Artikel (17.10.2026): "Tragen, Mütze" statt nur
     "Tragen". Wer mit Screenreader von Knopf zu Knopf geht, hoerte sonst
     fuenfmal "Tragen" und wusste nicht, wofuer. Der sichtbare Text steht
     vorn im Namen (WCAG 2.5.3). Getragen oder nicht sagt der Text selbst:
     "Abnehmen" heisst, er sitzt. aria-pressed gibt es bewusst nicht - der
     Text wechselt mit dem Zustand, und "Abnehmen, gedrueckt" hiesse das
     Gegenteil. */
  const knopfName = (w, sicht) => ' aria-label="'+esc(sicht+', '+t(w.titel))+'"';
  const preisKnopf = w => {
    const geht = muenzen() >= w.preis && w.geht();
    return '<button class="btn kauf '+(geht?'know':'ghost')+'" data-ware="'+w.id+'"'+
           knopfName(w, w.preis+' '+SYMBOL_SAGT.muenze)+(geht?'':' disabled')+'>'+mitSymbol('muenze', w.preis)+'</button>';
  };
  /* Ein Stueck der Vollversion hat keinen Preis. Laeuft sie, steht dort
     Tragen oder Abnehmen wie bei gekaufter Ware; laeuft sie nicht, ein
     grauer Knopf, der in die Einstellungen fuehrt.
     Gibt es dort nichts zu holen - kein Abo-Plugin wie im Browser am PC,
     oder Google kennt die Produkte noch nicht -, blendet showSettings()
     den ganzen Vollversions-Block aus. Dann fuehrte der Knopf ins Leere,
     und im Reiter Effekte war er der einzige. Jetzt steht er dort
     ausgegraut: nichts zu tun, aber auch kein falsches Versprechen.
     Dieselbe Bedingung benutzen vollZeileLaden() und vollZeileLeben().
     Gefunden in der Gegenpruefung am 29.09.2026. */
  /* Seit 14.12.2026 wird im Laden nur gekauft (Ajdin: "beim laden kann man
     nur kaufen"). Was man hat, traegt rechts die Marke "Gekauft" - bei den
     Stuecken der Vollversion "Inklusive" - und unter der Beschreibung den
     Verweis in die Garderobe, wo man es anzieht. Die Marke ist kein Knopf:
     ein Doppeltipp auf den Preis trifft danach nichts, was etwas tut. Der
     Verweis steht bewusst links unter dem Text und nicht an der Stelle des
     Preises. */
  /* "Gekauft" nur, was wirklich gekauft ist; was die Vollversion oder der
     Schalter fuer alle Muenz-Farben mitbringt, ist "Inklusive" */
  const gekauftMarke = w => '<span class="kaufmarke"><i aria-hidden="true"></i>'+
        esc(t(!w.voll && besitz.has(w.id) ? 'laden.gekauft_kurz' : 'laden.inklusive'))+'</span>';
  const garderobeVerweis = w => '<button type="button" class="garderobeverweis" data-garderobe="'+w.id+'"'+
        knopfName(w, t('laden.zur_garderobe'))+'>'+esc(t('laden.zur_garderobe'))+'<span aria-hidden="true">\u00a0\u203a</span></button>';
  const besitzZeile = w => zeile(w, gekauftMarke(w), 'besitz', garderobeVerweis(w));
  const vollKnopf = w => (!aboPlugin() || aboProdukteFehlen)
    ? '<button class="btn kauf ghost"'+knopfName(w, t('laden.nur_voll'))+' disabled>'+t('laden.nur_voll')+'</button>'
    : '<button class="btn kauf ghost" data-vollstueck="1"'+knopfName(w, t('laden.nur_voll'))+'>'+t('laden.nur_voll')+'</button>';
  const zierratZeile = w => w.voll
    ? (unlimited() ? besitzZeile(w) : zeile(w, vollKnopf(w)))
    : (hatStueck(w.id) ? besitzZeile(w) : zeile(w, preisKnopf(w)));
  /* Beim Herz steht neben dem Preis auch das freiwillige Video - der Laden
     ist die Stelle, an der man nach "auffuellen" sucht. Eigenes
     Tageskontingent, siehe WERBUNG_MAX_LOHN.
     Der Knopf steht IMMER da und wird nur ausgegraut, genau wie der
     Preisknopf. Vorher verschwand er ganz, wenn die Leben voll waren - dann
     stand der Preis grau daneben und das Video gar nicht, und es sah aus, als
     gaebe es den Weg nicht. Ajdin am 27.09.2026: "hae im laden ist noch kein
     werbung ansehen balken" - er hatte funf von funf Leben. */
  const videoKnopf = w => {
    const geht = w.geht() && werbungErlaubt(true);
    return '<button class="btn kauf ' + (geht ? 'know' : 'ghost') + '" data-videoleben="1"'
         + (geht ? '' : ' disabled') + '>' + mitSymbol('herz', t('werbung.leben_holen')) + '</button>';
  };
  const knoepfe = w => w.id === 'herz'
    ? '<span class="kaufwege">' + preisKnopf(w) + videoKnopf(w) + '</span>'
    : preisKnopf(w);
  /* Die Vollversion ganz oben im Vorrat. Sie ist das Einzige im Laden,
     das es NICHT fuer Muenzen gibt - gekauft wird bei Google -, und
     genau deshalb sucht sie dort niemand. Der Knopf fuehrt in die
     Einstellungen, wo der Kauf steht. Ajdin am 29.09.2026: „im laden
     noch eine anzeige hinbauen dann sieht man es eindeutig“. */
  const vollZeileLaden = () => {
    if(unlimited() || !aboPlugin() || aboProdukteFehlen) return '';
    /* Die Testwoche schon hier und nicht erst im Kaufkasten - aber nur,
       wenn Google sie diesem Nutzer anbietet, und mit dem Preis danach wie
       dort. Gefunden bei der Pruefung am 07.10.2026. */
    const gratis = gratisText(aboGratisPlan);
    return '<div class="ware" data-w="voll"><div><div class="wt">' + esc(t('voll.wahl_titel')) + '</div>'
         + '<div class="wd">' + esc(t('lektion.vollversion')) + '</div>'
         + (gratis ? '<div class="wd" style="font-weight:800; color:var(--ink)">' + esc(gratis) + '</div>' : '')
         + '</div>'
         + '<button class="btn kauf know" id="ladenVoll">' + esc(t('laden.voll_knopf'))
         + '</button></div>';
  };
  /* Oben die Bereiche als Kacheln mit Bild, drei nebeneinander, Leben
     zuerst; darunter nur der gewaehlte Bereich. Die Bilder zeigen Zmaj mit
     Muetze, Brille und Kleidung - so sieht man ohne Erklaerung, dass es
     hier Kleidung gibt. Unter "Auffuellen" (Herz, Serienschutz) steht die
     Vollversion. Die Waren selbst stehen in Kacheln, zwei nebeneinander.
     Aus den Blaettern von Herz und Flamme springt ladenHinZiel() wie
     bisher zur Ware (showLaden() waehlt dafuer "Auffuellen"). */
  const WAHL = ['vorrat', 'kopf', 'brille', 'hals', 'farbe', 'effekt'];
  if(WAHL.indexOf(ladenReiter) < 0) ladenReiter = 'vorrat';
  const wahl = '<div class="ladenwahl" role="group" aria-label="'+esc(t('laden.titel'))+'">'
    + WAHL.map(id => {
        // ohne Bild (Ajdin 20.12.2026: "die Kategorien ohne bilder")
        const g = GRUPPEN.find(x => x.id === id);
        return g ? '<button type="button" class="wahl" data-wahl="'+id+'" aria-pressed="'+(id === ladenReiter)+'"><span>'+esc(t(g.titel))+'</span></button>' : '';
      }).join('') + '</div>';
  const raster = id => {
    const waren = ZIERRAT.filter(w => w.gruppe === id);
    return waren.length ? '<div class="ladenraster" data-gruppe="'+id+'">'+waren.map(zierratZeile).join('')+'</div>' : '';
  };
  /* tabindex -1: ist nach einem Kauf kein Knopf der Zeile mehr an, geht der
     Fokus auf die Ueberschrift davor (ladenFokusAuf) */
  const titel = (tag, cls, teil, text) => '<'+tag+' class="'+cls+'" data-teil="'+teil+'" tabindex="-1">'+esc(text)+'</'+tag+'>';
  const r = ladenReiter, g = GRUPPEN.find(x => x.id === r);
  box.innerHTML = wahl + titel('h3', 'ladenteil', r, t(g.titel))
    + (r === 'vorrat'
       ? VERBRAUCH.map(w => zeile(w, knoepfe(w), w.id === 'herz' ? 'zweiwege' : '')).join('') + vollZeileLaden()
       : raster(r));
  ladenwahlEng();
  box.querySelectorAll('button[data-wahl]').forEach(b => b.addEventListener('click', ()=>{
    if(b.dataset.wahl === ladenReiter) return;
    ladenReiter = b.dataset.wahl;
    renderLaden();
    const n = box.querySelector('button[data-wahl="'+ladenReiter+'"]');
    if(n) try{ n.focus({preventScroll: true}); }catch(e){}
  }));
  box.querySelectorAll('button[data-ware]').forEach(b =>
    b.addEventListener('click', ()=> ladenTipp(()=> kaufe(b.dataset.ware))));
  box.querySelectorAll('button[data-garderobe]').forEach(b =>
    b.addEventListener('click', ()=> ladenTipp(()=> ladenZurGarderobe(b.dataset.garderobe))));
  const vk = box.querySelector('button[data-videoleben]');
  if(vk && !vk.disabled) vk.addEventListener('click', werbungFuerLeben);
  // Beide direkt zum Kaufkasten, siehe vollKaufOeffnen(). 07.10.2026
  const lv = box.querySelector('#ladenVoll');
  if(lv) lv.addEventListener('click', ()=>{ vollKaufOeffnen(); });
  box.querySelectorAll('button[data-vollstueck]').forEach(b =>
    b.addEventListener('click', ()=>{ vollKaufOeffnen(); }));
}
/* Die Namen der sechs Bereiche ganz zeigen (24.12.2026). Bei grosser
   Systemschrift brachen sie mitten im Wort um: "Auffüll/en" bei 320
   Punkten und 130 %, "Påfyllnin/g" noch bei 360 (Durchsicht 2.2). Drei
   nebeneinander bleibt (Ajdin 20.12.2026), also wird wie bei den Reitern
   unten (reiterEng) die Schrift in allen sechs gleich so weit kleiner,
   dass das laengste Wort passt. Bei normaler Schrift aendert sich nichts. */
function ladenwahlEng(){
  const namen = [...document.querySelectorAll('#ladenWaren .wahl > span')];
  namen.forEach(n => { n.style.fontSize = ''; });
  let faktor = 1;
  namen.forEach(n => {
    const b = n.parentElement, s = getComputedStyle(b);
    if(!b.clientWidth) return;            // versteckt: nichts zu messen
    const platz = b.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
    n.style.overflowWrap = 'normal';      // so breit wie das laengste Wort
    if(n.offsetWidth > platz) faktor = Math.min(faktor, platz / n.offsetWidth);
    n.style.overflowWrap = '';
  });
  if(faktor < 1) namen.forEach(n => { n.style.fontSize = Math.floor(15 * faktor * .98 * 10) / 10 + 'px'; });
}
window.addEventListener('resize', ladenwahlEng);
if(document.fonts) document.fonts.ready.then(ladenwahlEng);
/* Ein Doppeltipp ist ein Tipp. Ohne Sperre kostete er beim Herz 200 statt 100
   Muenzen, und Zierrat wurde gekauft und sofort wieder abgenommen. renderLaden()
   zeichnet die Knoepfe nach jedem Tipp neu, der zweite traf also einen frischen
   Knopf; deshalb zaehlt die Zeit und nicht der Knopf. Hier und nicht in kaufe()
   und trage(): die werden auch direkt nacheinander aufgerufen.
   Gezaehlt wird ab dem Ende des ersten Tipps: der erste Kauf nach dem Start
   haelt die Seite mitunter laenger fest, als die Sperre dauert (680 ms in einem
   frischen Browser), und der zweite Tipp wartet solange in der Schlange.
   Pruefbericht 1.3, G9. */
const LADEN_SPERRE_MS = 400;
let ladenLetzterTipp = -LADEN_SPERRE_MS;
function ladenTipp(tun){
  if(performance.now() - ladenLetzterTipp < LADEN_SPERRE_MS) return;
  tun();
  ladenLetzterTipp = performance.now();
}
/* Anziehen oder ausziehen. Aus jeder Gruppe sitzt hoechstens ein Stueck:
   eine zweite Muetze schiebt die erste herunter. Ein zweites Mal auf
   dasselbe tippen nimmt es ab. Seit 14.12.2026 aus der Garderobe im Profil,
   nicht mehr aus dem Laden. */
function trage(id){
  if(!hatStueck(id) && !(istVollStueck(id) && unlimited())) return;
  const g = gruppeVon(id);
  const runter = traegt(id);
  // Rohe Liste: siehe getragenRoh(). Sonst faellt hier heraus, was das
  // abgelaufene Abo gerade verdeckt, und kommt nie wieder.
  const rest = getragenRoh().filter(x => x !== id && gruppeVon(x) !== g);
  setzeGetragen(runter ? rest : rest.concat([id]));
  sound(runter ? 'ablegen' : 'anziehen');
  // Angezogen: der Drache in der Garderobe freut sich einmal
  const gz = document.querySelector('#garderobeBuehne .zmaj-anim');
  if(gz && !runter) gz.dataset.mood = 'cheer';
  renderGarderobe(); renderLives(); drachenNeu();
  ansagen(esc(t(runter ? 'laden.abgenommen' : 'laden.angezogen')));
}
/* Nach Kaufen und Anziehen zeichnet renderLaden() die Warenliste neu, und
   der Knopf, auf dem der Fokus lag, ist weg - mit Tastatur oder
   Screenreader stand man danach am Seitenanfang (17.10.2026). Jetzt geht
   der Fokus auf den Knopf desselben Artikels zurueck; ist der aus (Geld
   reicht nicht mehr, Serienschutz voll), auf einen anderen Knopf derselben
   Zeile, sonst auf die Ueberschrift davor (bis zum 19.12.2026 auf die
   Reiterwahl, die es nicht mehr gibt). Nur, wenn er vorher im Laden lag: wer
   vom Bildschirm ohne Leben aus kauft, dem wird nichts verschoben. */
function ladenHatFokus(){
  const box = $('ladenWaren');
  return !!box && box.contains(document.activeElement);
}
function ladenFokusAuf(id){
  const box = $('ladenWaren'); if(!box) return;
  const knoepfe = [...box.querySelectorAll('button[data-garderobe="'+id+'"], button[data-ware="'+id+'"]')];
  let ziel = knoepfe.find(b => !b.disabled);
  if(!ziel && knoepfe[0]) ziel = [...knoepfe[0].closest('.ware').querySelectorAll('button')].find(b => !b.disabled);
  if(!ziel && knoepfe[0]){
    let e = knoepfe[0].closest('.ware');
    if(e.parentElement !== box) e = e.parentElement;          // Kachel im Raster
    while(e && !e.matches('.ladenteil')) e = e.previousElementSibling;
    ziel = e;
  }
  if(!ziel) ziel = $('ladenTitel');
  if(ziel) try{ ziel.focus({preventScroll:true}); }catch(e){}
}
/* Nach dem Wechsel muss die Animation neu geladen werden - jedes Stueck
   steckt in einer eigenen Datei. */
function drachenNeu(){
  document.querySelectorAll('.zmaj-anim').forEach(el=>{
    if(el._anim){ try{ el._anim.destroy(); }catch(e){} el._anim = null; el._stand = null; el.innerHTML=''; }
    mountZmaj(el);
  });
}
/* ---- Garderobe (14.12.2026) ----
   Ajdin: "Mach bei dem Benutzer teil auch unten eine Garderobe die skins
   und Kleidung die man schon gekauft hat und beim laden kann man nur
   kaufen". Unten im Profil steht alles, was man hat - gekauft, mit der
   Vollversion dabei oder ueber den Schalter nur fuer uns (hautAlle, siehe
   hatStueck) -, je Gruppe mit dem gemalten Bild wie im Laden. Ein Tipp
   zieht an, ein zweiter aus (trage); aus jeder Gruppe sitzt hoechstens
   eins. Bei den Farben steht vorn Blau, die Grundfarbe. Oben steht Zmaj im
   Aufzug - ohne Festkostuem, hier soll man sehen, was man selbst gewaehlt
   hat. Gespeichert wird wie bisher in getragen (zmaj_getragen), niemand
   verliert also seinen Aufzug. */
const GARDEROBE_FOLGE = ['farbe', 'kopf', 'brille', 'hals', 'effekt'];
const garderobeHat = w => w.voll ? unlimited() : hatStueck(w.id);
const garderobeVorgabe = () => ({ids: getrageneTeile(), farbe: getrageneFarbe()});
/* Zmajs Kopf in der getragenen Farbe - fuer den Profilknopf oben und die
   Kachel "Blau" (dort immer die Grundfarbe). */
const kopfBild = farbe => 'maskottchen/' + (hautSatz(farbe) ? 'haut/' + hautSatz(farbe) + '/' : 'teile/') + 'kopf_froh.webp';
function garderobeDrache(){
  const b = $('garderobeBuehne'); if(!b) return;
  let el = b.querySelector('.zmaj-anim');
  if(!el){
    if(b.firstChild) return;              // ohne Lottie: das Standbild steht schon
    b.innerHTML = zmaj('happy');
    el = b.querySelector('.zmaj-anim');
    if(!el) return;
    el._vorgabe = garderobeVorgabe;       // vor dem Beobachter, siehe mountZmaj()
    mountZmaj(el);
    return;
  }
  /* Anders angezogen, waehrend das Profil zu war (Abo gelaufen, Schalter) */
  const v = garderobeVorgabe();
  if(el._anim && !el._laedt && el._stand !== zierratSchluessel(v.ids, v.farbe)){
    try{ el._anim.destroy(); }catch(e){}
    el._anim = null; el._stand = null; el.innerHTML = '';
    mountZmaj(el);
  }
}
function renderGarderobe(){
  const box = $('garderobeInhalt'); if(!box) return;
  /* Die Profilkarte mit dem Kopf ist seit dem 14.12.2026 weg (Ajdin: "mach
     dafuer diesen ich widget weg"). Der Kopf oben im Profilknopf zieht
     gleich mit um, wenn man hier eine andere Farbe antippt. */
  const pk = $('profilKopf'), src = kopfBild(getrageneFarbe());
  if(pk && pk.getAttribute('src') !== src) pk.setAttribute('src', src);
  garderobeDrache();
  // Der Fokus bleibt nach dem Neuzeichnen auf derselben Kachel (wie im Laden, 17.10.2026)
  const vorher = box.contains(document.activeElement) ? document.activeElement.dataset.anziehen : null;
  const da = ZIERRAT.filter(garderobeHat);
  if(!da.length){
    box.innerHTML = '<p class="gleer">' + esc(t('garderobe.leer')) + '</p>' +
      '<button type="button" class="btn know gladen" id="garderobeLaden">' + esc(t('garderobe.zum_laden')) + '</button>';
    $('garderobeLaden').addEventListener('click', ladenAusGarderobe);
    return;
  }
  const kachel = (id, titel, bild, an, farbe) =>
    '<button type="button" class="gstueck' + (an ? ' an' : '') + (farbe ? ' farbe' : '') + '" data-anziehen="' + id + '" aria-pressed="' + an + '">' +
    '<span class="gbild"' + (bild ? ' style="--gbild:url(' + new URL(bild, document.baseURI).href + ')"' : '') + '></span>' +
    '<span class="gname">' + esc(titel) + '</span></button>';
  box.innerHTML = GARDEROBE_FOLGE.map(g => {
    const teile = da.filter(w => w.gruppe === g);
    if(!teile.length) return '';
    const kacheln = teile.map(w => kachel(w.id, t(w.titel), g === 'farbe' ? kopfBild(w.id) : wareBild(w), traegt(w.id), g === 'farbe'));
    if(g === 'farbe') kacheln.unshift(kachel('', t('garderobe.blau'), kopfBild(''), !getrageneFarbe(), true));
    return '<h3>' + esc(t(GRUPPEN.find(x => x.id === g).titel)) + '</h3><div class="graster" data-g="' + g + '">' + kacheln.join('') + '</div>';
  }).join('') +
  /* Zu Festen legt sich auf der Karte das Festkostuem darueber (festTracht) -
     ohne diesen Satz saehe es aus, als haette der Tipp nicht gewirkt. */
  (festHeute() ? '<p class="gfest">' + esc(t('garderobe.fest')) + '</p>' : '');
  box.querySelectorAll('.gstueck').forEach(b => b.addEventListener('click', () => ladenTipp(() => {
    const id = b.dataset.anziehen;
    if(id) trage(id);
    else if(getrageneFarbe()) trage(getrageneFarbe());   // Blau: die Farbe ablegen
  })));
  if(vorher !== null){
    const z = box.querySelector('.gstueck[data-anziehen="' + vorher + '"]');
    if(z) try{ z.focus({preventScroll: true}); }catch(e){}
  }
  namenEinpassen(box);
  if(document.fonts && document.fonts.ready) document.fonts.ready.then(() => namenEinpassen(box));
}
/* Lange Namen ("Ohrenschützer", schwedisch "Supporterhalsduk") passten in
   die schmale Kachel nicht und brachen mitten im Wort um ("Landesfarbe" /
   "n"). Jetzt wird ein Name, dessen laengstes Wort nicht in die Zeile
   passt, etwas kleiner gesetzt - bis 9,5 px. Erst wenn auch das nicht
   reicht, darf er im Wort umbrechen (.eng). Seit der Pruefung am
   14.12.2026 auch fuer die Namen der Lernserie im Profil (wahl '.pzname',
   aus profilZahlen): "reeksbeschermingen" passte selbst getrennt nicht. */
function namenEinpassen(box, wahl){
  if(!box) return;
  box.querySelectorAll(wahl || '.gname').forEach(n => {
    n.classList.remove('eng'); n.style.fontSize = '';
    const gross = parseFloat(getComputedStyle(n).fontSize) || 12.5;
    let g = gross;
    for(let i = 0; i < 4 && n.scrollWidth > n.clientWidth + 0.5 && g > 9.5; i++){
      g = Math.max(9.5, Math.floor(g * n.clientWidth / n.scrollWidth * 10) / 10);
      n.style.fontSize = g + 'px';
    }
    if(n.scrollWidth > n.clientWidth + 0.5) n.classList.add('eng');
  });
}
/* Vom Laden in die Garderobe (der Verweis an jeder gekauften Ware) und
   zurueck: Zurueck fuehrt jeweils dorthin, woher man kam. */
function zurGarderobe(id){
  showKonto();
  const g = $('garderobe'); if(!g) return;
  /* Die Kopfknoepfe rollen im Profil mit weg (siehe einstellungen.css),
     also reicht der Anfang der Karte mit etwas Luft */
  window.scrollTo({top: Math.max(0, g.getBoundingClientRect().top + window.scrollY - 12), behavior: 'instant'});
  const k = id && g.querySelector('.gstueck[data-anziehen="' + id + '"]');
  if(k){
    k.classList.remove('hervor'); void k.offsetWidth; k.classList.add('hervor'); setTimeout(() => k.classList.remove('hervor'), 2200);
    // Der Knopf im Laden ist weg - der Fokus geht auf die Kachel, nicht verloren
    try{ k.focus({preventScroll: true}); }catch(e){}
  }
}
/* Aus dem Laden ("Zur Garderobe"): Zurueck fuehrt in denselben Reiter und
   zu derselben Ware, und von dort weiter, wohin der Laden vorher fuehrte. */
function ladenZurGarderobe(id){
  const reiter = ladenReiter, vorher = backTarget, y = window.scrollY;
  zurGarderobe(id);
  setzeZurueck(t('btn.zurueck'), () => {
    ladenReiter = reiter;
    showLaden();
    if(!sichtbar('shopView')) return;     // die Anmeldung kam dazwischen, siehe pzMuenzen unten
    if(vorher) setzeZurueck(t('btn.zurueck'), vorher);
    window.scrollTo({top: y, behavior: 'instant'});
    ladenFokusAuf(id);
  });
}
function ladenAusGarderobe(){
  showLaden();
  if(sichtbar('shopView')) setzeZurueck(t('btn.zurueck'), () => zurGarderobe());
}
/* Ein Kauf ist ein Ereignis und muss den Abgleich ueberstehen (Serienschutz 06.11.2026,
   Herz 07.11.2026). Bisher blieb zeit stehen und ging bei vollem Vorrat auf 0. Gegen den
   Stand von vor dem Kauf gewann dann die neuere Zeit oder bei gleicher Zeit die kleinere
   Anzahl (siehe zeitWahl): Die Ware war auf allen Geraeten weg, die Muenzen auch. Darum
   geht zeit nach oben. Bei vollem Vorrat laeuft keine Uhr, zeit ist dort der Kauf. Sonst
   laeuft die Uhr weiter, ein Kauf soll keine Wartezeit kosten, eine Millisekunde reicht.
   Ein Geraet mit 1.2 liest beides als ganz normale Zeit. Zierrat braucht das nicht:
   besitz ist eine Vereinigung, siehe standZusammenfuehren(). */
function zeitNachKauf(zeit, voll){ return voll ? Math.max(Date.now(), zeit + 1) : zeit + 1; }
function kaufe(id){
  const w = [...VERBRAUCH, ...ZIERRAT].find(x => x.id === id);
  if(!w || muenzen() < w.preis || !w.geht()) return;
  if(id==='herz'){
    syncLives();
    lives.anzahl = Math.min(LEBEN_MAX, lives.anzahl + 1);
    lives.zeit = zeitNachKauf(lives.zeit, lives.anzahl >= LEBEN_MAX);
  } else if(id==='schutz'){
    const vorrat = schutzNow();
    schutz.anzahl = Math.min(SCHUTZ_MAX, vorrat + 1);
    schutz.zeit = zeitNachKauf(schutz.zeit, schutz.anzahl >= SCHUTZ_MAX);
  } else {
    /* Bis 14.12.2026 wurde Gekauftes gleich getragen. Seitdem wird im
       Laden nur gekauft (Ajdin: "beim laden kann man nur kaufen"),
       angezogen wird in der Garderobe im Profil - darauf weist die kurze
       Meldung unten hin. */
    besitz.add(id);
  }
  muenzenAus += w.preis;
  saveProgress(); sound('kauf');
  // Gekauft wird auch außerhalb des Ladens - vom Bildschirm ohne Leben aus.
  // Dort gibt es weder Notizzeile noch Warenliste, deshalb überall prüfen.
  const imLaden = ladenHatFokus();
  if($('ladenWaren')) renderLaden();
  /* Bei Zierrat sagen es die Marke "Gekauft" in der Zeile und die Meldung
     unten; die Notizzeile nur noch fuer Herzen und Serienschutz. */
  if($('ladenNote') && !ZIERRAT.some(x => x.id === id)) $('ladenNote').textContent = t('laden.gekauft');
  if(imLaden) ladenFokusAuf(id);
  ansagen(esc(t('laden.gekauft')));   // die Notizzeile oben liest kein Screenreader von selbst vor
  renderLives();
  if(ZIERRAT.some(x => x.id === id)){
    /* Wo man es anzieht (14.12.2026): kurz unten eingeblendet, die Zeile
       der Ware leuchtet auf und traegt jetzt den Verweis in die Garderobe. */
    if(sichtbar('shopView')){
      kurzMeldung(t('laden.anziehen_hinweis'));
      const z = document.querySelector('#ladenWaren .ware[data-w="' + id + '"]');
      if(z){ z.classList.remove('hervor'); void z.offsetWidth; z.classList.add('hervor'); setTimeout(() => z.classList.remove('hervor'), 2200); }
      /* Steht die gekaufte Zeile in der unteren Haelfte, kommt die Meldung
         oben unter die Kopfleiste - unten deckte sie die Zeile 3 s lang halb
         zu (Pruefung 14.12.2026). Klasse oben in laden.css. */
      const n = document.querySelector('.kurznote');
      if(n && z){ const r = z.getBoundingClientRect(); n.classList.toggle('oben', r.top + r.height / 2 > innerHeight / 2); }
    }
    renderGarderobe();
  }
  profilZahlen();   // Schutz und Muenzen im Profil
}
/* Auswahl ändern: dasselbe Fenster noch einmal, mit der Antwort von
   vorhin gelöscht - sonst käme es gar nicht erst hoch. */
$('btnSettings').addEventListener('click', async ()=>{
  if(!await lektionDarfWeg()) return;
  await saveProgress(); showSettings();
});
$('setLogout').addEventListener('click', abmelden);
// Die Muenzen im Profil fuehren in den Laden, Zurueck ins Profil (14.12.2026)
/* Nur, wenn der Laden wirklich aufging: vor der Pflicht-Anmeldung zeigt
   showLaden() stattdessen die Anmeldung, und deren Zurueck bliebe sonst auf
   dem Profil haengen (Pruefung 14.12.2026). */
$('pzMuenzen').addEventListener('click', ()=>{ showLaden(); if(sichtbar('shopView')) setzeZurueck(t('btn.zurueck'), showKonto); });

var teileDa = (teileDa || 0) + 1;   // dieser Teil ist ganz gelaufen, siehe teileDa oben
