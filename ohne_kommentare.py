# -*- coding: utf-8 -*-
"""Nimmt die Kommentare aus der KOPIE der App, die in die Huelle geht.

Durchsicht 24.12.2026, Fund 8: Im Paket standen alle Notizen aus der Quelle,
mit Gespraechen, Namen und Pruefberichten. Jeder kann ein APK oeffnen und
sie lesen, und die App liest sie bei jedem Start mit ein. In web/ bleiben
sie stehen, dort braucht man sie.

Die Zeilennummern bleiben gleich: ein Kommentar wird durch seine eigenen
Zeilenumbrueche ersetzt. So zeigt eine Fehlermeldung vom Geraet weiter auf
die richtige Zeile der Quelle.

JavaScript zerlegt ein echter Parser (acorn, das in jedem Node steckt), denn
"//" steht auch in Adressen, Texten und regulaeren Ausdruecken. Danach wird
beides noch einmal gelesen und verglichen: ist das Programm nicht Zeichen
fuer Zeichen dasselbe, bricht der Bau ab. Node braucht der Bau ohnehin
(npx cap sync).

Lizenzhinweise bleiben (LIZENZ), fremde Dateien (*.min.js) fasst es nicht an.
"""
import io
import json
import os
import re
import subprocess

LIZENZ = re.compile(r"@license|@preserve|SPDX-|copyright|\bOFL\b|Open Font License|^/\*!", re.I)

_NODE = r"""
const acorn = require('internal/deps/acorn/acorn/dist/acorn');
const LIZENZ = /@license|@preserve|SPDX-|copyright|\bOFL\b|Open Font License|^\/\*!/i;
const lesen = (s, onComment) => acorn.parse(s, {ecmaVersion: 'latest', sourceType: 'script', onComment});
const kern = b => JSON.stringify(b, (k, v) => k === 'start' || k === 'end' ? undefined
  : (typeof v === 'bigint' ? v + 'n' : (v instanceof RegExp ? String(v) : v)));
let ein = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', d => { ein += d; });
process.stdin.on('end', () => {
  const aus = {}, dateien = JSON.parse(ein);
  for(const name of Object.keys(dateien)){
    const s = dateien[name], k = [];
    let baum;
    try{ baum = lesen(s, k); }catch(e){ console.error(name + ': ' + e.message); process.exit(3); }
    let neu = '', ab = 0;
    for(const c of k){
      const text = s.slice(c.start, c.end);
      if(LIZENZ.test(text)) continue;
      let von = c.start;
      if(/^\r?\n|^$/.test(s.slice(c.end, c.end + 2))) while(von > ab && /[ \t]/.test(s[von - 1])) von--;
      const um = (text.match(/\r?\n/g) || []).join('');
      neu += s.slice(ab, von) + (um || (von < c.start || /^\r?\n|^$/.test(s.slice(c.end, c.end + 2)) ? '' : ' '));
      ab = c.end;
    }
    neu += s.slice(ab);
    if(kern(lesen(neu)) !== kern(baum)){ console.error(name + ': nach dem Entfernen ein anderes Programm'); process.exit(4); }
    aus[name] = neu;
  }
  process.stdout.write(JSON.stringify(aus));
});
"""


def js_ohne(dateien):
    """{Name: Quelltext} -> dasselbe ohne Kommentare."""
    if not dateien:
        return {}
    try:
        e = subprocess.run(["node", "--expose-internals", "-e", _NODE],
                           input=json.dumps(dateien).encode("ascii"), capture_output=True)
    except OSError:
        raise SystemExit("ABBRUCH: node fehlt, die Kommentare lassen sich nicht entfernen.") from None
    if e.returncode:
        raise SystemExit("ABBRUCH: Kommentare entfernen: %s" % e.stderr.decode("utf-8", "replace").strip()[-600:])
    return json.loads(e.stdout.decode("utf-8"))


def _luecke(text, von, bis):
    """Was an die Stelle eines Kommentars in CSS oder HTML kommt. None: er
    klebt zwischen zwei Zeichen, dort aenderte ein Leerzeichen die Bedeutung
    (.a/**/.b) - dann bleibt er lieber stehen."""
    davor, danach = text[von - 1:von], text[bis:bis + 1]
    if davor.strip() and danach.strip() and davor not in "{};," and danach not in "{};,":
        return None
    return "".join(re.findall(r"\r?\n", text[von:bis]))


def _ersetzen(text, muster):
    aus, ab = [], 0
    for m in muster.finditer(text):
        if m.group("k") is None or LIZENZ.search(m.group("k")):
            continue
        neu = _luecke(text, m.start(), m.end())
        if neu is None:
            continue
        stueck = text[ab:m.start()]
        if text[m.end():m.end() + 1] in ("", "\r", "\n"):
            stueck = stueck.rstrip(" \t")
        aus += [stueck, neu]
        ab = m.end()
    return "".join(aus) + text[ab:]


# Zuerst, was Kommentarzeichen nur enthaelt: Zeichenketten und url(...)
_CSS = re.compile(r""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|url\([^)"']*\)|(?P<k>/\*.*?\*/)""", re.S)
_HTML = re.compile(r"<(?:script|style)\b.*?</(?:script|style)>|(?P<k><!--.*?-->)", re.S | re.I)
_BLOCK = re.compile(r"(<(script|style)\b([^>]*)>)(.*?)(</\2>)", re.S | re.I)


def css_ohne(text):
    return _ersetzen(text, _CSS)


def html_ohne(text, js=js_ohne):
    """Auch die Skripte und Stile, die in der Seite selbst stehen."""
    text = _ersetzen(text, _HTML)
    skripte = {}

    def sammeln(m):
        if m.group(2).lower() == "script" and "src=" not in m.group(3) and "type=" not in m.group(3):
            skripte[str(len(skripte))] = m.group(4)
        return m.group(0)
    _BLOCK.sub(sammeln, text)
    fertig, nr = js(skripte), iter(range(len(skripte)))

    def einsetzen(m):
        if m.group(2).lower() == "style":
            return m.group(1) + css_ohne(m.group(4)) + m.group(5)
        if "src=" in m.group(3) or "type=" in m.group(3):
            return m.group(0)
        return m.group(1) + fertig[str(next(nr))] + m.group(5)
    return _BLOCK.sub(einsetzen, text)


def ordner_ohne(www):
    """Alle eigenen .js, .css und .html unter www. Gibt die gesparten Bytes
    zurueck. Geschrieben wird erst, wenn alles gelungen ist."""
    alt = {}
    for wurzel, _, namen in os.walk(www):
        for n in namen:
            if n.lower().endswith((".js", ".css", ".html")) and not n.lower().endswith(".min.js"):
                p = os.path.join(wurzel, n)
                with io.open(p, encoding="utf-8", newline="") as f:
                    alt[p] = f.read()
    neu = js_ohne({p: t for p, t in alt.items() if p.lower().endswith(".js")})
    for p, t in alt.items():
        if p.lower().endswith(".css"):
            neu[p] = css_ohne(t)
        elif p.lower().endswith(".html"):
            neu[p] = html_ohne(t)
    roh = {p: t.encode("utf-8") for p, t in neu.items()}
    gespart = 0
    for p, b in roh.items():
        gespart += len(alt[p].encode("utf-8")) - len(b)
        with open(p, "wb") as f:
            f.write(b)
    print("  Kommentare entfernt: %d Dateien, %.0f KB kleiner." % (len(roh), gespart / 1024.0))
    return gespart
