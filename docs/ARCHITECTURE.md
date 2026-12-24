# Architecture

A one-page map for contributors and reviewers. The detailed maintainer manual
is [`ANLEITUNG.md`](../ANLEITUNG.md) (German).

## The idea

One HTML file is the whole app. The learning content lives in Python data
files because they are easy to edit, comment and review. A few scripts turn
that content into JSON for the app, into the open dataset, into Anki decks and
into a web demo. There is no server of our own and no build step for the app
itself. Since v109 the Android build talks to Firebase (Auth and Cloud
Firestore, over REST, no SDK) for the mandatory account and a daily backup;
`CLOUD_AN` in `web/index.html` stays `false` in the source and is switched on
only by `app_bauen.py` when the private shell has `cloud_zugang.json`.

```mermaid
flowchart LR
  subgraph edit["Edited by hand"]
    V[vokabeln.py]
    G[grammatik.py]
    S[geschichten.py]
    U["uebersetzungen.py<br/>sprachen.py (UI)"]
  end
  L{{"inhalt.lade_daten(lang)"}}
  V & G & S & U --> L
  L -->|inhalt_bauen.py| APP["web/inhalt/&lt;lang&gt;.json<br/>→ Android app (Capacitor)"]
  L -->|daten_exportieren.py| DS["data/ · JSON, CSV, Anki TSV<br/>→ releases, Hugging Face"]
  L -->|demo_bauen.py| DEMO["_site/ · no ads<br/>→ GitHub Pages demo"]
  L -->|start.py| DEV["/api/daten<br/>live while editing"]
  TTS["ton_bauen.py<br/>Azure TTS · rare, costs money"] --> AU[("web/audio/<br/>*.mp3 + index.json")]
  AU -.-> APP & DEMO & DEV
  DS -->|anki_bauen.py| AP["8 × .apkg with audio"]
```

`inhalt.lade_daten(lang)` is the single source of truth: the local starter
`start.py`, `inhalt_bauen.py`, `daten_exportieren.py` and `demo_bauen.py` all call
it, so the phone, the dataset and the demo can never disagree. (`start.lade_daten`
still works as a re-export for older scripts.)

## Content model

| Concept | Where | Notes |
|---|---|---|
| Section | `vokabeln.SEKTIONEN` | 27 sections group the levels on the learning path; each has a stage (A1 to B2), and the app shows one tab per stage |
| Level | `vokabeln.KATEGORIEN` | order in the list = level number; `baut_auf` names earlier levels whose words the level test reviews |
| Word | `{"de": …, "bs": …}` inside a level | ID = `"<german meaning lowercased>:<bosnian>"`, computed in `inhalt.mit_kennung()` |
| Cloze sentence | `vokabeln.SAETZE` | `___` is the gap, `answer` fills it, `kat` is the level |
| Grammar lesson | `grammatik.GRAMMATIK[level_id]` | explanation (text and tables) + multiple-choice exercises |
| Story | `geschichten.GESCHICHTEN` | text, translation, glossary, questions; `WOERTERBUCH` makes every word tappable |
| Translation | `uebersetzungen.py` | German is the source; the other seven languages map German strings to theirs. Bosnian is never translated |
| UI text | `sprachen.TEXTE[lang][key]` | 488 keys × 8 languages, including the legal texts |

```mermaid
erDiagram
  SECTION ||--|{ LEVEL : "groups (17)"
  LEVEL ||--|{ WORD : "teaches (10,809)"
  LEVEL ||--o{ SENTENCE : "cloze (300)"
  LEVEL ||--o| GRAMMAR_LESSON : "explains (26)"
  LEVEL }o--o{ LEVEL : "baut_auf (review)"
  STORY }o--o| LEVEL : "passt_zu"
  STORY }o--o{ GLOSSARY_ENTRY : "tappable words (3,637)"
  WORD ||--o| AUDIO : "w0001.mp3"
  SENTENCE ||--o| AUDIO : "spoken"
  STORY ||--o| AUDIO : "g01.mp3"
  WORD {
    string id "german meaning:bosnian (stable)"
    string bs "never translated"
    string de "translated x8"
  }
```

**Word IDs are user data.** Learning progress is stored under them. Changing
the German meaning of an existing word creates a new ID and resets that word
for every learner. See [`AGENTS.md`](../AGENTS.md).

## The app (`web/index.html`)

Plain JavaScript, no framework. Main parts, in file order:

- **Settings and switches**: `WERBUNG_AN`, `WERBUNG_ECHT`, test constants.
- **Storage**: everything in `localStorage` under `zmaj_*` keys, every access
  in `try` so private windows still work. `zmaj_stand` holds the whole progress
  (known word IDs, passed levels, learning days, lives, coins, items).
- **Content loading** (`holeInhalt`): first `/api/daten` (`start.py` on the PC),
  then `inhalt/<lang>.json`, then English, then German.
- **Lesson engine** (`buildLesson`, `renderTask`): mixes new-word cards,
  multiple choice in both directions, typing, listening, speaking (device
  speech recognition), cloze and grammar tasks. Wrong answers go to the
  review pot (`topf`).
- **Spaced review** (`kartei`, since v110): every known word has a Leitner
  level with an interval of 1, 3, 7, 14, 30, 90 or 180 days. Due words take up
  to 5 word slots in each lesson, inside a sentence where one fits
  (`faelligSaetze`, `faelligAufgaben`; example sentences are matched to their
  word at build time in `beispielsaetze.py`), and have their own round in the Review tab,
  at most 30 a day, the most overdue relative to the interval first
  (`karteiHeute`). The review day starts at 4 a.m.
- **Level test** (`buildTest`): 10 questions, 3 of them review from `baut_auf`;
  8 right opens the next level.
- **Stories** (`openStory`): tap a word for its gloss, play the whole story.
- **Audio** (`audioDatei`): looks up `web/audio/index.json` by full text, first
  form, then without punctuation; falls back to the device's TTS.
- **Mascot**: a Lottie animation generated by `zmaj_lottie.py`. Since
  15 October 2026 the dragon is made of AI-generated raster parts (Google
  Gemini, `web/maskottchen/teile/`) hung on a vector rig. Each skin colour is
  its own set of images (`web/maskottchen/haut/<colour>/`), chosen at runtime
  instead of being recoloured; only the Halloween skeleton, which is still
  drawn as vectors, gets recoloured. Costumes are merged in at runtime.
- **Ads and subscription**: only inside the Android shell, through Capacitor
  plugins: AdMob behind Google's consent dialog (`ZmajEinwilligung`), the
  subscription through the shell's own `ZmajAbo` plugin for Google Play.
  In a browser no ad network exists; `demo_bauen.py` switches ads off
  completely for the public demo.

## Android

A separate private repository wraps `web/` with Capacitor (`app_bauen.py`
copies it and runs `cap sync`). The package name `de.smartdragon.zmaj` and the
WebView origin `https://localhost` must never change: the first is the Play
Store identity, the second is the origin that owns the learners' stored
progress.

## Quality gates

```mermaid
flowchart TB
  P[push / pull request] --> T & R & K & Q & X
  T["pytest · Python 3.10 + 3.13<br/>content, 8 languages, audio, dataset, links"]
  R["reuse lint<br/>licence of every file"]
  K["gitleaks<br/>whole git history"]
  Q["CodeQL<br/>Python · JavaScript · Actions"]
  X["Codex review<br/>against AGENTS.md"]
  T & R & K & Q --> G{all green?}
  G -- no --> F[fix, push again]
  G -- yes --> H[human review]
  X --> H
  H --> M[merge to master]
  M --> SC["Scorecard (weekly)"] & D[Pages demo] 
  M -. tag v* .-> REL[Release: dataset zip, Anki packages, checksums]
```

| Check | Tool | Where |
|---|---|---|
| Content integrity in all 8 languages | `pytest` (`tests/`) | CI, Python 3.10 and 3.13 |
| App content builds and all UI keys exist | `inhalt_bauen.py`, `texte_pruefen.py` | CI |
| Dataset matches the sources | `daten_exportieren.py --pruefen` | CI and a test |
| Lint | `ruff` | CI |
| Licensing of every file | `reuse lint` | CI |
| Secrets in history | gitleaks | CI |
| Security analysis | CodeQL (Python, JavaScript, Actions) | CI, weekly |
| Supply chain | OpenSSF Scorecard, SHA-pinned actions, hash-locked dev tools | CI, weekly |
| Review | Codex against `AGENTS.md`, then a human | every pull request (when secret `OPENAI_API_KEY` and variable `CODEX_AN=true` are set) |
