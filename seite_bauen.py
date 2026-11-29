# -*- coding: utf-8 -*-
"""
seite_bauen.py  –  erzeugt die Internetseite für GitHub Pages

Google Play verlangt eine **öffentliche Adresse**, unter der die
Datenschutzerklärung ohne Anmeldung lesbar ist. In der App allein reicht
nicht. Dieses Skript macht aus den Texten in `sprachen.py` drei fertige
Seiten im Ordner `github-seite`:

    index.html                Startseite mit den beiden Links
    datenschutz.html          Datenschutzerklärung, acht Sprachen
    nutzungsbedingungen.html  Nutzungsbedingungen, acht Sprachen
    app-ads.txt               eine Zeile für AdMob
    konto-loeschen.html       Konto und Daten löschen (Pflicht von Google
                              Play, seit v109 mit dem Weg in der App und
                              per Mail)
    .nojekyll                 damit GitHub Pages .well-known ausliefert
    .well-known/assetlinks.json
                              verbindet die Seite mit der App (Restore-
                              Schlüssel der Anmeldung, seit v109). Nur, wenn
                              zmaj-android/fingerabdruecke.json da ist
    README.md                 Startseite des Repositories, aus seite_readme.md
    favicon.ico, icon-256.png Symbol im Browser-Tab, Kopie von web/icon.ico
                              und web/icon-256.png (der Drache, seit 15.10.2026)
    kontakt.html              Kontaktformular, acht Sprachen (seit 28.10.2026).
                              Nur mit KONTAKT_FORMULAR = True in sprachen.py
                              UND zmaj-android/cloud_zugang.json
    links.html                Linkseite fuer die Profile auf TikTok,
                              Instagram und YouTube: Googles Abzeichen und
                              drei grosse Knoepfe (Instagram, TikTok,
                              YouTube), darunter klein Kontakt, Impressum,
                              Datenschutz und Nutzungsbedingungen (seit
                              31.10.2026)
    google-play-*.png         das Abzeichen von Google Play in den acht
                              Sprachen, fuer links.html, Kopie aus
                              grafik/marken/google-play
    app-store-*.svg           Apples Abzeichen "Laden im App Store" in den
                              acht Sprachen, Kopie aus grafik/marken/app-store.
                              Nur mit APP_STORE_LIVE (oder --appstore), dann
                              im Ordner `github-seite-appstore` (20.11.2026);
                              diese Fassung ist seit 23.11.2026 online

Die Seiten kommen ohne fremde Server aus: keine Schriften, keine Skripte
von außen, alles steht in der Datei selbst. Einzige Ausnahme ist das
Kontaktformular: Es schickt die Nachricht per fetch an Firebase
(identitytoolkit.googleapis.com und firestore.googleapis.com), sonst nirgends
hin - das sichert eine Content-Security-Policy in der Seite selbst ab.

In Thonny öffnen und auf Run (F5) drücken. Nach jeder Änderung an den
Rechtstexten noch einmal laufen lassen und die Dateien neu hochladen.

Wie die Seiten online kommen, steht in github-seite/LIESMICH.txt.
"""

import base64
import hashlib
import io
import json
import os
import re
import shutil
import sys
from html import escape
from urllib.parse import quote

ORDNER = os.path.dirname(os.path.abspath(__file__))
ZIEL = os.path.join(ORDNER, "github-seite")
sys.path.insert(0, ORDNER)
import app_bauen  # noqa: E402
import huelle  # noqa: E402
import sprachen  # noqa: E402

# Nur diese beiden Seiten braucht der Store. Jede bekommt ihre eigene
# Adresse, damit man im Play-Konto genau darauf zeigen kann.
SEITEN = [
    ("datenschutz.html", "set.datenschutz", "set.datenschutz_text"),
    ("nutzungsbedingungen.html", "set.agb", "set.agb_text"),
    # Pflicht nach § 5 DDG, seit es das Gewerbe gibt. Die Angaben stehen zwar
    # auch INNEN in den beiden Texten darüber – das genügt nicht: ein
    # Impressum muss eigens erkennbar und unmittelbar erreichbar sein.
    ("impressum.html", "set.impressum", "set.impressum_text"),
]

STIL = """
:root{--bg:#0B1533;--karte:#132048;--linie:#24366e;--text:#EAF0FF;
      --leise:#9FB0D9;--gelb:#FFCB1F;--blau:#3F66DF}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);line-height:1.65;
     font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;
     font-size:16px}
.wrap{max-width:760px;margin:0 auto;padding:28px 20px 70px}
header{display:flex;align-items:center;gap:12px;margin-bottom:26px}
.marke{font-size:26px;font-weight:800;letter-spacing:-.5px}
.marke span{color:var(--gelb)}
h1{font-size:26px;margin:0 0 18px}
a{color:var(--blau)}
a:hover{color:var(--gelb)}
.sprachen{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 26px;padding:0;list-style:none}
.sprachen button{font:inherit;font-size:13px;font-weight:700;cursor:pointer;
  padding:7px 13px;border-radius:999px;border:1px solid var(--linie);
  background:var(--karte);color:var(--leise)}
.sprachen button[aria-current="true"]{background:var(--blau);color:#fff;border-color:var(--blau)}
.karte{background:var(--karte);border:1px solid var(--linie);border-radius:16px;padding:20px 22px}
.recht{color:var(--leise);font-size:15px}
.recht b{color:var(--text);display:inline-block;margin-top:16px}
.recht b:first-child{margin-top:0}
footer{margin-top:34px;color:var(--leise);font-size:13px}
.knopf{display:inline-block;margin:6px 8px 0 0;padding:12px 18px;border-radius:12px;
  background:var(--karte);border:1px solid var(--linie);color:var(--text);
  font-weight:700;text-decoration:none}
.knopf:hover{border-color:var(--blau);color:var(--text)}
@media (max-width:520px){.wrap{padding:20px 14px 50px}h1{font-size:22px}}
"""

SKRIPT = """
(function(){
  var knoepfe = document.querySelectorAll('.sprachen button');
  var teile = document.querySelectorAll('section[data-sprache]');
  var fuesse = document.querySelectorAll('[data-fuss]');
  function zeige(code){
    var gefunden = false;
    teile.forEach(function(s){
      var an = s.dataset.sprache === code;
      s.hidden = !an;
      if(an) gefunden = true;
    });
    // Die Fusszeile wandert mit. Gibt es sie in der Sprache nicht,
    // bleibt die englische stehen - wie beim Inhalt darueber.
    var hatFuss = false;
    fuesse.forEach(function(f){ if(f.dataset.fuss === code) hatFuss = true; });
    fuesse.forEach(function(f){
      f.hidden = hatFuss ? (f.dataset.fuss !== code) : (f.dataset.fuss !== 'en');
    });
    knoepfe.forEach(function(b){ b.setAttribute('aria-current', b.dataset.sprache === code); });
    document.documentElement.lang = code;
    if(!gefunden) zeige('de');
    try{ localStorage.setItem('zmaj_seite_sprache', code); }catch(e){}
  }
  knoepfe.forEach(function(b){ b.addEventListener('click', function(){ zeige(b.dataset.sprache); }); });
  var start = 'de';
  try{ start = localStorage.getItem('zmaj_seite_sprache') || (navigator.language||'de').slice(0,2).toLowerCase(); }catch(e){}
  zeige(start);
})();
"""


def kopf(titel, csp=None, stil="", sprache="de"):
    """csp und stil nur fuer kontakt.html (28.10.2026) und links.html, sprache
    nur fuer links.html (31.10.2026, dort steht ohne Skript Englisch da). Ohne
    sie bleibt der Kopf der uebrigen Seiten Zeichen fuer Zeichen, wie er war."""
    return (
        '<!doctype html>\n<html lang="%s">\n<head>\n'
        '<meta charset="utf-8">\n'
        + ('<meta http-equiv="Content-Security-Policy" content="%s">\n' % csp if csp else '')
        + '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n'
        # Symbol im Browser-Tab: das App-Symbol (Drache), seit 15.10.2026.
        # Bis dahin hatte die Seite keins, und der Browser fragte vergeblich
        # nach /favicon.ico. Die Dateien liegen neben den Seiten, nichts
        # kommt von fremden Servern. Die App selbst zeigt im Tab weiter die
        # Flagge (web/flagge.png).
        '<link rel="icon" href="favicon.ico" sizes="any">\n'
        '<link rel="icon" type="image/png" href="icon-256.png">\n'
        '<style>%s</style>\n'
        '</head>\n<body>\n<div class="wrap">\n'
        '<header><div class="marke">Zmaj<span>.</span></div></header>\n'
    ) % (sprache, titel, STIL + stil)


# Die Kanaele von Zmaj, in jeder Sprache gleich: Plattformnamen werden
# nicht uebersetzt. Nur Verweise, nichts wird eingebettet oder geladen.
# 07.10.2026.
SOZIAL = (("TikTok", "https://www.tiktok.com/@zmaj.learnbosnian"),
          ("Instagram", "https://www.instagram.com/zmaj.learnbosnian/"),
          ("YouTube", "https://www.youtube.com/@zmaj.learnbosnian"))

# Das Wort fuer die Startseite. Die uebrigen vier Verweise holen sich ihre
# Beschriftung aus sprachen.py und aus LOESCHEN; nur hierfuer gab es nichts.
# Nachgesehen an Webseiten der jeweiligen Sprache, nicht uebersetzt.
START_WORT = {
    "de": "Start",
    "en": "Home",
    "tr": "Ana Sayfa",     # tdk.gov.tr, Schreibung der tuerkischen Sprachakademie
    "sv": "Start",         # 1177.se und polisen.se, erste Brotkrume
    "nl": "Home",          # rijksoverheid.nl und belastingdienst.nl - auch Behoerden schreiben Home
    "nb": "Forsiden",      # ssb.no und nrk.no, mit Artikel
    "da": "Forside",       # borger.dk und dsb.dk, ohne Artikel
    "fr": "Accueil",       # service-public.gouv.fr, keine Konkurrenzvariante
}


def fuss(mit_skript=True, hier=None, skript_dazu=None):
    """hier: Dateiname dieser Seite – der eigene Verweis wird weggelassen.

    Google verlinkt die Datenschutzerklärung direkt. Ohne diese Zeile käme man
    von dort weder zum Impressum noch zu den anderen Texten.

    Mit KONTAKT_FORMULAR steht hinter dem Impressum der Verweis auf
    kontakt.html. main() schaltet ihn nur ein, wenn die Seite auch gebaut
    wird. skript_dazu: das Skript des Formulars, hinter dem Umschalter."""
    anbieter = sprachen.ANBIETER.replace("<br>", " · ")

    def zeile(code):
        """Die fuenf Verweise in einer Sprache, ohne den auf diese Seite."""
        texte = sprachen.texte(code)
        namen = (("index.html", START_WORT.get(code, START_WORT["en"])),
                 ("impressum.html", texte["set.impressum"]),
                 ("datenschutz.html", texte["set.datenschutz"]),
                 ("nutzungsbedingungen.html", texte["set.agb"]),
                 ("konto-loeschen.html",
                  LOESCHEN.get(code, LOESCHEN["en"])["titel"]))
        if sprachen.KONTAKT_FORMULAR:
            namen = namen[:2] + (("kontakt.html", sprachen.kontakt_texte(code)["titel"]),) + namen[2:]
        return " · ".join('<a href="%s">%s</a>' % (d, n)
                          for d, n in namen if d != hier)

    # Eine Abteilung je Sprache, wie oben im Inhalt. Das Umschalt-Skript
    # blendet sie zusammen mit dem Text um; ohne Skript bleibt die
    # Grundsprache stehen, weil nur die uebrigen sieben hidden sind.
    fuesse = "".join(
        '<span data-fuss="%s"%s>%s</span>'
        % (s["code"], "" if s["code"] == sprachen.GRUNDSPRACHE else " hidden",
           zeile(s["code"]))
        for s in sprachen.SPRACHEN)
    sozial = " · ".join('<a href="%s" rel="noopener">%s</a>' % (u, n)
                        for n, u in SOZIAL)
    # Das Symbol im Tab ist ein KI-Bild; das sagen wir offen, wie im README
    # und in web/LIZENZEN.txt. Englisch in jeder Sprache - es ist ein
    # Bildnachweis, kein Text der Seite. 15.10.2026.
    ki = "App icon: illustration created with Google Gemini, edited."
    teil = ('<footer><nav>%s</nav><br>%s<br>%s<br><small>%s</small></footer>\n</div>\n'
            % (fuesse, sozial, anbieter, ki))
    if mit_skript:
        teil += "<script>%s</script>\n" % SKRIPT
    if skript_dazu:
        teil += "<script>%s</script>\n" % skript_dazu
    return teil + "</body>\n</html>\n"


def sprachwahl():
    knoepfe = "".join(
        '<li><button type="button" data-sprache="%s">%s</button></li>'
        % (s["code"], s["name"]) for s in sprachen.SPRACHEN)
    return '<ul class="sprachen">%s</ul>\n' % knoepfe


def baue_rechtsseite(datei, titel_schluessel, text_schluessel):
    erste = sprachen.texte(sprachen.GRUNDSPRACHE)
    teile = [kopf("Zmaj – " + erste[titel_schluessel]), sprachwahl()]
    for s in sprachen.SPRACHEN:
        t = sprachen.texte(s["code"])
        text = t[text_schluessel].replace("{anbieter}", t["set.anbieter"])
        teile.append(
            '<section data-sprache="%s" hidden>\n<h1>%s</h1>\n'
            '<div class="karte recht">%s</div>\n</section>\n'
            % (s["code"], t[titel_schluessel], text))
    teile.append(fuss(hier=datei))
    schreibe(datei, "".join(teile))


# Kurztext der Startseite. Bewusst knapp – die Seite ist kein Werbeauftritt,
# sie existiert, weil der Store eine öffentliche Adresse verlangt.
# Seit 20.11.2026 (Zmaj 1.4) ohne "65 Levels": die Zahl stimmte laengst
# nicht mehr, und jede neue Zahl veraltet mit dem naechsten Update. Online
# gingen Startseite (060ccad) und Linkseite (af95879, 23.11.) von Hand, hier
# nachgezogen am 28.11.2026. links.html nimmt denselben Text als bio.
START = {
    "de": ("Bosnisch lernen mit Zmaj",
           "Zmaj ist eine App zum Bosnischlernen: Wörter, Grammatik und Geschichten.",
           "Datenschutzerklärung", "Nutzungsbedingungen", "Kontakt"),
    "en": ("Learn Bosnian with Zmaj",
           "Zmaj is an app for learning Bosnian: words, grammar and stories.",
           "Privacy policy", "Terms of use", "Contact"),
    "tr": ("Zmaj ile Boşnakça öğren",
           "Zmaj, Boşnakça öğrenmek için bir uygulamadır: kelimeler, dilbilgisi ve hikâyeler.",
           "Gizlilik politikası", "Kullanım koşulları", "İletişim"),
    "sv": ("Lär dig bosniska med Zmaj",
           "Zmaj är en app för att lära sig bosniska: ord, grammatik och berättelser.",
           "Integritetspolicy", "Användarvillkor", "Kontakt"),
    "nl": ("Bosnisch leren met Zmaj",
           "Zmaj is een app om Bosnisch te leren: woorden, grammatica en verhalen.",
           "Privacyverklaring", "Gebruiksvoorwaarden", "Contact"),
    "nb": ("Lær bosnisk med Zmaj",
           "Zmaj er en app for å lære bosnisk: ord, grammatikk og fortellinger.",
           "Personvernerklæring", "Bruksvilkår", "Kontakt"),
    "da": ("Lær bosnisk med Zmaj",
           "Zmaj er en app til at lære bosnisk: ord, grammatik og fortællinger.",
           "Privatlivspolitik", "Brugsvilkår", "Kontakt"),
    "fr": ("Apprendre le bosnien avec Zmaj",
           "Zmaj est une application pour apprendre le bosnien : des mots, de la grammaire et des histoires.",
           "Politique de confidentialité", "Conditions d'utilisation", "Contact"),
}

# Die Zeile unter den Knoepfen der Startseite (060ccad, 20.11.2026): Fuer
# iPhone und iPad gelten eigene Rechtstexte (datenschutz-ios.html und
# nutzungsbedingungen-ios.html, gebaut von
# Release/Webseite_iOS/ios_seiten_bauen.py). Die Linknamen kommen aus START.
START_IOS = {
    "de": "Für iPhone und iPad gelten eigene Fassungen:",
    "en": "iPhone and iPad have their own versions:",
    "tr": "iPhone ve iPad için ayrı metinler var:",
    "sv": "För iPhone och iPad finns egna versioner:",
    "nl": "Voor iPhone en iPad gelden eigen versies:",
    "nb": "For iPhone og iPad gjelder egne versjoner:",
    "da": "For iPhone og iPad gælder egne versioner:",
    "fr": "Pour iPhone et iPad, il existe des versions à part :",
}

# Google Play verlangt fuer jede App, in der man ein Konto anlegen kann,
# einen Weg zum Loeschen in der App UND eine oeffentliche Seite, die ohne
# Anmeldung lesbar ist. Bis v108 hiess die Antwort "Zmaj hat kein Konto".
# Seit v109 (28.10.2026) ist das Konto Pflicht: in der App sofort, ohne App
# per Mail an die Adresse aus ANBIETER, geloescht von Hand in der
# Firebase-Konsole innerhalb von 30 Tagen (Frage 5 im Plan, nach dem
# Vorschlag gebaut). Die Abschnitte zu Androids Sicherung, zur
# Sicherungsdatei und zu Mails an uns sind dieselben wie vorher.
# Seit 01.11.2026 (Version 1.2) gibt es in der Handy-App keine
# Sicherungsdatei mehr, das Konto sichert alles (Ajdin: "Ganz raus").
# Der Abschnitt zur Sicherungsdatei nennt den Menuepunkt deshalb nur
# noch fuer Version 1.1 und frueher - wer damals eine Datei gespeichert
# hat, muss sie weiter selbst loeschen (Pruefbericht 01.11.2026).
# Online erst zusammen mit v109 - fuer v108 stimmt die alte Fassung.
# Seit 20.11.2026 (060ccad, Zmaj 1.4 und das iPhone) oben ein Hinweis und
# am Ende zwei Absaetze fuer iPhone und iPad: Loeschen mit Apple, die
# Weiterleitungsadresse bei verborgener E-Mail, und das Abo haengt am Apple
# Account. Online ging das von Hand, hier nachgezogen am 28.11.2026.
LOESCHEN = {
    "de": {
        "titel": "Konto und Daten löschen",
        "text": """
<p><i>iPhone oder iPad?</i> Was dort anders ist, steht <a href="#iphone-de">weiter unten</a>.</p>

<p><b>In der App</b><br>
Öffne Zmaj, tippe oben auf dein Profil und dann auf <i>Konto löschen</i>.
Das löscht dein Konto und deinen Lernstand sofort – in der Cloud und auf
diesem Handy.</p>

<p><b>Ohne die App</b><br>
Schreib von der E-Mail-Adresse deines Kontos an <a href="mailto:{mail}">{mail}</a>, Betreff
„Konto löschen“. Hast du dich mit Google angemeldet, nimm die Adresse
dieses Google-Kontos. Wir löschen dein Konto und deinen Lernstand
innerhalb von 30 Tagen und bestätigen es dir per E-Mail.</p>

<p><b>Was gelöscht wird</b><br>
Dein Konto (E-Mail-Adresse und Anmeldedaten; bei der Anmeldung mit Google
auch der Name und die Adresse des Profilbilds, die Google dabei übergibt)
und die Kopie deines Lernstands in der Cloud: gelernte Wörter, bestandene
Levels, gelesene Geschichten, Lerntage, Lernzeit, Tagesaufgaben, Münzen,
gekaufte Gegenstände, Leben und Serienschutz. Wir behalten nichts davon. Aus den Sicherungskopien von Firebase
verschwinden die Anmeldedaten danach innerhalb von 180 Tagen. Die
IP-Adressen der Anmeldungen hält Firebase zum Schutz vor Missbrauch
einige Wochen fest.</p>

<p><b>Auf deinem Handy</b><br>
Löschst du in der App, ist der Lernstand dort ebenfalls weg. Sonst
löschst du die App oder leerst ihren Speicher (<i>Einstellungen → Apps →
Zmaj → Speicher → Daten löschen</i>).</p>

<p><b>Androids eigene Sicherung</b><br>
Hast du sie in deinem Google-Konto eingeschaltet, liegt dort eine Kopie
der App-Daten, und Android spielt sie bei einer Neuinstallation zurück.
Die löschst du in deinem Google-Konto (Google Drive bzw. Google One →
Sicherungen) – wir kommen nicht an sie heran.</p>

<p><b>Deine Sicherungsdatei</b><br>
Hast du eine Sicherungsdatei gespeichert (bis Version 1.1 der App unter
<i>Einstellungen → Sicherung</i>), liegt sie dort, wohin du sie gelegt hast. Die müsstest du selbst löschen –
wir kommen nicht an sie heran.</p>

<p><b>Wenn du uns geschrieben hast</b><br>
Eine Rückmeldung per E-Mail bleibt in unserem Postfach, samt deiner
Absenderadresse. Schreib an <a href="mailto:{mail}">{mail}</a>, und wir
löschen sie – innerhalb von 30 Tagen.</p>

<p><b>Die Vollversion</b><br>
Sie hängt an deinem Google-Konto bei Google Play, nicht an deinem
Zmaj-Konto. Wer das Konto löscht, kündigt damit kein Abo – das kündigst du
in Google Play.</p>

<p id="iphone-de"><b>Auf dem iPhone oder iPad</b><br>
In der App löschst du genauso: oben auf dein Profil tippen, dann <i>Konto löschen</i>.
Hast du dich mit Apple angemeldet, bestätigst du das Löschen noch einmal bei Apple,
und die App widerruft dabei deine Anmeldung mit Apple. Schreibst du uns ohne die App
und hast bei der Anmeldung deine E-Mail-Adresse verborgen, nenn uns die
Weiterleitungsadresse, die auf @privaterelay.appleid.com endet. Nur so finden wir dein
Konto. Entfernst du nur die App, ist der Lernstand auf dem Gerät weg, dein Konto aber nicht.</p>

<p><b>Die Vollversion auf dem iPhone oder iPad</b><br>
Sie hängt an deinem Apple Account, nicht an deinem Zmaj-Konto. Wer das Konto löscht,
kündigt damit kein Abo – das kündigst du unter <i>Einstellungen → [dein Name] →
Abonnements</i>.</p>
""",
    },
    "en": {
        "titel": "Delete your account and data",
        "text": """
<p><i>On an iPhone or iPad?</i> What is different there is <a href="#iphone-en">further down</a>.</p>

<p><b>In the app</b><br>
Open Zmaj, tap your profile at the top and then <i>Delete account</i>.
This deletes your account and your progress immediately – in the cloud and
on this phone.</p>

<p><b>Without the app</b><br>
Write from your account’s email address to <a href="mailto:{mail}">{mail}</a> with the subject
“Delete account”. If you signed in with Google, use the address of that
Google account. We delete your account and your progress within 30 days
and confirm it by email.</p>

<p><b>What is deleted</b><br>
Your account (email address and sign-in data; with Google sign-in also the
name and the profile picture address that Google passes on) and the copy of
your progress in the cloud: words learned, levels passed, stories read,
learning days, learning time, daily tasks, coins, items bought, hearts and
streak freezes. We keep none of it. Firebase then removes the sign-in data from its
backups within 180 days. Firebase keeps the IP addresses of sign-ins for a
few weeks to protect against abuse.</p>

<p><b>On your phone</b><br>
If you delete in the app, your progress on the phone is gone as well.
Otherwise delete the app or clear its storage (<i>Settings → Apps → Zmaj →
Storage → Clear data</i>).</p>

<p><b>Android's own backup</b><br>
If you have turned it on in your Google account, a copy of the app's
data is kept there, and Android restores it when you reinstall. You
delete it in your Google account (Google Drive or Google One → Backups) –
we cannot reach it.</p>

<p><b>Your backup file</b><br>
If you saved a backup file (up to version 1.1 of the app, under
<i>Settings → Backup</i>), it is wherever you put it. You would have to delete that yourself – we cannot reach it.</p>

<p><b>If you have written to us</b><br>
Feedback sent by email stays in our mailbox, together with your sender
address. Write to <a href="mailto:{mail}">{mail}</a> and we will delete
it – within 30 days.</p>

<p><b>The full version</b><br>
It belongs to your Google account in Google Play, not to your Zmaj account.
Deleting the account does not cancel a subscription – you cancel it in
Google Play.</p>

<p id="iphone-en"><b>On an iPhone or iPad</b><br>
You delete in the app the same way: tap your profile at the top, then <i>Delete account</i>.
If you signed in with Apple, you confirm the deletion with Apple once more, and the app
revokes your Sign in with Apple at the same time. If you write to us without the app and
hid your email address when signing in, tell us the forwarding address that ends in
@privaterelay.appleid.com. That is the only way we can find your account. If you only
remove the app, your progress on the device is gone, but your account is not.</p>

<p><b>The full version on an iPhone or iPad</b><br>
It belongs to your Apple Account, not to your Zmaj account. Deleting the account does
not cancel a subscription – you cancel it under <i>Settings → [your name] →
Subscriptions</i>.</p>
""",
    },
    "tr": {
        "titel": "Hesabını ve verilerini sil",
        "text": """
<p><i>iPhone ya da iPad mi?</i> Orada farklı olanlar <a href="#iphone-tr">aşağıda</a>.</p>

<p><b>Uygulamada</b><br>
Zmaj'ı aç, yukarıda profiline, ardından <i>Hesabı sil</i>'e dokun. Bu,
hesabını ve öğrenme ilerlemeni hemen siler – hem bulutta hem bu telefonda.</p>

<p><b>Uygulama olmadan</b><br>
Hesabının e-posta adresinden <a href="mailto:{mail}">{mail}</a> adresine “Hesabı sil” konulu
bir e-posta yaz. Google ile giriş yaptıysan o Google hesabının adresini
kullan. Hesabını ve ilerlemeni 30 gün içinde sileriz ve bunu sana
e-postayla onaylarız.</p>

<p><b>Neler silinir</b><br>
Hesabın (e-posta adresi ve giriş bilgileri; Google ile girişte ayrıca
Google'ın ilettiği ad ve profil resminin adresi) ve buluttaki
ilerlemenin kopyası: öğrenilen kelimeler, geçilen seviyeler, okunan
hikâyeler, öğrenme günleri, öğrenme süresi, günlük görevler, jetonlar,
satın alınan eşyalar, canlar ve seri koruması. Hiçbirini saklamayız. Firebase giriş bilgilerini bundan sonra 180 gün
içinde yedeklerinden de siler. Girişlerin IP adreslerini Firebase, kötüye
kullanıma karşı korumak için birkaç hafta saklar.</p>

<p><b>Telefonunda</b><br>
Uygulamada silersen telefondaki ilerlemen de gider. Aksi hâlde uygulamayı
sil ya da depolamasını temizle (<i>Ayarlar → Uygulamalar → Zmaj → Depolama
→ Verileri temizle</i>).</p>

<p><b>Android'in kendi yedeklemesi</b><br>
Bunu Google hesabında açtıysan, uygulama verilerinin bir kopyası orada
durur ve Android onu yeniden kurulumda geri yükler. Onu Google hesabından
silersin (Google Drive ya da Google One → Yedeklemeler) – biz ona
erişemeyiz.</p>

<p><b>Yedek dosyan</b><br>
Bir yedek dosyası kaydettiysen (uygulamanın 1.1 sürümüne kadar
<i>Ayarlar → Yedek</i> bölümünden), o dosya nereye
koyduysan orada duruyor. Onu senin silmen gerekir – biz ona erişemeyiz.</p>

<p><b>Bize yazdıysan</b><br>
E-postayla gönderdiğin geri bildirim, gönderen adresinle birlikte posta
kutumuzda kalır. <a href="mailto:{mail}">{mail}</a> adresine yaz, sileriz –
30 gün içinde.</p>

<p><b>Tam sürüm</b><br>
Tam sürüm Zmaj hesabına değil, Google Play'deki Google hesabına bağlıdır.
Hesabı silmek aboneliği iptal etmez – onu Google Play'de iptal edersin.</p>

<p id="iphone-tr"><b>iPhone veya iPad'de</b><br>
Uygulamada aynı şekilde silersin: yukarıda profiline, ardından <i>Hesabı sil</i>'e dokun.
Apple ile giriş yaptıysan silmeyi Apple'da bir kez daha onaylarsın; uygulama bu sırada
Apple ile giriş iznini de iptal eder. Bize uygulama olmadan yazıyorsan ve girişte
e-posta adresini gizlediysen, @privaterelay.appleid.com ile biten yönlendirme adresini
bize bildir. Hesabını ancak böyle bulabiliriz. Yalnızca uygulamayı kaldırırsan cihazdaki
ilerlemen gider, ama hesabın kalır.</p>

<p><b>iPhone veya iPad'de tam sürüm</b><br>
Tam sürüm Zmaj hesabına değil, Apple Hesabına bağlıdır. Hesabı silmek aboneliği iptal
etmez – onu <i>Ayarlar → [adın] → Abonelikler</i> bölümünden iptal edersin.</p>
""",
    },
    "sv": {
        "titel": "Radera konto och data",
        "text": """
<p><i>iPhone eller iPad?</i> Det som skiljer sig där står <a href="#iphone-sv">längre ner</a>.</p>

<p><b>I appen</b><br>
Öppna Zmaj, tryck på din profil högst upp och sedan på <i>Radera konto</i>.
Det raderar ditt konto och dina framsteg direkt – i molnet och på den här
telefonen.</p>

<p><b>Utan appen</b><br>
Skriv från kontots e-postadress till <a href="mailto:{mail}">{mail}</a> med ämnet ”Radera
konto”. Om du loggade in med Google, använd adressen till det
Google-kontot. Vi raderar ditt konto och dina framsteg inom 30 dagar och
bekräftar det via mejl.</p>

<p><b>Det här raderas</b><br>
Ditt konto (e-postadress och inloggningsuppgifter; vid inloggning med
Google även namnet och adressen till profilbilden som Google lämnar över)
och kopian av dina framsteg i molnet: inlärda ord, klarade nivåer, lästa
berättelser, inlärningsdagar, inlärningstid, dagsuppgifter, mynt, föremål
du köpt, hjärtan och serieskydd. Vi sparar inget av det. Därefter tar Firebase bort
inloggningsuppgifterna ur sina säkerhetskopior inom 180 dagar.
IP-adresserna från inloggningarna sparar Firebase i några veckor för att
skydda mot missbruk.</p>

<p><b>På din telefon</b><br>
Raderar du i appen försvinner framstegen även där. Annars avinstallerar du
appen eller tömmer dess lagringsutrymme (<i>Inställningar → Appar → Zmaj →
Lagring → Rensa data</i>).</p>

<p><b>Androids egen säkerhetskopiering</b><br>
Har du slagit på den i ditt Google-konto finns en kopia av appens data där, och Android återställer den när du installerar om. Den raderar du i ditt Google-konto (Google Drive eller Google One → Säkerhetskopior) – vi kommer inte åt den.</p>

<p><b>Din säkerhetskopia</b><br>
Har du sparat en säkerhetskopia som fil (till och med version 1.1 av appen under <i>Inställningar → Säkerhetskopia</i>) ligger den kvar där du lade den. Den måste du radera själv – vi kommer inte åt den.</p>

<p><b>Om du har skrivit till oss</b><br>
Ett mejl med feedback blir kvar i vår inkorg, tillsammans med din avsändaradress. Skriv till <a href="mailto:{mail}">{mail}</a>, så raderar vi det – inom 30 dagar.</p>

<p><b>Fullversionen</b><br>
Den är kopplad till ditt Google-konto i Google Play, inte till ditt
Zmaj-konto. Att radera kontot säger inte upp något abonnemang – det säger
du upp i Google Play.</p>

<p id="iphone-sv"><b>På iPhone eller iPad</b><br>
I appen raderar du på samma sätt: tryck på din profil högst upp och sedan på
<i>Radera konto</i>. Om du loggade in med Apple bekräftar du raderingen en gång till
hos Apple, och appen återkallar samtidigt din inloggning med Apple. Skriver du till oss
utan appen och dolde din e-postadress när du loggade in, ange vidarebefordringsadressen
som slutar på @privaterelay.appleid.com. Bara så hittar vi ditt konto. Tar du bara bort
appen försvinner framstegen på enheten, men inte ditt konto.</p>

<p><b>Fullversionen på iPhone eller iPad</b><br>
Den är kopplad till ditt Apple-konto, inte till ditt Zmaj-konto. Att radera kontot
säger inte upp något abonnemang – det säger du upp under <i>Inställningar →
[ditt namn] → Abonnemang</i>.</p>
""",
    },
    "nl": {
        "titel": "Account en gegevens wissen",
        "text": """
<p><i>iPhone of iPad?</i> Wat daar anders is, staat <a href="#iphone-nl">verderop</a>.</p>

<p><b>In de app</b><br>
Open Zmaj, tik bovenaan op je profiel en dan op <i>Account verwijderen</i>.
Dat verwijdert je account en je voortgang meteen – in de cloud en op deze
telefoon.</p>

<p><b>Zonder de app</b><br>
Schrijf vanaf het e-mailadres van je account naar <a href="mailto:{mail}">{mail}</a> met als
onderwerp ‘Account verwijderen’. Heb je met Google ingelogd, gebruik dan
het adres van dat Google-account. We verwijderen je account en je
voortgang binnen 30 dagen en bevestigen dat per e-mail.</p>

<p><b>Wat er gewist wordt</b><br>
Je account (e-mailadres en inloggegevens; bij inloggen met Google ook de
naam en het adres van de profielfoto die Google doorgeeft) en de kopie van
je voortgang in de cloud: geleerde woorden, gehaalde niveaus, gelezen
verhalen, leerdagen, leertijd, dagopdrachten, munten, gekochte voorwerpen,
levens en reeksbescherming. We bewaren daar niets van. Daarna haalt Firebase de inloggegevens binnen
180 dagen ook uit zijn back-ups. De IP-adressen waarmee is ingelogd
bewaart Firebase enkele weken om misbruik tegen te gaan.</p>

<p><b>Op je telefoon</b><br>
Verwijder je in de app, dan is je voortgang daar ook weg. Anders verwijder
je de app of wis je de opslag ervan (<i>Instellingen → Apps → Zmaj →
Opslag → Gegevens wissen</i>).</p>

<p><b>De eigen back-up van Android</b><br>
Heb je die in je Google-account aangezet, dan staat daar een kopie van de
gegevens van de app, en Android zet die terug als je de app opnieuw installeert.
Die wis je in je Google-account (Google Drive of Google One → Back-ups) –
wij kunnen er niet bij.</p>

<p><b>Je reservekopie</b><br>
Heb je een reservekopie als bestand opgeslagen (tot en met versie 1.1 van
de app via <i>Instellingen → Reservekopie</i>),
dan staat dat waar jij het hebt neergezet. Dat moet je zelf verwijderen –
wij kunnen er niet bij.</p>

<p><b>Als je ons hebt geschreven</b><br>
Een reactie per e-mail blijft in onze mailbox staan, samen met je
afzenderadres. Schrijf naar <a href="mailto:{mail}">{mail}</a>, dan wissen
we hem – binnen 30 dagen.</p>

<p><b>De volledige versie</b><br>
Die is gekoppeld aan je Google-account in Google Play, niet aan je
Zmaj-account. Wie het account verwijdert, zegt daarmee geen abonnement op –
dat doe je in Google Play.</p>

<p id="iphone-nl"><b>Op een iPhone of iPad</b><br>
In de app verwijder je op dezelfde manier: tik bovenaan op je profiel en dan op
<i>Account verwijderen</i>. Heb je met Apple ingelogd, dan bevestig je het verwijderen
nog een keer bij Apple, en de app trekt daarbij je inlog met Apple in. Schrijf je ons
zonder de app en heb je bij het inloggen je e-mailadres verborgen, geef ons dan het
doorstuuradres dat eindigt op @privaterelay.appleid.com. Alleen zo vinden we je account.
Verwijder je alleen de app, dan is je voortgang op het apparaat weg, maar je account niet.</p>

<p><b>De volledige versie op een iPhone of iPad</b><br>
Die is gekoppeld aan je Apple Account, niet aan je Zmaj-account. Wie het account
verwijdert, zegt daarmee geen abonnement op – dat doe je via <i>Instellingen →
[je naam] → Abonnementen</i>.</p>
""",
    },
    "nb": {
        "titel": "Slett konto og data",
        "text": """
<p><i>iPhone eller iPad?</i> Det som er annerledes der, står <a href="#iphone-nb">lenger ned</a>.</p>

<p><b>I appen</b><br>
Åpne Zmaj, trykk på profilen din øverst og deretter på <i>Slett konto</i>.
Det sletter kontoen og framgangen din med en gang – i skyen og på denne
telefonen.</p>

<p><b>Uten appen</b><br>
Skriv fra kontoens e-postadresse til <a href="mailto:{mail}">{mail}</a> med emnet «Slett
konto». Logget du inn med Google, bruk adressen til den Google-kontoen. Vi
sletter kontoen og framgangen din innen 30 dager og bekrefter det på
e-post.</p>

<p><b>Hva som blir slettet</b><br>
Kontoen din (e-postadresse og innloggingsdata; ved innlogging med Google
også navnet og adressen til profilbildet som Google gir videre) og kopien
av framgangen din i skyen: lærte ord, beståtte nivåer, leste fortellinger,
læringsdager, læringstid, dagsoppdrag, mynter, gjenstander du har kjøpt,
liv og rekkebeskyttelse. Vi beholder ingenting av det. Deretter fjerner Firebase
innloggingsdataene fra sine sikkerhetskopier innen 180 dager.
IP-adressene fra innloggingene lagrer Firebase i noen uker for å beskytte
mot misbruk.</p>

<p><b>På telefonen din</b><br>
Sletter du i appen, er framgangen borte der også. Ellers sletter du appen
eller tømmer lagringen dens (<i>Innstillinger → Apper → Zmaj → Lagring →
Tøm data</i>).</p>

<p><b>Androids egen sikkerhetskopiering</b><br>
Har du slått den på i Google-kontoen din, ligger det en kopi av appens data der, og Android gjenoppretter den når du installerer appen på nytt. Den sletter du i Google-kontoen din (Google Disk eller Google One → Sikkerhetskopier) – vi har ikke tilgang til den.</p>

<p><b>Sikkerhetskopien din</b><br>
Har du lagret en sikkerhetskopi som fil (til og med versjon 1.1 av appen under <i>Innstillinger → Sikkerhetskopi</i>), ligger den der du la den. Den må du slette selv – vi har ikke tilgang til den.</p>

<p><b>Hvis du har skrevet til oss</b><br>
En tilbakemelding på e-post blir liggende i postkassen vår, sammen med avsenderadressen din. Skriv til <a href="mailto:{mail}">{mail}</a>, så sletter vi den – innen 30 dager.</p>

<p><b>Fullversjonen</b><br>
Den hører til Google-kontoen din i Google Play, ikke til Zmaj-kontoen din.
Å slette kontoen sier ikke opp et abonnement – det sier du opp i Google
Play.</p>

<p id="iphone-nb"><b>På iPhone eller iPad</b><br>
I appen sletter du på samme måte: trykk på profilen din øverst og deretter på
<i>Slett konto</i>. Logget du inn med Apple, bekrefter du slettingen én gang til hos
Apple, og appen trekker samtidig tilbake innloggingen din med Apple. Skriver du til oss
uten appen og skjulte e-postadressen din da du logget inn, oppgi videresendingsadressen
som slutter på @privaterelay.appleid.com. Bare slik finner vi kontoen din. Sletter du
bare appen, er framgangen borte fra enheten, men ikke kontoen din.</p>

<p><b>Fullversjonen på iPhone eller iPad</b><br>
Den hører til Apple-kontoen din, ikke til Zmaj-kontoen din. Å slette kontoen sier ikke
opp et abonnement – det sier du opp under <i>Innstillinger → [navnet ditt] →
Abonnementer</i>.</p>
""",
    },
    "da": {
        "titel": "Slet konto og data",
        "text": """
<p><i>iPhone eller iPad?</i> Det, der er anderledes dér, står <a href="#iphone-da">længere nede</a>.</p>

<p><b>I appen</b><br>
Åbn Zmaj, tryk på din profil øverst og derefter på <i>Slet konto</i>. Det
sletter din konto og din fremgang med det samme – i skyen og på denne
telefon.</p>

<p><b>Uden appen</b><br>
Skriv fra kontoens e-mailadresse til <a href="mailto:{mail}">{mail}</a> med emnet »Slet
konto«. Loggede du ind med Google, så brug adressen til den Google-konto.
Vi sletter din konto og din fremgang inden for 30 dage og bekræfter det
på mail.</p>

<p><b>Hvad der bliver slettet</b><br>
Din konto (e-mailadresse og logindata; ved login med Google også navnet og
adressen til profilbilledet, som Google giver videre) og kopien af din
fremgang i skyen: lærte ord, beståede niveauer, læste fortællinger,
læringsdage, læringstid, dagsopgaver, mønter, købte genstande, liv og
rækkebeskyttelse. Vi beholder intet af det. Derefter fjerner Firebase logindataene fra
sine sikkerhedskopier inden for 180 dage. IP-adresserne fra logins gemmer
Firebase i nogle uger for at beskytte mod misbrug.</p>

<p><b>På din telefon</b><br>
Sletter du i appen, er fremgangen også væk dér. Ellers sletter du appen
eller rydder dens lagrede data (<i>Indstillinger → Apps → Zmaj → Lagring →
Ryd data</i>).</p>

<p><b>Androids egen sikkerhedskopiering</b><br>
Har du slået den til i din Google-konto, ligger der en kopi af appens
data, og Android lægger den tilbage, når du geninstallerer. Den sletter du
i din Google-konto (Google Drev eller Google One → Sikkerhedskopier) –
vi kan ikke komme til den.</p>

<p><b>Din sikkerhedskopi</b><br>
Har du gemt en sikkerhedskopi som fil (til og med version 1.1 af appen
under <i>Indstillinger → Sikkerhedskopi</i>),
ligger den der, hvor du har lagt den. Den skal du selv slette –
vi kan ikke komme til den.</p>

<p><b>Hvis du har skrevet til os</b><br>
Har du sendt os en mail, bliver den liggende i vores indbakke sammen med
din afsenderadresse. Skriv til <a href="mailto:{mail}">{mail}</a>, så
sletter vi den – inden for 30 dage.</p>

<p><b>Fuld version</b><br>
Den er knyttet til din Google-konto i Google Play, ikke til din
Zmaj-konto. At slette kontoen opsiger ikke et abonnement – det opsiger du
i Google Play.</p>

<p id="iphone-da"><b>På iPhone eller iPad</b><br>
I appen sletter du på samme måde: tryk på din profil øverst og derefter på
<i>Slet konto</i>. Loggede du ind med Apple, bekræfter du sletningen én gang til hos
Apple, og appen tilbagekalder samtidig dit login med Apple. Skriver du til os uden appen
og skjulte din e-mailadresse, da du loggede ind, så oplys den videresendelsesadresse,
der ender på @privaterelay.appleid.com. Kun sådan kan vi finde din konto. Sletter du kun
appen, er fremgangen væk fra enheden, men din konto er der stadig.</p>

<p><b>Fuld version på iPhone eller iPad</b><br>
Den er knyttet til din Apple-konto, ikke til din Zmaj-konto. At slette kontoen opsiger
ikke et abonnement – det opsiger du under <i>Indstillinger → [dit navn] →
Abonnementer</i>.</p>
""",
    },
    "fr": {
        "titel": "Supprimer ton compte et tes données",
        "text": """
<p><i>Sur iPhone ou iPad ?</i> Ce qui y change est expliqué <a href="#iphone-fr">plus bas</a>.</p>

<p><b>Dans l'application</b><br>
Ouvre Zmaj, touche ton profil en haut, puis <i>Supprimer le compte</i>.
Cela supprime ton compte et ta progression immédiatement – dans le cloud et
sur ce téléphone.</p>

<p><b>Sans l'application</b><br>
Écris depuis l'adresse e-mail de ton compte à <a href="mailto:{mail}">{mail}</a> avec
l'objet « Supprimer le compte ». Si tu t'es connecté avec Google, utilise
l'adresse de ce compte Google. Nous supprimons ton compte et ta
progression sous 30 jours et te le confirmons par e-mail.</p>

<p><b>Ce qui est supprimé</b><br>
Ton compte (adresse e-mail et données de connexion ; avec la connexion
Google, aussi le nom et l'adresse de la photo de profil que Google
transmet) et la copie de ta progression dans le cloud : les mots appris,
les niveaux réussis, les histoires lues, les jours d'apprentissage, le
temps d'apprentissage, les objectifs du jour, les pièces, les objets
achetés, les vies et les protections de série. Nous n'en gardons rien. Firebase efface ensuite les données de connexion
de ses sauvegardes sous 180 jours. Firebase conserve les adresses IP des
connexions quelques semaines pour se protéger des abus.</p>

<p><b>Sur ton téléphone</b><br>
Si tu supprimes dans l'application, ta progression disparaît aussi du
téléphone. Sinon, supprime l'application ou vide sa mémoire
(<i>Paramètres → Applications → Zmaj → Stockage → Effacer les
données</i>).</p>

<p><b>La sauvegarde d'Android</b><br>
Si tu l'as activée dans ton compte Google, une copie des données de
l'application s'y trouve, et Android la restaure quand tu réinstalles. Tu
la supprimes dans ton compte Google (Google Drive ou Google One →
Sauvegardes) – nous n'y avons pas accès.</p>

<p><b>Ton fichier de sauvegarde</b><br>
Si tu as enregistré un fichier de sauvegarde (jusqu'à la version 1.1 de
l'application, dans <i>Réglages → Sauvegarde</i>), il se trouve
là où tu l'as mis. Celui-là, il faudra que tu le supprimes toi-même – nous
n'y avons pas accès.</p>

<p><b>Si tu nous as écrit</b><br>
Un commentaire envoyé par e-mail reste dans notre boîte mail, avec ton
adresse d'expéditeur. Écris-nous à <a href="mailto:{mail}">{mail}</a> et
nous le supprimons – sous 30 jours.</p>

<p><b>La version complète</b><br>
Elle est liée à ton compte Google dans Google Play, pas à ton compte Zmaj.
Supprimer le compte ne résilie pas un abonnement – tu le résilies dans
Google Play.</p>

<p id="iphone-fr"><b>Sur iPhone ou iPad</b><br>
Dans l'application, la suppression se fait de la même façon : touche ton profil en haut,
puis <i>Supprimer le compte</i>. Si tu t'es connecté avec Apple, tu confirmes la
suppression une fois de plus auprès d'Apple, et l'application révoque en même temps ta
connexion avec Apple. Si tu nous écris sans l'application et que tu as masqué ton adresse
e-mail lors de la connexion, indique-nous l'adresse de relais qui se termine par
@privaterelay.appleid.com. C'est la seule façon de retrouver ton compte. Si tu supprimes
seulement l'application, ta progression disparaît de l'appareil, mais pas ton compte.</p>

<p><b>La version complète sur iPhone ou iPad</b><br>
Elle est liée à ton compte Apple, pas à ton compte Zmaj. Supprimer le compte ne résilie
pas un abonnement – tu le résilies dans <i>Réglages → [ton nom] → Abonnements</i>.</p>
""",
    },
}


def baue_loeschseite():
    """Wie die Rechtstexte: eine Abteilung je Sprache, Umschalter oben.

    Frueher standen hier Deutsch und Englisch untereinander auf einer Seite.
    Bei acht Sprachen wird das unuebersichtlich - wer Tuerkisch liest, soll
    nicht an sieben fremden Fassungen vorbeiscrollen muessen.

    Fehlt eine Sprache in LOESCHEN, springt sie auf Englisch. Eine
    verstaendliche fremde Sprache ist besser als eine leere Seite."""
    mail = post_adresse()
    erste = LOESCHEN[sprachen.GRUNDSPRACHE]
    teile = [kopf("Zmaj – " + erste["titel"]), sprachwahl()]
    for s in sprachen.SPRACHEN:
        code = s["code"]
        l = LOESCHEN.get(code, LOESCHEN["en"])
        # lang zeigt auf die Sprache, die wirklich dasteht - bei einer
        # fehlenden Uebersetzung ist das Englisch, nicht code.
        echt = code if code in LOESCHEN else "en"
        teile.append(
            '<section data-sprache="%s" lang="%s" hidden>\n<h1>%s</h1>\n'
            '<div class="karte recht">%s</div>\n</section>\n'
            % (code, echt, l["titel"], l["text"].replace("{mail}", mail)))
    teile.append(fuss(hier="konto-loeschen.html"))
    schreibe("konto-loeschen.html", "".join(teile))


def baue_startseite():
    """Dieselbe Bauweise wie die uebrigen Seiten.

    Die Knopfbeschriftungen stehen in START; nur das Wort fuer Impressum
    kommt aus sprachen.py, weil die App es selbst anzeigt."""
    mail = post_adresse()
    erste = START[sprachen.GRUNDSPRACHE]
    # erste[0] heisst schon "Bosnisch lernen mit Zmaj" - kein Praefix
    teile = [kopf(erste[0]), sprachwahl()]
    for s in sprachen.SPRACHEN:
        code = s["code"]
        k = START.get(code, START["en"])
        l = LOESCHEN.get(code, LOESCHEN["en"])
        echt = code if code in START else "en"
        teile.append(
            '<section data-sprache="%s" lang="%s" hidden>\n<h1>%s</h1>\n'
            '<div class="karte">\n<p>%s</p>\n'
            '<p><a class="knopf" href="datenschutz.html">%s</a>'
            '<a class="knopf" href="nutzungsbedingungen.html">%s</a>'
            '<a class="knopf" href="konto-loeschen.html">%s</a>'
            '<a class="knopf" href="impressum.html">%s</a></p>\n'
            '<p class="recht">%s <a href="datenschutz-ios.html">%s</a> · '
            '<a href="nutzungsbedingungen-ios.html">%s</a></p>\n'
            '<p class="recht">%s: <a href="mailto:%s">%s</a></p>\n'
            '</div>\n</section>\n'
            % (code, echt, k[0], k[1], k[2], k[3], l["titel"],
               sprachen.texte(code)["set.impressum"],
               START_IOS.get(code, START_IOS["en"]), k[2], k[3],
               k[4], mail, mail))
    teile.append(fuss(hier="index.html"))
    schreibe("index.html", "".join(teile))


# Das Kontaktformular (Weg A, Ajdin am 28.10.2026): der zweite Weg fuer eine
# "schnelle elektronische Kontaktaufnahme" nach § 5 Abs. 1 Nr. 2 DDG, neben
# der E-Mail. Keine Telefonnummer, und es kostet nichts - jetzt nicht und
# spaeter nicht: Firebase im Tarif Spark ohne Zahlungsmittel, die
# Weiterleitung als Apps Script im Gratis-Gmail-Konto
# (kontakt_weiterleitung.gs). Vorschlag und Abwaegung:
# Release/Kontaktformular_Vorschlag.md.
#
# Ablauf beim Absenden: anonym anmelden (accounts:signUp), die Nachricht als
# nachrichten/{uid} ablegen (documents:commit, zeit vom Server), die
# Anmeldung wieder loeschen (accounts:delete). Was erlaubt ist, steht in
# firestore.rules - die Grenzen hier muessen dazu passen
# (tests/test_kontakt.py).
#
# Projekt-ID und Web-API-Schluessel kommen aus derselben cloud_zugang.json
# wie fuer die App. Der Schluessel ist kein Geheimnis im engeren Sinn (er
# steht auch in jeder App), aber er gehoert zu genau diesem Projekt und
# steht deshalb nie im Repository, nur in der gebauten Seite.
KONTAKT_HOSTS = ("https://identitytoolkit.googleapis.com", "https://firestore.googleapis.com")
NACHRICHT_MAX = 5000
ADRESSE_MAX = 254
# type="email" laesst nur druckbares ASCII durch, wie die Regel in
# firestore.rules. Das Muster verlangt dazu einen Punkt in der Domain:
# type="email" allein liesse auch "a@b" durch, und Firestore lehnte die
# Nachricht dann ab.
ADRESSE_MUSTER = r"[^@\s]+@[^@\s]+\.[^@\s]+"

KONTAKT_STIL = """
.kontakt label{display:block;font-weight:700;margin:16px 0 6px}
.kontakt textarea,.kontakt input{width:100%;font:inherit;color:var(--text);background:var(--bg);
  border:1px solid var(--linie);border-radius:12px;padding:11px 13px}
.kontakt textarea{min-height:170px;resize:vertical}
.kontakt textarea:focus,.kontakt input:focus{outline:2px solid var(--blau);outline-offset:1px}
.kontakt button{font:inherit;font-weight:700;cursor:pointer;margin-top:8px;padding:12px 22px;
  border-radius:12px;border:0;background:var(--blau);color:#fff}
.kontakt button:disabled{opacity:.55;cursor:default}
.falle{position:absolute;left:-10000px;width:1px;height:1px;overflow:hidden}
.meldung{min-height:1.6em;margin:14px 0 0;font-weight:700}
.meldung.gut{color:var(--gelb)}
.meldung.schlecht{color:#FF8A80}
"""

# Das Skript des Formulars. Nutzereingaben gehen nur ueber value und
# textContent in die Seite, nie ueber innerHTML (tests/test_kontakt.py).
KONTAKT_SKRIPT = """
(function(){
  var PROJEKT = __PROJEKT__, SCHLUESSEL = __SCHLUESSEL__;
  var KONTO = 'https://identitytoolkit.googleapis.com/v1/accounts:';
  var DOKUMENTE = 'https://firestore.googleapis.com/v1/projects/' + encodeURIComponent(PROJEKT)
    + '/databases/(default)/documents';
  var formulare = document.querySelectorAll('form.kontakt');
  var laeuft = false;

  // Nach 20 Sekunden ohne Antwort gilt es als gescheitert, wie in der App
  // (cloudFirestore in web/index.html). Kein Netz traegt netz - die Seite
  // sagt dann "Keine Verbindung" statt "hat nicht geklappt".
  async function senden(url, daten, ausweis){
    var ab = new AbortController();
    var uhr = setTimeout(function(){ ab.abort(); }, 20000);
    var kopf = {'Content-Type': 'application/json'};
    if(ausweis) kopf.Authorization = 'Bearer ' + ausweis;
    try{
      var r;
      try{
        r = await fetch(url, {method: 'POST', headers: kopf, body: JSON.stringify(daten),
                              cache: 'no-store', credentials: 'omit', signal: ab.signal});
      }catch(e){ var n = new Error('netz'); n.netz = true; throw n; }
      if(!r.ok) throw new Error('status ' + r.status);
      return await r.json();
    }finally{ clearTimeout(uhr); }
  }

  // Anonym anmelden, die Nachricht unter der eigenen uid ablegen, die
  // Anmeldung wieder loeschen. zeit setzt der Server (firestore.rules:
  // zeit == request.time), exists: false macht daraus ein reines Anlegen.
  async function ablegen(text, antwort, sprache){
    var konto = await senden(KONTO + 'signUp?key=' + encodeURIComponent(SCHLUESSEL), {returnSecureToken: true});
    if(!konto || typeof konto.localId !== 'string' || !konto.localId || !konto.idToken) throw new Error('anmeldung');
    try{
      await senden(DOKUMENTE + ':commit', {writes: [{
        update: {name: 'projects/' + PROJEKT + '/databases/(default)/documents/nachrichten/' + konto.localId,
                 fields: {text: {stringValue: text}, antwort: {stringValue: antwort},
                          sprache: {stringValue: sprache}}},
        updateTransforms: [{fieldPath: 'zeit', setToServerValue: 'REQUEST_TIME'}],
        currentDocument: {exists: false}}]}, konto.idToken);
    }finally{
      // Auch wenn das Ablegen scheiterte: Die anonyme Anmeldung soll nicht
      // liegen bleiben. Klappt das Loeschen nicht, kann sie trotzdem nichts
      // mehr - die Regeln erlauben ihr genau ein Dokument.
      try{ await senden(KONTO + 'delete?key=' + encodeURIComponent(SCHLUESSEL), {idToken: konto.idToken}); }catch(e){}
    }
  }

  function melden(form, art){
    var m = form.querySelector('.meldung');
    m.textContent = art ? (form.dataset[art] || '') : '';
    m.className = 'meldung' + (art === 'danke' ? ' gut' : (art === 'fehler' || art === 'keinNetz') ? ' schlecht' : '');
  }

  function fertig(form){
    formulare.forEach(function(f){ f.reset(); melden(f, null); });
    melden(form, 'danke');
  }

  formulare.forEach(function(form){
    var knopf = form.querySelector('button[type="submit"]');
    // Ohne Skript bleibt der Knopf aus: Ein Formular ohne fetch schickte
    // die Nachricht sonst an GitHub Pages statt an uns.
    knopf.disabled = false;
    // Dasselbe Feld in den anderen Sprachen mitfuehren. Wer die Sprache
    // wechselt, saehe sonst ein leeres Formular.
    form.addEventListener('input', function(ev){
      var name = ev.target.name;
      if(name !== 'nachricht' && name !== 'antwort') return;
      formulare.forEach(function(f){ if(f !== form) f.elements[name].value = ev.target.value; });
    });
    form.addEventListener('submit', async function(ev){
      ev.preventDefault();
      if(laeuft) return;
      var feld = form.elements;
      var text = feld.nachricht.value.trim();
      var antwort = feld.antwort.value.trim();
      if(!text){ feld.nachricht.value = ''; form.reportValidity(); return; }
      // Das Fallenfeld "website" sieht und fuellt nur ein Programm. Dann
      // tut die Seite so, als sei alles angekommen, und schickt nichts.
      if(feld.website.value){ fertig(form); return; }
      laeuft = true;
      knopf.disabled = true;
      melden(form, 'sendet');
      try{
        await ablegen(text, antwort, form.dataset.sprache);
        fertig(form);
      }catch(e){
        melden(form, e && e.netz ? 'keinNetz' : 'fehler');
      }finally{
        laeuft = false;
        knopf.disabled = false;
      }
    });
  });
})();
"""

# Eine Abteilung je Sprache, wie bei den Rechtstexten. Jede hat ihr eigenes
# Formular, damit Beschriftungen und Meldungen ohne Skript im HTML stehen.
# Der Knopf ist ausgeschaltet, bis das Skript laeuft.
KONTAKT_ABTEILUNG = """<section data-sprache="%(code)s" lang="%(code)s" hidden>
<h1>%(titel)s</h1>
<div class="karte">
<p>%(einleitung)s</p>
<noscript><p class="recht">%(ohne_skript)s</p></noscript>
<form class="kontakt" data-sprache="%(code)s" method="post" data-sendet="%(sendet)s" data-danke="%(danke)s" data-fehler="%(fehler)s" data-kein-netz="%(kein_netz)s">
<label for="nachricht-%(code)s">%(nachricht)s</label>
<textarea id="nachricht-%(code)s" name="nachricht" rows="7" maxlength="%(nmax)d" required></textarea>
<label for="antwort-%(code)s">%(antwort)s</label>
<input id="antwort-%(code)s" name="antwort" type="email" maxlength="%(amax)d" pattern="%(muster)s" autocomplete="email" required>
<div class="falle" aria-hidden="true"><label for="website-%(code)s">Website</label><input id="website-%(code)s" name="website" type="text" tabindex="-1" autocomplete="off"></div>
<p class="recht">%(hinweis)s</p>
<button type="submit" disabled>%(senden)s</button>
<p class="meldung" role="status" aria-live="polite"></p>
</form>
%(rechtstexte)s
</div>
</section>
"""

# Unter dem Formular die Rechtstexte beider Fassungen (060ccad, 20.11.2026):
# Android und Rechner, darunter iPhone und iPad. Die Linknamen aus START.
KONTAKT_RECHT = {
    "de": ("Rechtstexte für Android:", "Für iPhone und iPad:"),
    "en": ("Legal texts for Android:", "For iPhone and iPad:"),
    "tr": ("Android için yasal metinler:", "iPhone ve iPad için:"),
    "sv": ("Juridiska texter för Android:", "För iPhone och iPad:"),
    "nl": ("Juridische teksten voor Android:", "Voor iPhone en iPad:"),
    "nb": ("Juridiske tekster for Android:", "For iPhone og iPad:"),
    "da": ("Juridiske tekster til Android:", "Til iPhone og iPad:"),
    "fr": ("Textes juridiques pour Android :", "Pour iPhone et iPad :"),
}


def kontakt_zugang(datei=None):
    """Projekt-ID und Web-API-Schluessel fuer kontakt.html aus der privaten
    Huelle (cloud_zugang.json, dieselbe Datei wie fuer die App), oder None
    ohne Datei. Bricht ab, wenn ein Wert nicht die Form hat, die auch
    app_bauen.py verlangt - ohne den Wert in der Meldung zu zeigen."""
    datei = datei or os.path.join(huelle.ordner(), "cloud_zugang.json")
    if not os.path.exists(datei):
        return None
    with io.open(datei, encoding="utf-8") as f:
        try:
            werte = json.load(f)
        except ValueError:
            raise SystemExit("ABBRUCH: %s ist kein gueltiges JSON." % datei)
    zugang = {}
    for name in ("projekt", "schluessel"):
        wert = werte.get(name) if isinstance(werte, dict) else None
        if not isinstance(wert, str) or not re.fullmatch(app_bauen.CLOUD_MUSTER[name], wert):
            raise SystemExit("ABBRUCH: In %s fehlt '%s' oder hat nicht die erwartete Form."
                             % (datei, name))
        zugang[name] = wert
    return zugang


def csp_hash(inhalt):
    """Der Fingerabdruck eines eingebetteten Skripts oder Stils fuer die
    Content-Security-Policy."""
    return "'sha256-%s'" % base64.b64encode(hashlib.sha256(inhalt.encode("utf-8")).digest()).decode("ascii")


def baue_kontaktseite(zugang):
    """kontakt.html, oder nichts ohne Zugang.

    Ohne Zugang wird eine kontakt.html aus einem frueheren Lauf geloescht:
    Online stuende sonst ein Formular, das weder Impressum noch
    Datenschutzerklaerung nennen.

    Die Content-Security-Policy erlaubt nur die beiden eingebetteten Skripte
    und den Stil (per Fingerabdruck), Bilder von hier und Verbindungen zu
    genau den zwei Adressen von Firebase. form-action 'none' verhindert,
    dass ein Formular ohne Skript die Nachricht an GitHub Pages schickt."""
    pfad = os.path.join(ZIEL, "kontakt.html")
    if zugang is None:
        if os.path.exists(pfad):
            os.remove(pfad)
            print("  %-26s entfernt (kein Formular)" % "kontakt.html")
        return
    mail = post_adresse()
    link = '<a href="mailto:%s">%s</a>' % (mail, mail)
    skript = (KONTAKT_SKRIPT.replace("__PROJEKT__", json.dumps(zugang["projekt"]))
              .replace("__SCHLUESSEL__", json.dumps(zugang["schluessel"])))
    csp = ("default-src 'none'; script-src %s %s; style-src %s; img-src 'self'; "
           "connect-src %s; form-action 'none'; base-uri 'none'"
           % (csp_hash(SKRIPT), csp_hash(skript), csp_hash(STIL + KONTAKT_STIL), " ".join(KONTAKT_HOSTS)))
    erste = sprachen.kontakt_texte(sprachen.GRUNDSPRACHE)
    teile = [kopf("Zmaj – " + escape(erste["titel"]), csp=csp, stil=KONTAKT_STIL), sprachwahl()]
    for s in sprachen.SPRACHEN:
        k = sprachen.kontakt_texte(s["code"])
        werte = {"code": s["code"], "nmax": NACHRICHT_MAX, "amax": ADRESSE_MAX,
                 "muster": escape(ADRESSE_MUSTER, quote=True)}
        # Reiner Text wird maskiert, in Attributen samt Anfuehrungszeichen.
        # einleitung, hinweis und ohne_skript tragen eigenes HTML (Links)
        # wie die Rechtstexte.
        for name in ("titel", "nachricht", "antwort", "senden"):
            werte[name] = escape(k[name], quote=False)
        for name in ("sendet", "danke", "fehler", "kein_netz"):
            werte[name] = escape(k[name], quote=True)
        for name in ("einleitung", "hinweis", "ohne_skript"):
            werte[name] = k[name].replace("{mail}", link)
        r = KONTAKT_RECHT.get(s["code"], KONTAKT_RECHT["en"])
        st = START.get(s["code"], START["en"])
        werte["rechtstexte"] = (
            '<p class="recht">%s <a href="datenschutz.html">%s</a> · '
            '<a href="nutzungsbedingungen.html">%s</a><br>%s <a href="datenschutz-ios.html">%s</a> · '
            '<a href="nutzungsbedingungen-ios.html">%s</a></p>' % (r[0], st[2], st[3], r[1], st[2], st[3]))
        teile.append(KONTAKT_ABTEILUNG % werte)
    teile.append(fuss(hier="kontakt.html", skript_dazu=skript))
    schreibe("kontakt.html", "".join(teile))


# Die Linkseite fuer die Profile (Ajdin am 31.10.2026: "ja ist besser so ein
# linktree", Weg B in Release/Social_Media_Recherche_2026-10-31.md, 5.1).
# TikTok hat nur ein Linkfeld; dort steht links.html?von=tiktok, und von hier
# geht es mit einem Tipp zu Google Play oder zum Impressum. Instagram und
# YouTube bekommen dieselbe Seite mit ?von=instagram und ?von=youtube.
#
# Der Play-Link traegt den Kanal wie in Abschnitt 4.2 URL-codiert im
# Parameter referrer= - nur so wertet die Play Console "UTM-Quelle" aus.
# Den Kanal setzt ein kleines Skript aus ?von=; ohne Skript gilt der Link im
# HTML mit utm_source=linkseite, der Knopf funktioniert also immer.
#
# Seit 12.11.2026 (Ajdin am 11.11.: "die link seite so machen das dieser
# link den du mir geschickt hast drin ist wenn man drauf klickt"): Die
# Kennung ist utm_source=<kanal>&utm_medium=bio, wie im geschickten Link.
# Vorher hiess es utm_source=web&utm_medium=social&utm_campaign=bio. Kommt
# jemand ohne ?von= oder mit einem anderen Wert, heisst die Quelle
# "linkseite" statt "web" - so ist in der Play Console klar, dass er ueber
# diese Seite kam und nicht ueber den In-App-Link (app_teilen) oder die
# Suche. Die Console zeigt UTM-Quelle und UTM-Kampagne; utm_medium sieht
# man dort nicht, der Kanal steckt aber ohnehin in utm_source.
#
# Kein Zaehler, keine Cookies, kein localStorage: Die Seite liest und
# speichert nichts auf dem Geraet, sonst braeuchte es nach § 25 TDDDG eine
# Einwilligung. Deshalb merkt sie sich die Sprache auch nicht, anders als
# die uebrigen Seiten (SKRIPT), sondern nimmt jedes Mal die des Browsers.
# ?von= liest das Skript nur aus der Adresse, die der Browser ohnehin hat;
# gezaehlt wird erst bei Google Play, nicht hier.
PAKET = "de.smartdragon.zmaj"
PLAY = "https://play.google.com/store/apps/details?id=" + PAKET
KANAELE = ("tiktok", "instagram", "youtube")
OHNE_KANAL = "linkseite"
REFERRER = "utm_source=%s&utm_medium=bio"


def play_link(quelle=OHNE_KANAL):
    """Der Play-Link mit der Kampagnen-Kennung, seit 12.11.2026:
    ...&referrer=utm_source%3Dinstagram%26utm_medium%3Dbio"""
    return PLAY + "&referrer=" + quote(REFERRER % quelle, safe="")


# KI-Hinweis und Markenhinweis je Sprache. "KI" oder "AI" wie in
# set.ki_stimme der jeweiligen Sprache. Die uebrigen Beschriftungen kommen
# aus START, sprachen.py und kontakt_texte(), wie auf der Startseite.
#
# Den Markenhinweis verlangen Googles Regeln fuer das Abzeichen (31.10.2026,
# grafik/marken/QUELLEN.md). Die Fassungen anderer Sprachen wie in den
# Markenhinweisen von Brother, Denon und Marantz in der jeweiligen Sprache;
# Deutsch mit Durchkopplung (Google-Play-Logo).
LINKS = {
    "de": {"ki": "Figuren und Stimmen mit KI erstellt",
           "marke": "Google Play und das Google-Play-Logo sind Marken von Google LLC."},
    "en": {"ki": "Characters & voices made with AI",
           "marke": "Google Play and the Google Play logo are trademarks of Google LLC."},
    "tr": {"ki": "Karakterler ve sesler yapay zekâ ile oluşturuldu",
           "marke": "Google Play ve Google Play logosu, Google LLC'nin ticari markalarıdır."},
    "sv": {"ki": "Figurer och röster skapade med AI",
           "marke": "Google Play och Google Play-logotypen är varumärken som tillhör Google LLC."},
    "nl": {"ki": "Personages en stemmen gemaakt met AI",
           "marke": "Google Play en het Google Play-logo zijn handelsmerken van Google LLC."},
    "nb": {"ki": "Figurer og stemmer laget med KI",
           "marke": "Google Play og Google Play-logoen er varemerker for Google LLC."},
    "da": {"ki": "Figurer og stemmer lavet med AI",
           "marke": "Google Play og Google Play-logoet er varemærker, der tilhører Google LLC."},
    "fr": {"ki": "Personnages et voix créés avec l'IA",
           "marke": "Google Play et le logo Google Play sont des marques de Google LLC."},
}

# Der Knopf zu Google Play ist Googles Abzeichen, unveraendert und in der
# Sprache der Seite (Ajdin am 31.10.2026: "den google play knopf"; Regeln
# und Quelle in grafik/marken/QUELLEN.md). Je Sprache die Datei aus
# grafik/marken/google-play und der Text auf dem Abzeichen als alt - so
# steckt der sichtbare Text im Namen des Links (WCAG 2.5.3). Norwegisch
# heisst bei Google "no". Auf der Seite liegen sie als google-play-<code>.png.
ABZEICHEN_ORDNER = os.path.join(ORDNER, "grafik", "marken", "google-play")
ABZEICHEN = {
    "de": ("de_badge_web_generic.png", "Jetzt bei Google Play"),
    "en": ("en_badge_web_generic.png", "Get it on Google Play"),
    "tr": ("tr_badge_web_generic.png", "Google Play'den indirin"),
    "sv": ("sv_badge_web_generic.png", "Ladda ned på Google Play"),
    "nl": ("nl_badge_web_generic.png", "Ontdek het op Google Play"),
    "nb": ("no_badge_web_generic.png", "Last ned på Google Play"),
    "da": ("da_badge_web_generic.png", "Hent i Google Play"),
    "fr": ("fr_badge_web_generic.png", "Disponible sur Google Play"),
}
# Alle Dateien sind 646 x 250. Das englische Abzeichen steht darin mit 41 px
# durchsichtigem Rand ringsum (564 x 168), die uebrigen sieben fuellen die
# Breite und haben nur oben und unten 29 px (646 x 192). LINKS_STIL gleicht
# das aus: Sichtbar ist jedes Abzeichen gleich gross, rund 202 x 60 px.
ABZEICHEN_MIT_RAND = ("en",)

# Der App Store (Ajdin am 20.11.2026: "ah wir müssten noch beim linktree
# noch den app store link rein machen"). Seit 23.11.2026 ist Zmaj auch in
# der EU im App Store, und online steht die Fassung mit App-Store-Knopf.
# Die baut "seite_bauen.py --appstore" (oder APP_STORE_LIVE = True) nach
# github-seite-appstore; NUR diesen Ordner hochladen. Ohne --appstore
# entsteht in github-seite die alte Fassung ohne App Store - die bleibt
# vorerst der Standard, weil die Tests beide Fassungen nebeneinander
# pruefen. Wie hochgeladen wird: Release/Linkseite_AppStore_Upload.md.
#
# Den Kanal traegt der Link wie bei Google Play, hier in Apples
# Kampagnen-Kennung ct= (App Store Connect, App Analytics, Kampagnen):
# ?ct=tiktok, ?ct=instagram, ?ct=youtube, sonst ?ct=linkseite. Gezaehlt wird
# eine Kampagne in App Analytics nur mit dem Anbieter-Kennzeichen pt= dazu.
# Es steht in App Store Connect unter App Analytics > Kampagnen > Kampagnen-
# Link erstellen und ist kein Geheimnis (es steht in jedem solchen Link).
# Leer gibt es nur ct=; der Link funktioniert trotzdem.
APP_STORE_LIVE = False
APP_STORE_ZIEL = os.path.join(ORDNER, "github-seite-appstore")
APPLE_ID = "6834527008"
APP_STORE = "https://apps.apple.com/app/id" + APPLE_ID
APP_STORE_PT = ""


def app_store_link(quelle=OHNE_KANAL):
    """Der App-Store-Link mit der Kampagnen-Kennung: ...id6834527008?ct=tiktok,
    mit APP_STORE_PT in der Form, die App Store Connect selbst erzeugt
    (?pt=...&ct=...&mt=8)."""
    if APP_STORE_PT:
        return APP_STORE + "?pt=%s&ct=%s&mt=8" % (quote(APP_STORE_PT, safe=""), quote(quelle, safe=""))
    return APP_STORE + "?ct=" + quote(quelle, safe="")


# Apples Abzeichen, unveraendert in der Sprache der Seite, schwarz wie Apple
# es bevorzugt, sobald ein zweites Abzeichen danebensteht (Regeln und
# Quelle in grafik/marken/QUELLEN.md). Der Text auf dem Abzeichen ist das
# alt, wie bei Google Play. Norwegisch heisst bei Apple "no-no" (nb-no
# liefert das englische). Auf der Seite liegen sie als app-store-<code>.svg.
APPLE_ORDNER = os.path.join(ORDNER, "grafik", "marken", "app-store")
APPLE_ABZEICHEN = {
    "de": ("download_on_the_app_store_black_de-de.svg", "Laden im App Store"),
    "en": ("download_on_the_app_store_black_en-us.svg", "Download on the App Store"),
    "tr": ("download_on_the_app_store_black_tr-tr.svg", "App Store’dan İndirin"),
    "sv": ("download_on_the_app_store_black_sv-se.svg", "Hämta i App Store"),
    "nl": ("download_on_the_app_store_black_nl-nl.svg", "Download in de App Store"),
    "nb": ("download_on_the_app_store_black_no-no.svg", "Last ned fra App Store"),
    "da": ("download_on_the_app_store_black_da-dk.svg", "Hent i App Store"),
    "fr": ("download_on_the_app_store_black_fr-fr.svg", "Télécharger dans l’App Store"),
}

# Apples Hinweis, in der Form "Apple, das Apple-Logo und App Store sind
# Marken der Apple Inc." aus Apples Richtlinien (Credit Lines). Die Namen
# ("das Apple-Logo", "Apples logotyp" ...) wie in Apples eigenen
# Markenhinweisen der jeweiligen Sprache auf support.apple.com.
APPLE_MARKE = {
    "de": "Apple, das Apple-Logo und App Store sind Marken der Apple Inc.",
    "en": "Apple, the Apple logo and App Store are trademarks of Apple Inc.",
    "tr": "Apple, Apple logosu ve App Store, Apple Inc.'in ticari markalarıdır.",
    "sv": "Apple, Apples logotyp och App Store är varumärken som tillhör Apple Inc.",
    "nl": "Apple, het Apple logo en App Store zijn handelsmerken van Apple Inc.",
    "nb": "Apple, Apple-logoen og App Store er varemerker for Apple Inc.",
    "da": "Apple, Apple-logoet og App Store er varemærker tilhørende Apple Inc.",
    "fr": "Apple, le logo Apple et App Store sont des marques d'Apple Inc.",
}

# Groesse: so hoch wie das Google-Abzeichen (sichtbar 60 px, Apple verlangt
# mindestens 40 px), aber nie breiter als es (202 px) - Google verlangt,
# dass sein Abzeichen gleich gross oder groesser ist als die anderen. Das
# trifft nur das tuerkische, das breiteste: 202 x 53 px. Freiraum: Beide
# verlangen ein Viertel der Hoehe (15 px); zwischen den Abzeichen sind es
# 16 px, oben und unten 24 px wie bisher.
APPLE_HOEHE = 60
APPLE_BREITE_MAX = 202
APPLE_FORM = re.compile(r'<svg id="livetype" xmlns="http://www\.w3\.org/2000/svg" width="([0-9.]+)" '
                        r'height="40" viewBox="0 0 \1 40">')
APPLE_VERBOTEN = re.compile(r"(?i)<script|<style|<image|<use|<foreignobject|<a[\s>]|<!|<\?|href|"
                            r"url\(|javascript:|\son[a-z]+\s*=")


def apple_abzeichen(code):
    """Breite und Hoehe in px, mit der das Abzeichen auf der Seite steht.
    Bricht ab, wenn die Datei nicht wie Apples Abzeichen aussieht (svg mit
    40 Einheiten Hoehe) oder etwas enthaelt, das ein Bild nicht braucht -
    dann ist es nicht mehr die heruntergeladene Datei."""
    pfad = os.path.join(APPLE_ORDNER, APPLE_ABZEICHEN[code][0])
    with io.open(pfad, encoding="utf-8") as f:
        text = f.read()
    treffer = APPLE_FORM.match(text)
    if not treffer or APPLE_VERBOTEN.search(text) or not text.rstrip().endswith("</svg>"):
        raise SystemExit("ABBRUCH: %s ist nicht Apples Abzeichen." % pfad)
    breite = float(treffer.group(1)) * APPLE_HOEHE / 40
    if breite <= APPLE_BREITE_MAX:
        return round(breite), APPLE_HOEHE
    return APPLE_BREITE_MAX, round(APPLE_HOEHE * APPLE_BREITE_MAX / breite)


# Im Stil nur, was dazukommt: Die beiden Abzeichen untereinander, mittig.
# a.play behaelt seine Breite, verliert nur den eigenen Abstand; das img
# des App Store bekommt seine Hoehe aus width/height und dem Seitenverhaeltnis
# der Datei (height:auto), so wird nichts verzerrt.
APPLE_STIL = """
.stores{display:flex;flex-direction:column;align-items:center;gap:16px;margin:24px 0}
.stores .play{margin:0}
.appstore{display:block}
.appstore img{display:block;height:auto}
.appstore:focus-visible{outline:3px solid var(--gelb);outline-offset:2px}
"""

# Kommt an die Stelle __APPLE__ in LINKS_SKRIPT (ohne App Store steht dort
# nur die Leerzeile, die immer da war). Der Kanal wie bei Google Play.
# Seit 23.11.2026 (bc42666 auf der Seite) stehen beide Abzeichen auf jedem
# Geraet da, auch auf Android, und immer der App Store zuerst - so steht er
# auch im HTML. Apple verlangt woertlich "Place the App Store badge first
# in the lineup of badges" (Richtlinien, 20.11.2026 nachgelesen). Bis dahin
# nahm das Skript auf Android Apples Abzeichen heraus. ua und ios werden
# nicht mehr gebraucht, bleiben aber stehen: So hat das Skript denselben
# Fingerabdruck in der Content-Security-Policy wie die Seite, die online ist.
APPLE_SKRIPT = """  var APPLE = __APPLE_LINK__;
  document.querySelectorAll('a.appstore').forEach(function(a){ a.href = APPLE.replace('__QUELLE__', quelle); });
  var ua = navigator.userAgent || '';
  var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  /* Beide Store-Knöpfe auf allen Geräten, App Store zuerst. */"""

# Die drei Profile als grosse Knoepfe, in Ajdins Reihenfolge ("insta tiktok
# und yt"). Je Profil der Name aus SOZIAL und das Zeichen aus
# grafik/marken/simple-icons (Simple Icons, CC0, unveraendert). Die Farbe
# setzt LINKS_STIL ueber die Klasse: weiss auf der Markenfarbe, YouTube rot
# auf weiss wie sein eigenes Zeichen.
PROFIL_REIHE = ("Instagram", "TikTok", "YouTube")
PROFIL_NAME = "@zmaj.learnbosnian"
MARKEN_ORDNER = os.path.join(ORDNER, "grafik", "marken", "simple-icons")
SVG_FORM = re.compile(r'<svg role="img" viewBox="(0 0 24 24)" xmlns="http://www\.w3\.org/2000/svg">'
                      r'<title>([^<]+)</title><path d="([-0-9.,a-zA-Z ]+)"/></svg>\s*')


def marken_zeichen(name):
    """viewBox und Pfad eines Zeichens aus grafik/marken/simple-icons,
    unveraendert. Bricht ab, wenn die Datei nicht genau die Form von Simple
    Icons hat (ein svg mit Titel und einem Pfad) - dann ist es nicht mehr
    die heruntergeladene Datei."""
    pfad = os.path.join(MARKEN_ORDNER, name.lower() + ".svg")
    with io.open(pfad, encoding="utf-8") as f:
        treffer = SVG_FORM.fullmatch(f.read())
    if not treffer or treffer.group(2) != name:
        raise SystemExit("ABBRUCH: %s hat nicht die Form von Simple Icons." % pfad)
    return treffer.group(1), treffer.group(3)


# Die Seite ist dunkel wie alle anderen; color-scheme sagt das auch dem
# Browser, damit ein erzwungener Dunkelmodus (manche In-App-Browser) die
# Farben nicht umdreht.
#
# Das Abzeichen: Ajdin am 01.11.2026: "beim linktree ist alles super nur das
# google play button ist zu gross". Es war so breit wie die Knoepfe darunter
# und damit 108 px hoch. Jetzt steht es mittig, sichtbar 202 px breit und
# 60 px hoch - etwa so hoch wie die Knoepfe (68 px), das schwarze Feld wirkt
# ohnehin groesser. a.play ist genau so gross wie das sichtbare Abzeichen:
# Den durchsichtigen Rand der Datei ziehen negative Abstaende ab (oben und
# unten 29/646 der Breite, beim englischen ringsum 41/564, das Bild dafuer
# um 646/564 breiter), a.play schneidet ihn ab - vom Abzeichen selbst fehlt
# kein Pixel. Den Freiraum, den Google ringsum verlangt (ein Viertel der
# Hoehe, hier 15 px), geben die 24 px Abstand oben und unten; seitlich
# bleiben auf dem Handy rund 80 px.
#
# Kontakt, Impressum, Datenschutz und Nutzungsbedingungen stehen klein unten
# (Ajdin: "das interessiert vielleicht 1% der leute"), aber lesbar: 13 px in
# --leise (Kontrast 8:1 auf --bg), unterstrichen, und mit Polster, damit
# jeder Verweis mindestens 24 px hoch ist (WCAG 2.5.8). "Impressum" heisst
# in jeder Sprache so, wie es die Seite impressum.html nennt (§ 5 DDG:
# leicht erkennbar und unmittelbar erreichbar). Eine Zeile reicht auf dem
# Handy fuer Englisch, Tuerkisch, Niederlaendisch und Daenisch; die anderen
# brechen um - deshalb Abstand statt " · ", sonst haengt am Zeilenende ein
# Punkt.
LINKS_STIL = """
:root{color-scheme:dark}
[hidden]{display:none!important}
.links,.wrap>footer{max-width:420px;margin-left:auto;margin-right:auto;text-align:center}
.bild{display:block;width:88px;height:88px;margin:0 auto 12px;border-radius:22px}
.links h1{font-size:23px;line-height:1.25;margin:0 0 6px}
.bio{color:var(--leise);font-size:15px;line-height:1.5;margin:0}
.play{display:block;width:202px;margin:24px auto;overflow:hidden}
.play img{display:block;width:100%;height:auto;margin:-4.489% 0}
.play img.rand{width:114.54%;margin:-7.27%}
.profile{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.profile a{display:flex;align-items:center;gap:14px;min-height:68px;padding:11px 16px;border-radius:16px;
  background:var(--karte);border:1px solid var(--linie);color:var(--text);text-decoration:none;text-align:left}
.profile a:hover{border-color:var(--blau);color:var(--text)}
.symbol{flex:none;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:12px}
.symbol svg{display:block;width:26px;height:26px;fill:#fff}
.instagram .symbol{background:#FF0069}
.tiktok .symbol{background:#000;box-shadow:inset 0 0 0 1px #2E3F75}
.youtube .symbol{background:#fff}
.youtube .symbol svg{fill:#FF0000}
.name{font-size:18px;font-weight:800;line-height:1.25}
.name small{display:block;font-size:13px;font-weight:600;color:var(--leise)}
.play:focus-visible,.profile a:focus-visible,.wrap>footer a:focus-visible{outline:3px solid var(--gelb);outline-offset:2px}
.wrap>footer{margin-top:22px;line-height:1.5}
.wrap>footer nav{display:flex;flex-wrap:wrap;justify-content:center;column-gap:16px}
.wrap>footer a{display:inline-block;padding:4px 2px;color:var(--leise);text-underline-offset:2px}
.wrap>footer a:hover{color:var(--text)}
.wrap>footer p{margin:6px 0 0}
.wrap>footer .zeichen{font-size:12px}
.wrap>footer .sprachen{justify-content:center;gap:6px;margin:18px 0 0}
.wrap>footer .sprachen button{padding:4px 10px}
"""

# Kanal und Sprache. Die Sprache wie im SKRIPT der anderen Seiten, aber ohne
# localStorage (siehe oben): die erste aus der Liste des Handys, die es hier
# gibt (Ajdin am 31.10.2026: "je nachdem was die person hat"), sonst
# Englisch - die Profile sind englisch. Die Sprachknoepfe erscheinen erst
# mit Skript, ohne taeten sie nichts.
LINKS_SKRIPT = """
(function(){
  var KANAELE = __KANAELE__, LINK = __LINK__, OHNE = __OHNE__;
  var von = '';
  try{ von = (new URLSearchParams(location.search).get('von') || '').toLowerCase(); }catch(e){}
  var quelle = KANAELE.indexOf(von) >= 0 ? von : OHNE;
  document.querySelectorAll('a.play').forEach(function(a){ a.href = LINK.replace('__QUELLE__', quelle); });
__APPLE__
  var knoepfe = document.querySelectorAll('.sprachen button');
  var teile = document.querySelectorAll('section[data-sprache]');
  var fuesse = document.querySelectorAll('[data-fuss]');
  var da = {};
  teile.forEach(function(s){ da[s.dataset.sprache] = true; });
  function kurz(tag){
    var code = String(tag || '').slice(0, 2).toLowerCase();
    return (code === 'no' || code === 'nn') ? 'nb' : code;
  }
  function zeige(code){
    if(!da[code]) code = 'en';
    teile.forEach(function(s){ s.hidden = s.dataset.sprache !== code; });
    fuesse.forEach(function(f){ f.hidden = f.dataset.fuss !== code; });
    knoepfe.forEach(function(b){ b.setAttribute('aria-current', b.dataset.sprache === code); });
    document.documentElement.lang = code;
  }
  knoepfe.forEach(function(b){ b.addEventListener('click', function(){ zeige(b.dataset.sprache); }); });
  document.querySelector('.sprachen').hidden = false;
  var wunsch = [].concat(navigator.languages || [], navigator.language || []);
  var start = 'en';
  for(var i = 0; i < wunsch.length; i++){
    if(da[kurz(wunsch[i])]){ start = kurz(wunsch[i]); break; }
  }
  zeige(start);
})();
"""

# Eine Abteilung je Sprache; ohne Skript steht die englische da. Die
# Abzeichen der versteckten Sprachen laedt der Browser erst, wenn sie
# gezeigt werden (loading="lazy").
LINKS_ABTEILUNG = """<section data-sprache="%(code)s" lang="%(echt)s"%(versteckt)s>
<h1>%(titel)s</h1>
<p class="bio">%(bio)s</p>
<a class="play" href="%(play_link)s"><img%(rand)s src="%(bild)s" width="646" height="250" alt="%(alt)s"%(laden)s></a>
</section>
"""

# Mit App Store: beide Abzeichen in einem .stores, der App Store zuerst.
LINKS_ABTEILUNG_APPLE = LINKS_ABTEILUNG.replace(
    '<a class="play"',
    '<div class="stores">\n<a class="appstore" href="%(apple_link)s"><img src="%(apple_bild)s" '
    'width="%(apple_breite)d" height="%(apple_hoehe)d" alt="%(apple_alt)s"%(laden)s></a>\n<a class="play"', 1
).replace("</a>\n</section>", "</a>\n</div>\n</section>", 1)

LINKS_PROFIL = ('<li><a class="%(klasse)s" href="%(adresse)s" rel="noopener">'
                '<span class="symbol"><svg viewBox="%(box)s" aria-hidden="true" focusable="false">'
                '<path d="%(pfad)s"/></svg></span>'
                '<span class="name">%(name)s <small>%(profil)s</small></span></a></li>\n')

# Unten, je Sprache: die vier Verweise in einer Zeile, der KI-Hinweis und
# der Markenhinweis zum Abzeichen. Ohne Skript die englische Fassung.
LINKS_FUSS = """<div data-fuss="%(code)s" lang="%(echt)s"%(versteckt)s>
<nav>%(verweise)s</nav>
<p class="ki">%(ki)s</p>
<p class="zeichen">%(marke)s</p>
</div>
"""
# Mit App Store steht Apples Hinweis vor dem von Google, in der Reihenfolge
# der Abzeichen.
LINKS_FUSS_APPLE = LINKS_FUSS.replace('<p class="zeichen">%(marke)s</p>\n',
                                      '<p class="zeichen">%(apple_marke)s</p>\n'
                                      '<p class="zeichen">%(marke)s</p>\n', 1)


def baue_linkseite(app_store=False):
    """links.html und die acht Abzeichen daneben. Kontakt fuehrt zum
    Formular, wenn es gebaut wird (main() schaltet KONTAKT_FORMULAR dafuer
    um), sonst zur E-Mail-Adresse.

    Die Content-Security-Policy wie bei kontakt.html, nur ohne connect-src:
    Die Seite ruft nichts ab, sie verweist nur. Die Zeichen von Instagram,
    TikTok und YouTube stehen als SVG in der Seite, die Abzeichen liegen
    daneben (img-src 'self') - zur Laufzeit kommt nichts von fremden
    Servern.

    app_store: dazu Apples Abzeichen vor dem von Google (20.11.2026). Die
    Policy bleibt dieselbe; Skript und Stil sind laenger, ihre
    Fingerabdruecke deshalb andere."""
    mail = post_adresse()
    skript = (LINKS_SKRIPT.replace("__KANAELE__", json.dumps(list(KANAELE)))
              .replace("__LINK__", json.dumps(play_link("__QUELLE__")))
              .replace("__OHNE__", json.dumps(OHNE_KANAL))
              .replace("__APPLE__", APPLE_SKRIPT.replace("__APPLE_LINK__", json.dumps(app_store_link("__QUELLE__")))
                       if app_store else ""))
    stil = LINKS_STIL + APPLE_STIL if app_store else LINKS_STIL
    abteilung = LINKS_ABTEILUNG_APPLE if app_store else LINKS_ABTEILUNG
    fuss_vorlage = LINKS_FUSS_APPLE if app_store else LINKS_FUSS
    csp = ("default-src 'none'; script-src %s; style-src %s; img-src 'self'; "
           "form-action 'none'; base-uri 'none'" % (csp_hash(skript), csp_hash(STIL + stil)))
    teile = [kopf(escape(START["en"][0], quote=False), csp=csp, stil=stil, sprache="en"),
             '<main class="links">\n'
             '<img class="bild" src="icon-256.png" width="88" height="88" alt="">\n']
    fuesse = []
    for s in sprachen.SPRACHEN:
        code = s["code"]
        echt = code if code in LINKS and code in START and code in ABZEICHEN else "en"
        k, l = START[echt], LINKS[echt]
        versteckt = "" if code == "en" else " hidden"
        werte = {
            "code": code, "echt": echt, "versteckt": versteckt,
            "titel": escape(k[0], quote=False), "bio": escape(k[1], quote=False),
            "play_link": escape(play_link(), quote=True),
            "rand": ' class="rand"' if echt in ABZEICHEN_MIT_RAND else "",
            "bild": "google-play-%s.png" % echt, "alt": escape(ABZEICHEN[echt][1], quote=True),
            "laden": "" if code == "en" else ' loading="lazy"'}
        if app_store:
            # Fehlt eine Sprache bei Apple, das englische Abzeichen - wie
            # bei Google Play, nur unabhaengig davon.
            apple = code if code in APPLE_ABZEICHEN and code in APPLE_MARKE else "en"
            breite, hoehe = apple_abzeichen(apple)
            werte.update({"apple_link": escape(app_store_link(), quote=True),
                          "apple_bild": "app-store-%s.svg" % apple, "apple_breite": breite,
                          "apple_hoehe": hoehe, "apple_alt": escape(APPLE_ABZEICHEN[apple][1], quote=True)})
        teile.append(abteilung % werte)
        if sprachen.KONTAKT_FORMULAR:
            kontakt = ("kontakt.html", sprachen.kontakt_texte(code)["titel"])
        else:
            kontakt = ("mailto:" + mail, k[4])
        verweise = (kontakt,
                    ("impressum.html", sprachen.texte(code)["set.impressum"]),
                    ("datenschutz.html", k[2]),
                    ("nutzungsbedingungen.html", k[3]))
        fuss_werte = {
            "code": code, "echt": echt, "versteckt": versteckt,
            "verweise": "\n".join('<a href="%s">%s</a>' % (escape(d, quote=True), escape(n, quote=False))
                                  for d, n in verweise),
            # "LLC" nicht allein in die zweite Zeile.
            "ki": escape(l["ki"], quote=False),
            "marke": escape(l["marke"], quote=False).replace("Google LLC", "Google LLC")}
        if app_store:
            # Ebenso "Inc." nicht allein in die zweite Zeile.
            fuss_werte["apple_marke"] = (escape(APPLE_MARKE[apple], quote=False)
                                         .replace("Apple Inc.", "Apple Inc."))
        fuesse.append(fuss_vorlage % fuss_werte)
    adressen = dict(SOZIAL)
    teile.append('<ul class="profile">\n')
    for name in PROFIL_REIHE:
        box, pfad = marken_zeichen(name)
        teile.append(LINKS_PROFIL % {
            "klasse": name.lower(), "adresse": escape(adressen[name], quote=True),
            "box": box, "pfad": pfad, "name": name, "profil": PROFIL_NAME})
    teile.append("</ul>\n</main>\n<footer>\n")
    teile.extend(fuesse)
    teile.append(sprachwahl().replace('<ul class="sprachen">', '<ul class="sprachen" hidden>', 1))
    teile.append("</footer>\n</div>\n<script>%s</script>\n</body>\n</html>\n" % skript)
    schreibe("links.html", "".join(teile))
    # Die Abzeichen Byte fuer Byte, wie Google sie liefert.
    for code, (quelle, _) in sorted(ABZEICHEN.items()):
        datei = "google-play-%s.png" % code
        pfad = os.path.join(ZIEL, datei)
        shutil.copyfile(os.path.join(ABZEICHEN_ORDNER, quelle), pfad)
        print("  %-26s %6d Bytes" % (datei, os.path.getsize(pfad)))
    # Und Apples, ebenso Byte fuer Byte - nur mit App Store.
    if app_store:
        for code, (quelle, _) in sorted(APPLE_ABZEICHEN.items()):
            datei = "app-store-%s.svg" % code
            pfad = os.path.join(ZIEL, datei)
            shutil.copyfile(os.path.join(APPLE_ORDNER, quelle), pfad)
            print("  %-26s %6d Bytes" % (datei, os.path.getsize(pfad)))


def post_adresse():
    """Die E-Mail-Adresse aus ANBIETER – die Zeile mit dem @.

    Frueher war es schlicht die letzte Zeile. Seit die USt-IdNr dahinter
    steht, waere das die falsche.
    """
    for zeile in sprachen.ANBIETER.split("<br>"):
        if "@" in zeile:
            return zeile.strip()
    return "kontakt@beispiel.de"


# Die Publisher-ID aus dem AdMob-Konto, angelegt am 20.09.2026. Kein
# Geheimnis – sie steht in jeder ausgelieferten App und ist genau dafür da,
# öffentlich nachlesbar zu sein.
#
# app-ads.txt sagt den Werbeeinkäufern: Wer unter diesem Namen Werbeplätze
# in Zmaj verkauft, gehört wirklich zu mir. Ohne die Datei bleibt die
# Anzeigenauslieferung eingeschränkt, und AdMob meldet das nicht als Fehler.
# Gefunden wird sie über die Entwickler-Website aus dem Play-Store-Eintrag:
# Google hängt dort /app-ads.txt an. Die Adresse im Store muss deshalb auf
# zmaj-lernapp.github.io zeigen.
#
# Das f08c47… am Ende ist Googles feste Kennung im ads.txt-Verzeichnis,
# bei allen Publishern dieselbe.
ADMOB_PUBLISHER = "pub-9105747905460295"
APP_ADS = "google.com, %s, DIRECT, f08c47fec0942fa0\n" % ADMOB_PUBLISHER


# Digital Asset Links (28.10.2026, v109). Die Restore-Schluessel der
# Anmeldung (ZmajAnmeldung in der Huelle) gelten fuer die Domain
# zmaj-lernapp.github.io. Ob Google dafuer wie bei Passkeys eine
# assetlinks.json verlangt, sagt die Doku nicht - sie liegt vorsorglich da
# und wird am Handy geprueft (Firebase_Plan_v109.md, 2.8).
# Die SHA-256-Fingerabdruecke der Signaturschluessel sind nicht geheim,
# gehoeren aber zu genau dieser App und stehen deshalb in der privaten
# Huelle, in fingerabdruecke.json:
#     {"de.smartdragon.zmaj": ["AA:BB:...", "..."],
#      "de.smartdragon.zmaj.test": ["..."]}
# (App-Signatur- und Upload-Schluessel fuer die Store-App, der
# Debug-Schluessel fuer die Test-App). Fehlt die Datei, gibt es keine
# assetlinks.json - lieber keine als eine falsche.
FINGERABDRUCK_FORM = re.compile(r"[0-9A-F]{2}(:[0-9A-F]{2}){31}")
RECHTE = ["delegate_permission/common.handle_all_urls", "delegate_permission/common.get_login_creds"]


def assetlinks(datei=None):
    """Der Inhalt von .well-known/assetlinks.json, oder None ohne Datei.
    Bricht ab, wenn ein Fingerabdruck nicht die Form AA:BB:... hat."""
    datei = datei or os.path.join(huelle.ordner(), "fingerabdruecke.json")
    if not os.path.exists(datei):
        return None
    with io.open(datei, encoding="utf-8") as f:
        werte = json.load(f)
    if not isinstance(werte, dict) or not werte:
        raise SystemExit("ABBRUCH: %s ist leer oder kein Objekt." % datei)
    eintraege = []
    for paket, abdruecke in sorted(werte.items()):
        if not re.fullmatch(r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+", str(paket)) or not isinstance(abdruecke, list) \
                or not abdruecke or not all(FINGERABDRUCK_FORM.fullmatch(str(a).upper()) for a in abdruecke):
            raise SystemExit("ABBRUCH: In %s hat '%s' nicht die erwartete Form "
                             "(Paketname, Liste von SHA-256 wie AA:BB:...)." % (datei, paket))
        eintraege.append({"relation": RECHTE,
                          "target": {"namespace": "android_app", "package_name": paket,
                                     "sha256_cert_fingerprints": [str(a).upper() for a in abdruecke]}})
    return json.dumps(eintraege, indent=2) + "\n"


def schreibe(datei, text):
    pfad = os.path.join(ZIEL, datei)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with io.open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("  %-26s %6d Bytes" % (datei, os.path.getsize(pfad)))


def main(app_store=None):
    """Alle Seiten nach ZIEL. Eine eigene Funktion seit 28.10.2026, damit
    tests/test_seite.py sie in einen Probeordner bauen kann.

    app_store (seit 20.11.2026): mit dem Knopf zum App Store auf links.html,
    dann nach APP_STORE_ZIEL statt ZIEL. None heisst APP_STORE_LIVE."""
    global ZIEL
    if app_store is None:
        app_store = APP_STORE_LIVE
    vorher_ziel = ZIEL
    if app_store:
        ZIEL = APP_STORE_ZIEL
    try:
        _main(app_store)
    finally:
        ZIEL = vorher_ziel


def _main(app_store):
    os.makedirs(ZIEL, exist_ok=True)
    print("Seiten für GitHub Pages%s:" % (" (mit App Store)" if app_store else ""))
    if sprachen.anbieter_fehlt():
        print("  ACHTUNG: In sprachen.py steht bei ANBIETER noch ein Platzhalter.")
    if sprachen.ustidnr_fehlt():
        print("  Hinweis: Die USt-IdNr fehlt im Impressum – sie kommt per Post vom")
        print("  Bundeszentralamt. Sobald sie da ist, in ANBIETER eintragen.")
    # Das Kontaktformular nur mit Schalter UND Zugang (28.10.2026). Ohne
    # cloud_zugang.json nennt es keine Seite, auch das Impressum nicht -
    # sonst zeigte der Verweis auf eine Seite, die es nicht gibt. Ohne
    # Schalter wird die Datei gar nicht erst gelesen.
    zugang = kontakt_zugang() if sprachen.KONTAKT_FORMULAR else None
    if sprachen.KONTAKT_FORMULAR and zugang is None:
        print("  Hinweis: KONTAKT_FORMULAR ist an, aber zmaj-android/cloud_zugang.json")
        print("  fehlt - die Seiten nennen das Kontaktformular nicht.")
    vorher, sprachen.KONTAKT_FORMULAR = sprachen.KONTAKT_FORMULAR, zugang is not None
    try:
        baue_startseite()
        baue_loeschseite()
        for datei, titel, text in SEITEN:
            baue_rechtsseite(datei, titel, text)
        baue_kontaktseite(zugang)
        # Hier drin, damit Kontakt auf links.html nur dann zum Formular
        # fuehrt, wenn kontakt.html auch gebaut wurde.
        baue_linkseite(app_store)
    finally:
        sprachen.KONTAKT_FORMULAR = vorher
    schreibe("app-ads.txt", APP_ADS)
    # Ohne .nojekyll laesst GitHub Pages Ordner mit Punkt vorn weg - und
    # damit .well-known (28.10.2026).
    schreibe(".nojekyll", "")
    links = assetlinks()
    if links is None:
        print("  Hinweis: zmaj-android/fingerabdruecke.json fehlt - keine")
        print("  .well-known/assetlinks.json (siehe FIREBASE_EINRICHTEN.md).")
    else:
        schreibe(".well-known/assetlinks.json", links)
    # Die Startseite des Repositories. Sie fuehrt mit klickbaren Links zu den
    # fertigen Seiten - noetig, weil GitHub in der Dateiliste nur den
    # HTML-Quelltext zeigt und nicht die lesbare Fassung. Der Text steht in
    # seite_readme.md und wird hier nur kopiert.
    quelle = os.path.join(ORDNER, "seite_readme.md")
    if os.path.exists(quelle):
        schreibe("README.md", io.open(quelle, encoding="utf-8").read())
    else:
        print("  Hinweis: seite_readme.md fehlt - README wird nicht erzeugt.")
    # Das Symbol fuer den Browser-Tab, siehe kopf(). Kopiert, nicht neu
    # gezeichnet: Quelle ist icon_bauen.py (ANLEITUNG.md, "App-Icon").
    for quelle, datei in (("icon.ico", "favicon.ico"), ("icon-256.png", "icon-256.png")):
        pfad = os.path.join(ZIEL, datei)
        shutil.copyfile(os.path.join(ORDNER, "web", quelle), pfad)
        print("  %-26s %6d Bytes" % (datei, os.path.getsize(pfad)))
    print("\nFertig in: %s" % ZIEL)
    print("Wie es online kommt, steht in github-seite/LIESMICH.txt")
    if app_store:
        print("Das ist die Fassung, die online steht (seit 23.11.2026). Hochladen: Release/Linkseite_AppStore_Upload.md")


if __name__ == "__main__":
    # --appstore baut die Fassung mit App Store, ohne APP_STORE_LIVE zu aendern.
    main(True if "--appstore" in sys.argv[1:] else None)
