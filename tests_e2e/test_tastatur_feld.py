"""Offene Tastatur beim Schreiben und in der Luecke (14.12.2026).

Ajdins Foto zu v16h: Pruefen lag ueber der unteren Haelfte von "Deine
Antwort". Android macht die Seite niedriger, wenn die Tastatur aufgeht,
Pruefen steht fest unten und rueckt mit - das Feld nicht. Seitdem misst
start.js (tastatur) die Hoehe, macht Zmaj kleiner (body.tastatur) oder
nimmt ihn weg (body.tastatur-eng), wenn das Feld sonst nicht ganz ueber
Pruefen passt, und rollt, was dann noch fehlt.

Nachgestellt wie die WebView: erst das Feld antippen (Fokus), dann die
Seite niedriger machen. vh/svh bleiben in der WebView dabei oft gross -
darum haelt der Test --lh fest auf der alten Hoehe (der schlimmere Fall).
Geprueft wird: das Feld (in der Luecke die ganze Blase mit Satz und
Uebersetzung) steht ganz sichtbar ueber Pruefen und nicht oben hinaus.
Und nach dem Schliessen der Tastatur ist Zmaj wieder da.

19.12.2026: Ohne Tastatur ist Zmaj seitdem groesser - er fuellt den Platz,
bis die Antworten etwa in der Mitte beginnen (start.js zmajGroesse, Ajdin:
"mach zmaj größer", test_daumenhoehe.py). Gemessen wird die sichtbare
Hoehe: geht die Tastatur auf, ist er wieder so gross wie in der Regel,
geht sie zu, waechst er zurueck.
"""
import pytest
from conftest import Seite

# Breite, Hoehe ohne und mit Tastatur. 412 x 505 ist Ajdins Samsung mit
# offener Tastatur (Foto), 360 x 430 und 320 x 400 kleine Handys.
GROESSEN = [
    pytest.param(412, 915, 505, id="412x505"),
    pytest.param(360, 780, 430, id="360x430"),
    pytest.param(320, 640, 400, id="320x400"),
]

HELFER = r"""
() => {
  const c0 = CATEGORIES[0];
  const w = c0.words.find(x => typable(x) && x.de.length <= 14 && x.bs.length <= 10 && x.bs.length >= 4) || c0.words[0];
  // die laengste Bedeutung, die man noch tippen kann (B2), und der laengste Lueckensatz
  const alle = CATEGORIES.flatMap(c => c.words).filter(x => typable(x));
  const lang = alle.slice().sort((a, b) => b.de.length - a.de.length)[0];
  const luecken = SENTENCES.filter(x => x.text.indexOf('___') >= 0);
  const gap = luecken.find(x => x.kat === c0.id) || luecken[0];
  const gapLang = luecken.slice().sort((a, b) => (b.text.length + b.de.length) - (a.text.length + a.de.length))[0];
  window.__aufgabe = fall => ({
    type: {typ: 'type', w, pool: c0.words},
    type_lang: {typ: 'type', w: lang, pool: c0.words},
    gap: {typ: 'gap', s: gap},
    gap_lang: {typ: 'gap', s: gapLang},
  })[fall];
  return !!(w && lang && gap && gapLang);
}
"""

ZEIGEN = r"""
async ([fall, hoehe]) => {
  const warte = ms => new Promise(r => setTimeout(r, ms));
  openLevel(0); startLesson(); await warte(50);
  Lx.queue[0] = __aufgabe(fall); Lx.i = 0; Lx.results = [];
  showLessonTask();
  await document.fonts.ready; await warte(300);
  document.getElementById('lesson').style.setProperty('--lh', hoehe + 'px');   // wie die WebView
  const f = document.querySelector('#lBody .type-input, #lBody .blank-input');
  f.focus();
  return !!f;
}
"""

MESSEN = r"""
() => {
  const f = document.activeElement;
  const r = e => { const b = e.getBoundingClientRect(); return {o: b.top, u: b.bottom}; };
  const ziel = f.closest('.blase') || f;
  const z = document.getElementById('zmajLesson');
  return {feld: f.matches('#lBody .type-input, #lBody .blank-input'), f: r(f), ziel: r(ziel),
          pruef: r(document.getElementById('xCheck')), innen: innerHeight,
          klassen: document.body.className.match(/tastatur\S*/g) || [],
          zmaj: z.getBoundingClientRect().height, zmajSichtbar: getComputedStyle(z).visibility};
}
"""


@pytest.mark.parametrize("breite, hoehe, mit", GROESSEN)
@pytest.mark.parametrize("fall", ["type", "type_lang", "gap", "gap_lang"])
def test_feld_ueber_pruefen_bei_offener_tastatur(browser, basis, heute_stand, fall, breite, hoehe, mit):
    ctx = browser.new_context(viewport={"width": breite, "height": hoehe}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale="de-DE", service_workers="block")
    s = Seite(ctx.new_page(), basis)
    try:
        s.starten(stand=heute_stand())
        assert s.js(HELFER), "keine passende Aufgabe in den Daten"
        assert s.js(ZEIGEN, [fall, hoehe])
        zmaj_vorher = s.js(MESSEN)["zmaj"]
        assert zmaj_vorher > 50
        s.page.set_viewport_size({"width": breite, "height": mit})        # Tastatur geht auf
        s.page.wait_for_timeout(600)
        m = s.js(MESSEN)
        assert m["feld"], ("Feld hat den Fokus verloren", m)
        assert m["f"]["o"] >= 0, ("Feld oben aus dem Bild", m)
        assert m["ziel"]["u"] <= m["pruef"]["o"] + 0.5, ("Pruefen verdeckt das Feld", m)
        if fall == "gap_lang" and breite == 320:
            # der laengste Lueckensatz passt nur ohne Zmaj ueber Pruefen
            assert "tastatur-eng" in m["klassen"] and m["zmajSichtbar"] == "hidden", m
        if breite == 412:
            # Ajdins Handy: alles passt ohne body.tastatur. Bis zum 18.12.2026
            # blieb Zmaj, wie er war; seit dem 19.12.2026 ist er ohne Tastatur
            # gewachsen und wird mit ihr wieder so gross wie in der Regel
            # (150 px, --zm), nicht kleiner
            assert zmaj_vorher > 150 and m["klassen"] == [] and abs(m["zmaj"] - 150) < 0.5, m
        s.page.set_viewport_size({"width": breite, "height": hoehe})      # Tastatur zu
        s.page.wait_for_timeout(600)
        m = s.js(MESSEN)
        assert m["klassen"] == [] and abs(m["zmaj"] - zmaj_vorher) < 0.5 and m["zmajSichtbar"] == "visible", m
        assert s.fehler == []
    finally:
        ctx.close()
