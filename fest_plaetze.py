# -*- coding: utf-8 -*-
"""Rechnet die festen Plaetze der Fest-Teile auf der Weltkarte aus (2.2).

Eingabe und Ausgabe ist web/karten/fest/<fest>.json. Von Hand stehen dort die
Teile, dazu die Plaetze auf Sektionskarten, Ziele und Festband:

  {"teile": {"korb": {"datei": "korb.webp", "breite": 13, "je": 1}, ...},
   "sektionen": {"1": [["korb", 12, 98]]}, "ziele": [], "band": []}

breite in % der Flaeche, je = wie oft je Kartenstueck, schwebt = true fuer
Geister, die auch halb vor Baeumen stehen duerfen. Dieses Skript schreibt
"karte" dazu: je Kartenstueck c<k> aus band.json [Name, x, y], x die Mitte und
y der Fuss in %. Gleiche Eingabe ergibt gleiche Plaetze.

Ein Teil steht nur auf freier Wiese. Tabu sind Haeuser, Wasser und Baeume
(keine Wiesenfarbe), der Weg von Tag und Nacht samt der Kreise darauf und die
Nahtstellen, an denen die Schilder stehen. Findet sich kein Platz, bleibt das
Teil auf diesem Stueck weg.

Laeuft mit dem Python der E2E-Tests (Playwright, Chrome):
  werkzeuge/e2e-venv/Scripts/python.exe fest_plaetze.py ostern [ordner]
ordner: wo <fest>.json und die Teile liegen, sonst web/karten/fest.
"""
import base64
import io
import json
import os
import sys

from playwright.sync_api import sync_playwright

HIER = os.path.dirname(os.path.abspath(__file__))
BAND = os.path.join(HIER, "web", "karten", "band")
BREITE = 360        # gerechnet wie auf einem schmalen Handy, dort ist am wenigsten Platz
KREIS = 34          # halber gelber Kreis mit Ring, in Punkten
NAHT = 34           # oben und unten stehen die Schilder der Sektionen

JS = r"""async ([src, teile, wege, W, KREIS, NAHT]) => {
 const bild = async s => { const i = new Image(); i.src = s; await i.decode(); return i; };
 const im = await bild(src), H = Math.round(W * im.naturalHeight / im.naturalWidth);
 const c = document.createElement('canvas'); c.width = W; c.height = H;
 const g = c.getContext('2d', {willReadFrequently: true}); g.drawImage(im, 0, 0, W, H);
 const p = g.getImageData(0, 0, W, H).data, S = new Int32Array((W + 1) * (H + 1));
 /* Die Wiese ist je Bild anders gruen, in der Herzegowina fast ocker: die
    haeufigste Farbe zwischen Gruen und Ocker ist der Grund */
 const zahl = {}, gruen = (R, G, B) => G > 128 && G - B > 38 && R - G < 26 && R < 226;
 for(let n = 0; n < p.length; n += 4) if(gruen(p[n], p[n + 1], p[n + 2])){ const q = [p[n] >> 3, p[n + 1] >> 3, p[n + 2] >> 3].join(); zahl[q] = (zahl[q] || 0) + 1; }
 const grund = Object.entries(zahl).sort((a, b) => b[1] - a[1])[0][0].split(',').map(v => v * 8 + 4);
 const wiese = (R, G, B) => gruen(R, G, B) && Math.abs(R - grund[0]) < 28 && Math.abs(G - grund[1]) < 26 && Math.abs(B - grund[2]) < 32;
 for(let y = 0; y < H; y++){ let z = 0; for(let x = 0; x < W; x++){ const n = (y * W + x) * 4, R = p[n], G = p[n + 1], B = p[n + 2];
   z += wiese(R, G, B) ? 0 : 1; S[(y + 1) * (W + 1) + x + 1] = S[y * (W + 1) + x + 1] + z; } }
 const fremd = (a, o, e, u) => { a = Math.max(0, a | 0); o = Math.max(0, o | 0); e = Math.min(W, e | 0); u = Math.min(H, u | 0);
   return (S[u * (W + 1) + e] - S[o * (W + 1) + e] - S[u * (W + 1) + a] + S[o * (W + 1) + a]) / Math.max(1, (e - a) * (u - o)); };
 const weg = wege.flat().map(q => [q[0] / 100 * W, q[1] / 100 * H]);
 const amWeg = (a, o, e, u) => weg.some(([x, y]) => Math.hypot(Math.max(a - x, 0, x - e), Math.max(o - y, 0, y - u)) < KREIS);
 const reihe = []; for(let r = 0; r < 4; r++) for(const s of teile) if(r < (s.je || 1)) reihe.push(s);
 for(const s of teile){ const i = await bild(s.src); s.b = s.breite / 100 * W; s.h = s.b * i.naturalHeight / i.naturalWidth; }
 const da = [];
 for(const s of reihe){ let best = null;
   for(let y = Math.ceil(s.h + NAHT); y < H - NAHT; y += 4) for(let x = Math.ceil(s.b / 2 + 4); x < W - s.b / 2 - 4; x += 4){
     const a = x - s.b / 2, e = x + s.b / 2, o = y - s.h, ganz = fremd(a, o, e, y + 3);
     if(ganz > (s.schwebt ? .3 : .1) || fremd(a, y - s.h * .4, e, y + 3) > (s.schwebt ? .3 : .04) || amWeg(a, o, e, y)) continue;
     let ab = 999, gleich = 999; for(const n of da){ const d = Math.hypot(n.x - x, n.m - (o + s.h / 2)); ab = Math.min(ab, d); if(n.s === s) gleich = Math.min(gleich, d); }
     if(ab < 72 || gleich < 190) continue;
     /* lieber weit weg vom naechsten Teil und auf ganz freiem Grund */
     const punkt = Math.min(ab, 170) - ganz * 260 + ((Math.sin(x * 12.9 + y * 78.2) * 4375) % 1) * 25;
     if(!best || punkt > best.punkt) best = {punkt, x, y, m: o + s.h / 2, s}; }
   if(best) da.push(best); }
 return da.map(q => [q.s.name, +(q.x / W * 100).toFixed(1), +(q.y / H * 100).toFixed(1)]); }"""


def _url(pfad):
    art = "png" if pfad.endswith(".png") else "webp"
    with open(pfad, "rb") as f:
        return "data:image/%s;base64,%s" % (art, base64.b64encode(f.read()).decode())


def rechnen(fest, ordner):
    pfad = os.path.join(ordner, fest + ".json")
    with io.open(pfad, encoding="utf-8") as f:
        d = json.load(f)
    with io.open(os.path.join(BAND, "band.json"), encoding="utf-8") as f:
        band = json.load(f)
    teile = [dict(s, name=n, src=_url(os.path.join(ordner, s["datei"])))
             for n, s in d["teile"].items() if s.get("je")]
    d["karte"] = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel="chrome", args=["--mute-audio"])
        seite = br.new_page()
        for k in band["folge"]:
            st = band["stuecke"]["c%d" % k]
            wege = [st["weg"], st.get("wegNacht") or []]
            plaetze = seite.evaluate(JS, [_url(os.path.join(BAND, "tag", "c%d.webp" % k)), teile, wege, BREITE, KREIS, NAHT])
            if plaetze:
                d["karte"]["c%d" % k] = plaetze
            print("c%d: %d Teile" % (k, len(plaetze)), flush=True)
        br.close()
    with io.open(pfad, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    rechnen(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HIER, "web", "karten", "fest"))
