# -*- coding: utf-8 -*-
"""Misst den Sandweg auf den neun Karten der Startseite (Design 1.6).

Je Karte (web/karten/sN_tag.webp) die Wegmitte ueber die GANZE Bildhoehe:
Sandmaske, kleine Luecken schliessen, Randabstand, Breitensuche je Wegstueck
ab seinem untersten Punkt, alle paar Punkte die Stelle mit dem groessten
Randabstand. Bruecken und Seen trennen den Weg (Jajce, Visegrad) - dann gibt
es mehrere Stuecke, die App setzt Stationen nur auf die Stuecke.

Ausgabe web/karten/karten.json: je Karte die Bilddateien und fuer n = 1..10
Stationen die Lage jeder Station [x, y] in Prozent der Bildbreite/-hoehe, von
unten nach oben - so weit auseinander wie moeglich (gierig am Weg entlang,
Halbierung ueber den Abstand). "max" ist die groesste Zahl Stationen, die bei
412 Punkten Breite noch mindestens 86 Punkte auseinander liegen. Hat eine
Sektion mehr Level, stellt die App die Karte mehrmals untereinander
(web/js/karte.js).

Laeuft mit dem Python der E2E-Tests (Playwright, Chrome):
  werkzeuge/e2e-venv/Scripts/python.exe karten_messen.py [ordner_fuer_masken]
"""
import base64
import json
import math
import os
import sys

from playwright.sync_api import sync_playwright

HIER = os.path.dirname(os.path.abspath(__file__))
ORDNER = os.path.join(HIER, "web", "karten")
BREITE = 412          # Bezugsbreite (Handy), Hoehe folgt dem Bild
MIN_ABSTAND = 86
RAND = 0.03           # oben und unten 3 % frei
ORTE = {1: "Mostar", 2: "Dorf", 3: "Una", 4: "Jajce", 5: "Pocitelj",
        6: "Lukomir", 7: "Travnik", 8: "Blagaj", 9: "Visegrad",
        10: "Sarajevo", 11: "Konjic", 12: "Kravice", 13: "Tuzla", 14: "Bjelasnica",
        15: "Banja Luka", 16: "Stolac", 17: "Bihac", 18: "Prokosko jezero",
        19: "Vrelo Bosne", 20: "Brcko", 21: "Jablanica", 22: "Tesanj", 23: "Vranduk",
        24: "Neum", 25: "Gradacac", 26: "Hercegovina", 27: "Livno"}

JS = r"""async ([W, schritt]) => { const im = document.images[0]; await im.decode();
 const H = Math.round(W * im.naturalHeight / im.naturalWidth);
 const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
 x.drawImage(im, 0, 0, W, H);
 const d = x.getImageData(0, 0, W, H).data; let m = new Uint8Array(W*H);
 for(let i = 0; i < W*H; i++){ const R = d[4*i], G = d[4*i+1], B = d[4*i+2];
   m[i] = (R>200 && G>165 && G<240 && B>100 && B<205 && R-B>35 && R-G>4 && R-G<50) ? 1 : 0; }
 const dil = (a,k) => { const o = new Uint8Array(W*H); for(let y=0;y<H;y++) for(let X=0;X<W;X++){ if(!a[y*W+X]) continue;
   for(let dy=-k;dy<=k;dy++) for(let dx=-k;dx<=k;dx++){ const yy=y+dy, xx=X+dx; if(yy>=0&&yy<H&&xx>=0&&xx<W) o[yy*W+xx]=1; }} return o; };
 const ero = (a,k) => { const o = new Uint8Array(W*H); for(let y=k;y<H-k;y++) for(let X=k;X<W-k;X++){ let ok=1;
   for(let dy=-k;dy<=k&&ok;dy++) for(let dx=-k;dx<=k;dx++) if(!a[(y+dy)*W+X+dx]){ ok=0; break; } o[y*W+X]=ok; } return o; };
 m = ero(m,3); m = dil(m,3); m = dil(m,4); m = ero(m,4);
 const e = new Float32Array(W*H); for(let i=0;i<W*H;i++) e[i] = m[i] ? 1e9 : 0;
 for(let y=1;y<H;y++) for(let X=1;X<W-1;X++){ const i=y*W+X; if(e[i]) e[i]=Math.min(e[i],e[i-1]+1,e[i-W]+1,e[i-W-1]+1.4,e[i-W+1]+1.4); }
 for(let y=H-2;y>=0;y--) for(let X=W-2;X>0;X--){ const i=y*W+X; if(e[i]) e[i]=Math.min(e[i],e[i+1]+1,e[i+W]+1,e[i+W+1]+1.4,e[i+W-1]+1.4); }
 const lab = new Int32Array(W*H).fill(-1); const teile = [];
 for(let i=0;i<W*H;i++){ if(!m[i] || lab[i]>=0) continue; const st=[i], px=[i]; lab[i]=teile.length;
   while(st.length){ const k=st.pop(); for(const o of [1,-1,W,-W]){ const j=k+o; if(j>=0&&j<W*H&&m[j]&&lab[j]<0){ lab[j]=lab[i]; st.push(j); px.push(j); } } }
   teile.push(px); }
 const unten = t => { let u = 0; for(const i of t) u = Math.max(u, Math.floor(i/W)); return u; };
 const gross = teile.filter(t => t.length > 1500).sort((a,b) => unten(b) - unten(a));
 const g = new Int32Array(W*H).fill(-1); const stuecke = [];
 for(const t of gross){ let s = t[0]; for(const i of t) if(Math.floor(i/W) > Math.floor(s/W) || (Math.floor(i/W) === Math.floor(s/W) && e[i] > e[s])) s = i;
   const q=[s]; g[s]=0; let h=0, mx=0; while(h<q.length){ const i=q[h++]; mx=Math.max(mx,g[i]); for(const o of [1,-1,W,-W]){ const j=i+o; if(j>=0&&j<W*H&&lab[j]===lab[s]&&g[j]<0){ g[j]=g[i]+1; q.push(j); } } }
   const fach = new Map(); for(const i of t){ const k = Math.round(g[i]/schritt); const b = fach.get(k); if(b === undefined || e[i] > e[b]) fach.set(k, i); }
   const pkt = [...fach.keys()].sort((a,b)=>a-b).map(k => { const i = fach.get(k); return [i%W, Math.floor(i/W), e[i]]; });
   stuecke.push(pkt); }
 const o = x.getImageData(0,0,W,H); for(let i=0;i<W*H;i++) if(m[i]){ o.data[4*i]=255; o.data[4*i+1]=0; o.data[4*i+2]=255; }
 x.putImageData(o,0,0); x.fillStyle='#0f0'; for(const s of stuecke) for(const p of s) x.fillRect(p[0]-2,p[1]-2,4,4);
 return {W, H, stuecke, bild: c.toDataURL()}; }"""


def glaetten(pkt, k=3):
    """Gleitendes Mittel, damit die Stationen nicht von Kante zu Kante springen."""
    out = []
    for i in range(len(pkt)):
        a = pkt[max(0, i - k):i + k + 1]
        out.append([sum(p[0] for p in a) / len(a), sum(p[1] for p in a) / len(a)])
    return out


def kette(stuecke):
    """Die Wegstuecke von unten nach oben verbinden. Ein Stueck, dessen
    Anfang sehr weit weg vom Ende des vorigen liegt, ist kein Weg (ein Dach, ein
    Platz am Rand) und faellt weg."""
    if not stuecke:
        return []
    res = [stuecke[0]]
    for s in stuecke[1:]:
        if len(s) >= 15 and math.dist(res[-1][-1], s[0]) <= 300 and s[-1][1] < res[-1][-1][1]:
            res.append(s)
    return res


def gierig(punkte, abstand):
    """Am Weg entlang: eine Station, sobald der Punkt von allen bisherigen
    mindestens abstand entfernt ist."""
    res = [punkte[0]]
    for q in punkte[1:]:
        if all(math.dist(q, r) >= abstand for r in res):
            res.append(q)
    return res


def stationen(kett, n, W, H):
    """n Stationen auf dem Weg mit moeglichst grossem Mindestabstand
    (Halbierung ueber den Abstand, gierig entlang des Wegs)."""
    punkte = [(q[0], q[1]) for s in kett for q in s if RAND * H <= q[1] <= (1 - RAND) * H]
    if n == 1:
        return [punkte[len(punkte) // 2]], 0
    lo, hi = 10.0, 600.0
    for _ in range(40):
        mitte = (lo + hi) / 2
        if len(gierig(punkte, mitte)) >= n:
            lo = mitte
        else:
            hi = mitte
    return gierig(punkte, lo)[:n], lo


# Flaechen in Prozent (x0, y0, x1, y1), die wie Sand aussehen, aber kein Weg
# sind: der Strand in Neum, das goldene Gras oben in Livno.
AUSSCHLUSS = {24: [(0, 84, 100, 100)], 27: [(0, 0, 100, 31), (84, 0, 100, 100)]}


def messen(pg, datei, nr=0):
    """Stationen fuer n = 1..10 auf einer Karte, dazu Seitenverhaeltnis und max."""
    pg.goto("file:///" + datei.replace("\\", "/"))
    r = pg.evaluate(JS, [BREITE, 5])
    W, H = r["W"], r["H"]
    roh = []
    weg = AUSSCHLUSS.get(nr, [])
    for s in r["stuecke"]:
        s = [q for q in s if q[2] >= 4 and not any(x0 <= q[0] * 100 / W <= x1 and y0 <= q[1] * 100 / H <= y1
                                                    for x0, y0, x1, y1 in weg)]   # nur echte Wegmitte
        if len(s) >= 8:
            roh.append(glaetten(s))
    kett = kette(roh)
    sts, mind = {}, []
    for k in range(1, 11):
        st, ab = stationen(kett, k, W, H)
        sts[str(k)] = [[round(x * 100 / W, 2), round(y * 100 / H, 2)] for x, y in st]
        mind.append(round(ab))
    mx = max(k for k in range(1, 11) if mind[k - 1] >= MIN_ABSTAND or k == 1)
    return {"seite": round(H / W, 4), "max": mx, "stationen": sts}, mind, r["bild"]


def main():
    """Ohne Zusatz: nur neue Karten (bestehende Eintraege und ihre von Hand
    nachgesetzten Stationen bleiben). Mit --alle: alles neu messen.
    Winterkarten (sN_winter.webp, Sektion 1: fest_weihnachten.webp) bekommen
    eigene Stationen unter "winter", weil sich der Weg beim Uebermalen leicht
    verschiebt (11.12.2026)."""
    alle = "--alle" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--alle"]
    masken = args[0] if args else None
    pfad = os.path.join(ORDNER, "karten.json")
    karten = {} if alle or not os.path.exists(pfad) else json.load(open(pfad, encoding="utf-8"))["karten"]
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page()
        n = 0
        while True:
            n += 1
            datei = os.path.join(ORDNER, "s%d_tag.webp" % n)
            if not os.path.exists(datei):
                break
            if str(n) not in karten:
                m, mind, bild = messen(pg, datei, n)
                karten[str(n)] = {"ort": ORTE.get(n, ""), "tag": "s%d_tag.webp" % n, "nacht": "s%d_nacht.webp" % n, **m}
                print(n, ORTE.get(n, ""), "Mindestabstand:", mind, "hoechstens", m["max"])
                if masken:
                    open(os.path.join(masken, "maske_%d.png" % n), "wb").write(base64.b64decode(bild.split(",")[1]))
            wname = "fest_weihnachten.webp" if n == 1 else "s%d_winter.webp" % n
            wdatei = os.path.join(ORDNER, wname)
            if os.path.exists(wdatei) and (alle or "winter" not in karten[str(n)]):
                m, mind, bild = messen(pg, wdatei, n)
                karten[str(n)]["winter"] = {"bild": wname, **m}
                print(n, "Winter Mindestabstand:", mind, "hoechstens", m["max"])
                if masken:
                    open(os.path.join(masken, "maske_%d_winter.png" % n), "wb").write(base64.b64decode(bild.split(",")[1]))
        b.close()
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"breite": BREITE, "abstand": MIN_ABSTAND, "karten": karten}, f, separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
