# -*- coding: utf-8 -*-
"""Keine Kommentare im Paket (24.12.2026, Durchsicht Fund 8), siehe
ohne_kommentare.py. Nur die Kopie wird geaendert, web/ nie."""
import io
import os
import re
import shutil

import pytest

import ohne_kommentare as ok

js = pytest.mark.skipif(not shutil.which("node"), reason="kein node auf diesem Rechner")


def _js(text):
    return ok.js_ohne({"a.js": text})["a.js"]


@js
@pytest.mark.parametrize("vorher,nachher", [
    ("a(); // weg\nb();", "a();\nb();"),
    ("/* eins\r\n   zwei */\r\nb();", "\r\n\r\nb();"),                      # Zeilennummern bleiben
    ("var a = 1/* x */+ 2;", "var a = 1 + 2;"),
    ("let a/* x */= 1;", "let a = 1;"),
    ("a('// bleibt', \"/* auch */\", `http://x/${b /* weg */}`);",
     "a('// bleibt', \"/* auch */\", `http://x/${b  }`);"),
    ("x = /[/*]\\/\\//.test(y); // weg", "x = /[/*]\\/\\//.test(y);"),
    ("function f(){ return /*\n*/ 1; }", "function f(){ return \n 1; }"),     # Umbruch zaehlt fuers Semikolon
    ("/* Copyright X */\na();", "/* Copyright X */\na();"),
])
def test_javascript(vorher, nachher):
    assert _js(vorher) == nachher


@js
def test_kaputtes_javascript_bricht_den_bau_ab():
    with pytest.raises(SystemExit):
        _js("function (")


def test_ohne_node_bricht_der_bau_ab(monkeypatch):
    def fehlt(*a, **k):
        raise FileNotFoundError("node")
    monkeypatch.setattr(ok.subprocess, "run", fehlt)
    with pytest.raises(SystemExit):
        _js("a();")


@pytest.mark.parametrize("vorher,nachher", [
    ("/* a\n b */\n.x{color:red}", "\n\n.x{color:red}"),
    (".x{color:red} /* a */\n.y{}", ".x{color:red}\n.y{}"),
    (".x::after{content:\"/* b */\"}", ".x::after{content:\"/* b */\"}"),
    (".x{background:url(data:image/svg+xml,/*b*/)}", ".x{background:url(data:image/svg+xml,/*b*/)}"),
    (".x/* a */.y{}", ".x/* a */.y{}"),                                     # Leerzeichen waere ein anderer Selektor
])
def test_css(vorher, nachher):
    assert ok.css_ohne(vorher) == nachher


@js
def test_html_mit_skript_und_stil():
    ein = ("<p>a</p>\n<!-- weg\n -->\n<style>/* weg */ .a{}</style>\n"
           "<script>/* weg */ a('<!-- bleibt -->');</script>\n<script src=\"b.js\"></script>")
    aus = ok.html_ohne(ein)
    assert "weg" not in aus and "a('<!-- bleibt -->');" in aus and '<script src="b.js"></script>' in aus
    assert aus.count("\n") == ein.count("\n")


@js
def test_die_ganze_app(wurzel, tmp_path):
    """Echte App: kein Kommentar uebrig, Zeilenzahl gleich, web/ unberuehrt,
    und was der Bau und release.py suchen, steht noch da."""
    web, www = os.path.join(wurzel, "web"), str(tmp_path / "www")
    os.makedirs(www)
    for o in ("js", "css"):
        shutil.copytree(os.path.join(web, o), os.path.join(www, o))
    shutil.copy(os.path.join(web, "index.html"), www)

    def lies(ordner):
        aus = {}
        for w, _, ns in os.walk(ordner):
            for n in ns:
                p = os.path.join(w, n)
                aus[os.path.relpath(p, ordner)] = io.open(p, encoding="utf-8", newline="").read()
        return aus
    vorher = lies(www)
    assert ok.ordner_ohne(www) > 300000
    nachher = lies(www)
    assert nachher.keys() == vorher.keys()
    for n, t in nachher.items():
        assert t.count("\n") == vorher[n].count("\n"), n
        assert io.open(os.path.join(web, n), encoding="utf-8", newline="").read() == vorher[n], n
        assert "<!--" not in t, n
        assert not re.search(r"^\s*(/\*|//)", t, re.M), n
    alles = "\n".join(nachher.values())
    for zeile in ("const ADMOB_TEST = ", "const CLOUD_AN = ", "const APP_VERSION = ", "const ADMOB_ID_ANDROID = {"):
        assert alles.count(zeile) == 1, zeile


def test_nie_in_web():
    import app_bauen
    for ordner in (app_bauen.WEB, os.path.join(app_bauen.WEB, "js"), app_bauen.HIER):
        with pytest.raises(SystemExit):
            app_bauen.kommentare_entfernen(ordner)
