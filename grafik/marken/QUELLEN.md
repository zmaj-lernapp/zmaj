# Fremde Zeichen auf der Linkseite

Die Linkseite `links.html` (gebaut von `seite_bauen.py`) zeigt das Abzeichen
von Google Play (seit 20.11.2026 vorbereitet auch das des App Store) und
die Zeichen von Instagram, TikTok und YouTube. Sie
stehen hier unverändert, so wie sie heruntergeladen wurden, am 31.10.2026.
Die Seite lädt zur Laufzeit nichts davon nach: Die Abzeichen liegen als
Datei neben der Seite, die drei Zeichen stehen als SVG in ihr.

Keins dieser Zeichen fällt unter die Lizenzen dieses Projekts. Es sind
Marken ihrer Inhaber, und sie stehen nur da, um auf die App bei Google Play
und auf unsere eigenen Profile zu verweisen.

## Google Play: `google-play/*.png`

Das Abzeichen „Get it on Google Play“ in den acht Sprachen der Seite, von
Googles Abzeichen-Seite (`play.google.com/intl/en_us/badges/`, sie leitet
inzwischen zum Partner Marketing Hub weiter):

    https://play.google.com/intl/en_us/badges/static/images/badges/<sprache>_badge_web_generic.png

Norwegisch heißt dort `no` und gilt auf der Seite für `nb`.

- Marke von Google LLC, siehe `LICENSES/LicenseRef-Google-Brand.txt`.
- Regeln: https://partnermarketinghub.withgoogle.com/brands/google-play/google-play/lockups-icons-badges/#badges
  (unverändert, mindestens 28 px hoch, ein Viertel der Höhe Freiraum
  ringsum, in der Sprache der Seite). Der Hinweis „Google Play und das
  Google-Play-Logo sind Marken von Google LLC.“ steht klein unten auf der
  Seite.

## App Store: `app-store/*.svg`

Seit 20.11.2026: Apples Abzeichen „Download on the App Store“ in den acht
Sprachen der Seite, schwarz, von Apples Abzeichen-Dienst (verlinkt aus
`developer.apple.com/app-store/marketing/guidelines/`):

    https://tools.applemediaservices.com/api/badges/download-on-the-app-store/black/<sprache>?size=250x83

Die Sprachen dort: `de-de`, `en-us`, `tr-tr`, `sv-se`, `nl-nl`, `no-no`,
`da-dk`, `fr-fr`. Norwegisch heißt `no-no` und gilt auf der Seite für `nb`
(`nb-no` liefert das englische Abzeichen). Geprüft: Jede Datei ist ein
reines SVG aus Pfaden, ohne Skript, Stilblock, Verweise, eingebettete
Bilder oder `foreignObject` (`seite_bauen.apple_abzeichen` bricht sonst
ab).

- Marke von Apple Inc., siehe `LICENSES/LicenseRef-Apple-Brand.txt`.
- Regeln: https://developer.apple.com/app-store/marketing/guidelines/
  (unverändert, nur Apples Dateien, in der Sprache der Seite; mindestens
  40 px hoch; ein Viertel der Höhe Freiraum ringsum; das schwarze
  Abzeichen, sobald andere Abzeichen daneben stehen, und das von Apple
  zuerst). Googles Regel dazu: Das Abzeichen von Google Play ist gleich
  groß oder größer als die anderen - deshalb ist Apples höchstens so breit
  wie Googles (202 px) und so hoch (60 px). Der Hinweis „Apple, das
  Apple-Logo und App Store sind Marken der Apple Inc.“ steht klein unten
  auf der Seite, über dem von Google.
- Nur in der Fassung mit App Store (`APP_STORE_LIVE` oder
  `seite_bauen.py --appstore`, Ordner `github-seite-appstore`).

## Instagram, TikTok, YouTube: `simple-icons/*.svg`

Aus dem npm-Paket `simple-icons` in der Version 16.35.0 (11.10.2026):

    https://cdn.jsdelivr.net/npm/simple-icons@16.35.0/icons/<name>.svg

- Die Daten von Simple Icons stehen unter CC0-1.0
  (https://github.com/simple-icons/simple-icons). Die Zeichen selbst
  bleiben Marken von Meta Platforms (Instagram), ByteDance (TikTok) und
  Google LLC (YouTube).
- Die Pfade bleiben unverändert; die Seite färbt sie nur, weiß auf der
  Markenfarbe (Instagram `#FF0069`, TikTok `#000000`) bzw. in der
  Markenfarbe auf Weiß (YouTube `#FF0000`), die Farben aus
  `data/simple-icons.json` desselben Pakets.
- Regeln: https://www.meta.com/brand/resources/instagram/instagram-brand/,
  https://www.tiktokbrandhub.com/, https://brand.youtube/

## Prüfsummen (SHA-256)

`tests/test_linkseite.py` vergleicht sie, damit keine Datei unbemerkt
verändert wird.

    f72611e2df8e88204009fd896d05d5e8e83c77009c63943bbffa169559934849  google-play/en_badge_web_generic.png
    6760aac0db8d24da21f4fd803a06c6ef26c8849e0bd623420973a5666fd3a4c4  google-play/de_badge_web_generic.png
    78156c4b77c5e4b0c5ccb35cb8e542a6184aa7e7770a31ef06ba70415b410550  google-play/tr_badge_web_generic.png
    acddbc72ae1dc165c78edb16bb93735272377a283fd628d7766e68f396b6e55d  google-play/sv_badge_web_generic.png
    eee155542a2ce35619a7941837d72844beaa8ece34dbf90e958b057004c7e4de  google-play/nl_badge_web_generic.png
    3b4870ac05c2255cdb8712b78b1d2525eaf152c8c4ae244b83ed45e837231b09  google-play/no_badge_web_generic.png
    698c640d7e3865e224cab87455c0a93e757ed52d33def0d293be2016fc54b993  google-play/da_badge_web_generic.png
    57d0e69e021d5d08f1fcacfc44e6dd3c79f5d74627bfbc0f696a88f03fb06c4a  google-play/fr_badge_web_generic.png
    c8e421bfb125a5b63ad44b8cfe64c36e6faa738a60320ee53ae47f94565b92a1  app-store/download_on_the_app_store_black_da-dk.svg
    4f2967e1f642dd16eec36ac4022f07b7a881cab6301a13be3a4ccfcd3206a614  app-store/download_on_the_app_store_black_de-de.svg
    a26fc5b38380272c92e9019a2eb8b45542a66814b3e2b203772db8904b9fb99f  app-store/download_on_the_app_store_black_en-us.svg
    86b6a05f6c8ac9e9a0637edf4f15420d06c8c7bc69662792a46793c1f948b023  app-store/download_on_the_app_store_black_fr-fr.svg
    cfe2cffb05c5bd5112d46f175c3abfd5e4d1f70b104c8cd8ff4b55f97ad1838a  app-store/download_on_the_app_store_black_nl-nl.svg
    3fb09d42eae9d61618bdef86c6fce9e5820a45394fa2021c7fa720c1abe479d7  app-store/download_on_the_app_store_black_no-no.svg
    eb249aaddc515873d683ea85d695896cfd7c54dbdce9b39679ed0e40f00e0158  app-store/download_on_the_app_store_black_sv-se.svg
    b85100fb20198a13c50a056f49ba2889d0510ac4a40e54cd3e19a578299e0170  app-store/download_on_the_app_store_black_tr-tr.svg
    f53af2d1fc5292ba1433b5c1faf50005ce6a997fa302d1816989929f379a59dc  simple-icons/instagram.svg
    6f54ac8d325faacea8935bdc44cbed60206a6b408641799e5fea1cba7c1a0af7  simple-icons/tiktok.svg
    5038808acbbc4e6edda16cbeb1cc6dec80e4e4ee4e227e039c41229fa222aa8c  simple-icons/youtube.svg
