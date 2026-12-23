<p align="center">
  <img src="docs/assets/social-preview.jpg" width="640" alt="Zmaj – a smiling blue cartoon dragon with golden horns, light blue wings and a yellow belly, standing upright. Learn Bosnian: 298 levels, about 4,800 words and phrases, grammar, 52 stories. Open source app and open dataset, 8 languages, offline. Illustration created with Google Gemini, edited.">
</p>

<h1 align="center">Zmaj – learn Bosnian</h1>

<p align="center"><b>English</b> · <a href="README.bs.md">Bosanski</a></p>

<p align="center">
  <a href="https://github.com/zmaj-lernapp/zmaj/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/zmaj-lernapp/zmaj/actions/workflows/ci.yml/badge.svg?branch=master"></a>
  <a href="https://github.com/zmaj-lernapp/zmaj/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://github.com/zmaj-lernapp/zmaj/actions/workflows/codeql.yml/badge.svg?branch=master"></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/zmaj-lernapp/zmaj"><img alt="OpenSSF Scorecard" src="https://api.scorecard.dev/projects/github.com/zmaj-lernapp/zmaj/badge"></a>
  <a href="https://www.bestpractices.dev/projects/15225"><img alt="OpenSSF Best Practices" src="https://www.bestpractices.dev/projects/15225/badge"></a>
  <a href="LICENSE"><img alt="Code: AGPL-3.0" src="https://img.shields.io/badge/code-AGPL--3.0-blue"></a>
  <a href="LICENSE-CONTENT"><img alt="Content: CC BY-SA 4.0" src="https://img.shields.io/badge/content-CC%20BY--SA%204.0-lightgrey"></a>
  <a href="https://doi.org/10.5281/zenodo.23146609"><img alt="DOI 10.5281/zenodo.23146609" src="https://zenodo.org/badge/DOI/10.5281/zenodo.23146609.svg"></a>
  <a href="REUSE.toml"><img alt="REUSE compliant" src="https://img.shields.io/badge/REUSE-compliant-green"></a>
  <a href="https://zmaj-lernapp.github.io/zmaj/"><img alt="Live demo" src="https://img.shields.io/badge/demo-zmaj--lernapp.github.io%2Fzmaj-2448b8"></a>
</p>

**An offline app for learning Bosnian, and the open Bosnian course behind it.**
409 levels from the first *Merhaba* to an employment contract, about 6,100 words
and phrases and about 4,700 example sentences with Bosnian audio, 26 grammar
lessons, 52 graded reading stories, an interface in eight languages. Progress
lives on the phone; since v109 the Android app has an
account (Google or email, after the first lesson) that backs it up. All of the
content is free to reuse as a dataset.

<p align="center">
  <img src="docs/assets/screenshots-en.png" width="100%" alt="Five screens of the app in English, dark theme: the home screen with a 47-day streak, daily goals and the dragon mascot wearing reading glasses and a Bosnia scarf; the learning path with passed and locked levels; a new word card 'zatvoreno – closed' with a Listen button; a multiple-choice question 'money' with four Bosnian answers; a reading story 'Na pijaci' with the tapped word 'povrća' translated as 'vegetables (gen.)'. The dragon is an illustration created with Google Gemini, edited.">
</p>

## Why this exists

Bosnian has a few million speakers and a large diaspora in Germany,
Austria, Scandinavia, Turkey, the Netherlands and France. Children and spouses
in those families often understand Bosnian but cannot speak it. For them there
was little beyond vocabulary lists: mainstream apps do not offer Bosnian, and
open learning material for it is scarce.

> *"I built Zmaj for my wife, because I could not find anything for Bosnian
> that went beyond vocabulary lists."* – Ajdin Hasic, maintainer and native speaker

It grew into a full course. Zmaj teaches **Ijekavian Bosnian** as spoken in Bosnia (*mlijeko, lijep,
vrijeme, kahva*), following Halilović's *Pravopis bosanskoga jezika*, and keeps
the regional variants real families use. The last section covers what people
otherwise need a translator for: the municipality, the bank, the doctor, a
rental or employment contract.

## Try it in 20 seconds

**In the browser:** [zmaj-lernapp.github.io/zmaj](https://zmaj-lernapp.github.io/zmaj/).
No account, no install; the interface follows your browser language. Append
`?alle=1` to unlock every level. The web demo has no ads
([`demo_bauen.py`](demo_bauen.py)); it is hosted by GitHub Pages.

**Locally,** with nothing but Python 3.10+:

```bash
git clone https://github.com/zmaj-lernapp/zmaj.git
cd zmaj
python3 start.py          # opens http://localhost:8000
```

The Android app is in a closed test on Google Play since 23 September 2026;
the public release follows.

## The open dataset

Everything the app teaches is exported to [`data/`](data/) under
**CC BY-SA 4.0**, regenerated and checked on every commit:

| | Count | Formats |
|---|---:|---|
| Words, phrases and example sentences, 27 sections in four stages (A1 to B2), 409 levels | 10,809 | JSON, CSV, Anki (8 decks) |
| Cloze sentences with full sentence | 300 | JSON, CSV |
| Graded stories with glossary and questions | 52 | JSON |
| Reading glossary | 3,637 | JSON |
| Grammar lessons with exercises | 26 | JSON |
| Synthetic Bosnian audio (MP3) | 4,103 | `web/audio/` |
| Parallel corpus for machine translation | 8,309 items × 8 languages | TMX 1.4b, JSONL, TSV pairs |

Every item is translated into **German, English, Turkish, Swedish, Dutch,
Norwegian, Danish and French**. JSON Schemas, a SHA-256 manifest and an honest
[datasheet](data/DATASHEET.md) (how it was made, what is reviewed by native
speakers and what is not) come with it.

```python
import json
vocab = json.load(open("data/vocabulary.json", encoding="utf-8"))
print(vocab["entries"][0]["bs"], vocab["entries"][0]["translations"]["en"])  # Merhaba Hello
```

Uses: flashcards and classroom material, other learning apps, and parallel
phrase pairs for low-resource Bosnian NLP. The audio is synthetic (Azure TTS)
and must not be used to train speech synthesis or other speech or voice
models, because Microsoft's terms for that output do not allow it; the store
version of the app uses other word and sentence recordings, which are not
part of the dataset.

<!-- 06.10.2026: "pronunciation lexicon" gestrichen und Hinweis ergänzt. Die
Tonspur ist Azure-TTS-Ausgabe; Microsofts Bedingungen verbieten, damit
Sprachsynthese zu trainieren. Mehr in data/DATASHEET.md. -->

## What the app does

- **Lessons** that rotate exercise types: recognise, choose, type, fill the
  gap, listen, speak (with the device's speech recognition).
- **A level test** after each level, with review questions from the levels it
  builds on, and a **review pot** for what you got wrong.
- **Grammar**: cases, verb endings, tenses, word order: 26 lessons, 175 exercises.
- **Reading**: 52 stories from A1 to B2, every word tappable, all read aloud
  from start to end. The 20 B2 texts are exam-style letters, complaints,
  comments, news reports, interviews and instructions.
- **Audio for everything**, shipped with the app, so it works on devices with
  no Bosnian voice and without internet.
- **Eight interface languages**; switching keeps your progress.
- **Private by design**: no analytics, no remote fonts or scripts. Progress is
  stored on the device and can be exported to a file. Since v109 the Android
  app has a mandatory account that backs progress up to Firebase (Cloud
  Firestore in Frankfurt): on opening it only checks whether another device
  has written, and it uploads only changes: once a day right after learning
  and on leaving, at most every ten minutes, plus on signing in and out; the web demo has no account.
- **Funding, openly**: the Google Play build shows ads via Google AdMob behind
  Google's consent dialog, and an optional subscription removes them. Every
  exercise is free; nothing in the course is paywalled. What is sent to whom
  is spelled out in the privacy policy in `sprachen.py`.

## How it is built

One function, `inhalt.lade_daten()`, turns the content files into what every
output needs, so the app, the dataset and the demo can never disagree:

```mermaid
flowchart LR
  subgraph src["Content (edited by hand)"]
    V["vokabeln.py<br/>409 levels · 10,809 entries · 300 cloze sentences"]
    G["grammatik.py<br/>26 lessons"]
    S["geschichten.py<br/>52 stories"]
    U["uebersetzungen.py · sprachen.py<br/>8 languages"]
  end
  L{{"inhalt.lade_daten(lang)"}}
  V & G & S & U --> L
  A[("web/audio/<br/>4,103 MP3")]
  L --> APP["web/inhalt/*.json<br/>Android app"]
  L --> DS["data/<br/>JSON · CSV · Anki TSV"]
  L --> DEMO["_site/<br/>web demo, no ads"]
  DS --> ANKI["8 Anki packages<br/>with audio"]
  A --> APP & DEMO & ANKI
  DS --> REL["GitHub release<br/>+ SHA256SUMS"]
  ANKI --> REL
```

| Path | What |
|---|---|
| `web/index.html` | the whole app: one file of HTML, CSS and JavaScript, no framework, no build step |
| `vokabeln.py`, `grammatik.py`, `geschichten.py` | the course content |
| `uebersetzungen.py`, `sprachen.py` | content translations and interface texts in 8 languages |
| `inhalt.py` | `lade_daten(lang)`: content files → what the app gets, in one place |
| `start.py` | local starter: serves `web/` on localhost and reads the content live |
| `inhalt_bauen.py` | content → `web/inhalt/<lang>.json` for the Android shell |
| `daten_exportieren.py` | content → open dataset in `data/` |
| `tests/` | content, translation, audio, dataset and repository checks |

The Android shell (Capacitor) lives in a separate private repository.
Overview: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).
Maintainer notes in German:
[`ANLEITUNG.md`](ANLEITUNG.md).

## Quality

Every push runs `pytest` on Python 3.10 and 3.13 (word IDs, cloze gaps,
answers present in every language, placeholders and HTML balanced in all
translations, an audio file for every item, dataset in sync with the
sources), plus `ruff`, REUSE licensing, gitleaks over the full history,
CodeQL and OpenSSF Scorecard. All actions are pinned to commit SHAs.

20 browser tests (Playwright) play the built app like a learner: start in all
eight languages without script errors or requests to other servers, finish a
lesson and a level test, read a story, switch language and keep progress,
survive malicious backup files, and pass axe-core's accessibility checks
(0 serious or critical findings once
[`barrierefreiheit_richten.py`](barrierefreiheit_richten.py) is applied).
Two security reviews are documented in [SECURITY.md](SECURITY.md).

## Working with AI agents

[`AGENTS.md`](AGENTS.md) tells Codex and other agents the rules that are easy
to break here: word IDs are user data, Bosnian text is never translated, a
native speaker overrides any model. Pull requests are reviewed by Codex
against those rules ([workflow](.github/workflows/codex-review.yml)), and a
maintainer can ask Codex for a first look at a reported language error
([workflow](.github/workflows/codex-language-triage.yml)). A human decides in
both cases. Both workflows stay off (no runner starts) until the repository
has the secret `OPENAI_API_KEY` and the variable `CODEX_AN` set to `true`.

```mermaid
sequenceDiagram
  autonumber
  actor C as Contributor
  participant GH as GitHub
  participant CI as CI (tests · REUSE · gitleaks · CodeQL)
  participant X as Codex (reads AGENTS.md)
  actor M as Maintainer (native speaker)
  C->>GH: pull request
  par checks
    GH->>CI: run
    CI-->>GH: green / red
  and review
    GH->>X: diff + PR text as a file, never as prompt
    X-->>GH: comment: blocking issues first
  end
  M->>GH: reads both, decides
  GH-->>C: merge or requested changes
```

## Contributing

The most valuable help is a **native speaker's eye**: Bosnian, or any of the
eight translation languages, whose non-German versions have not yet been
checked by native speakers. Open a
[language correction](https://github.com/zmaj-lernapp/zmaj/issues/new?template=language_correction.yml);
no git needed. For code, see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

- Code: [AGPL-3.0-or-later](LICENSE)
- Learning content, audio, artwork and documentation: [CC BY-SA 4.0](LICENSE-CONTENT)
- The dragon mascot and the app icon are AI-generated: illustrations created
  with Google Gemini, edited by the maintainer (the mascot cut into parts and
  animated, the icon cropped). They are marked as such in
  [`REUSE.toml`](REUSE.toml) and `web/LIZENZEN.txt`.
- Third-party files keep their licenses (Nunito and Spectral fonts: OFL-1.1, lottie-web: MIT)
- Per-file details in [`REUSE.toml`](REUSE.toml). "Zmaj" and the app icon are
  trademarks; forks are welcome under a different name ([TRADEMARK.md](TRADEMARK.md)).

Please cite as described in [CITATION.cff](CITATION.cff), DOI
[10.5281/zenodo.23146609](https://doi.org/10.5281/zenodo.23146609) (all versions).

---

<details>
<summary><b>Deutsch</b></summary>

**Zmaj** ist eine Offline-App zum Bosnischlernen: 409 Level, rund 6.100 Wörter
und Wendungen und rund 4.700 Beispielsätze mit bosnischer Tonspur,
26 Grammatikeinheiten, 52 Lesegeschichten, Oberfläche in
acht Sprachen. Der Lernstand liegt auf dem Gerät; die Android-App sichert ihn
seit v109 in einem Konto, die Browser-Demo hat keins.
Der gesamte Lerninhalt steht unter CC BY-SA 4.0 als Datensatz in
[`data/`](data/), der Code unter AGPL-3.0.

Fehler in einem Wort oder einer Übersetzung bitte über
[Sprachkorrektur](https://github.com/zmaj-lernapp/zmaj/issues/new?template=language_correction.yml)
melden. Notizen für den Betrieb: [`ANLEITUNG.md`](ANLEITUNG.md).

</details>
