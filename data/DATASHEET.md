# Datasheet: Zmaj Bosnian learning dataset

An open, structured course for learning **Bosnian** (Ijekavian, Latin script):
vocabulary, cloze sentences, graded reading stories, a reading glossary and
grammar lessons, each translated into eight languages and with a Bosnian
audio recording for every sentence, for all 52 stories and for all words but twelve
(family words added in October 2026).

It is the exact content of the Zmaj app, exported by
[`daten_exportieren.py`](../daten_exportieren.py). CI fails if `data/` and the
source files disagree, so this folder is never stale.

| | |
|---|---|
| License | [CC BY-SA 4.0](../LICENSE-CONTENT) |
| Attribution | *Zmaj – Bosnian learning content, © 2026 Ajdin Hasic, CC BY-SA 4.0, https://github.com/zmaj-lernapp/zmaj* |
| Format version | 1.0 (see `manifest.json`) |
| DOI | [10.5281/zenodo.23146609](https://doi.org/10.5281/zenodo.23146609) (all versions, archived on Zenodo) |
| Target language | Bosnian (`bs`) |
| Translation languages | German `de` · English `en` · Turkish `tr` · Swedish `sv` · Dutch `nl` · Norwegian Bokmål `nb` · Danish `da` · French `fr` |

## Contents

```mermaid
pie showData title Words per section (10,809)
  "A1/1 Basics & everyday life" : 369
  "A1/2 Things you can touch" : 114
  "A1/3 Animals & nature" : 112
  "A1/4 Building sentences 1" : 188
  "A2/1 At home" : 142
  "A2/2 Building sentences 2" : 486
  "A2/3 Shopping & eating out" : 109
  "A2/4 Bosnia & origins" : 81
  "A2/5 People & culture" : 59
  "B1/1 Offices & contracts" : 162
  "B1/2 Doings and dealings" : 1108
  "B1/3 How things are" : 196
  "B1/4 Doctor & health" : 209
  "B1/5 Time and leisure" : 225
  "B1/6 Learning and working" : 130
  "B1/7 Basic concepts" : 295
  "B1/8 People and society" : 294
  "B1/9 How, where and when" : 286
  "B2/1 Thinking, feelings and relationships" : 1325
  "B2/2 Work and economy" : 383
  "B2/3 Media, culture and technology" : 570
  "B2/4 State, law and authorities" : 422
  "B2/5 House, home and clothes" : 660
  "B2/6 Health, sport and food" : 658
  "B2/7 School and knowledge" : 344
  "B2/8 Town, country and on the move" : 704
  "B2/9 Acting and saying it more precisely" : 1178
```

| File | What | Count |
|---|---|---|
| `vocabulary.json` / `.csv` | words and phrases, 27 sections in four stages (A1 to B2), 409 levels | 10,809 |
| `sentences.json` / `.csv` | fill-in-the-gap sentences with the full sentence | 300 |
| `stories.json` | graded stories, stage by stage from A1 to B2 (`stage`), with translation, glossary and comprehension questions | 52 |
| `glossary.json` | word-by-word reading glossary used by the stories | 3,637 |
| `grammar.json` | grammar lessons (explanations, tables, exercises) per language | 26 |
| `anki/zmaj-bs-<lang>.tsv` | ready-to-import Anki decks, tagged by level | 8 decks |
| `parallel/bs-<lang>.tsv` | Bosnian–X pairs for machine translation: words, then sentences | 11,109 pairs × 8 |
| `parallel.jsonl` | one line per word, sentence and story with all translations | 11,161 lines |
| `parallel.tmx` | the same as a TMX 1.4b translation memory (`srclang="bs"`) | 11,161 `<tu>` |
| `manifest.json` | counts and SHA-256 of every file above | – |
| `schema/*.schema.json` | JSON Schema (2020-12) for the JSON files and one `parallel.jsonl` line | – |

Audio paths (`web/audio/w0001.mp3` …) are relative to the repository root.
There are 4,103 MP3 files (≈ 78 MB). Twelve family words and 6,432 new
words and example sentences, added in October and
November 2026, have none (`"audio": null`); the app speaks them with
recordings that are not part of this dataset.

## Quick start

```python
import json
vocab = json.load(open("data/vocabulary.json", encoding="utf-8"))
for e in vocab["entries"][:3]:
    print(e["bs"], "→", e["translations"]["en"], e["audio"])
# Merhaba → Hello web/audio/w0001.mp3
```

**Anki:** each [release](https://github.com/zmaj-lernapp/zmaj/releases) has a
`zmaj-bosnian-<lang>.apkg` per language with audio and cards in both
directions (built by [`anki_bauen.py`](../anki_bauen.py)); re-importing a newer
package updates the cards and keeps your review history. Without audio:
File → Import → `data/anki/zmaj-bs-en.tsv` (Anki 2.1.54 or newer).

## For machine translation

The parallel files hold the same content as the course files, flattened into
Bosnian–X pairs. Each TSV has a header `bs  <lang>  kind  id`, no quoting
(no field contains a tab or line break) and skips empty translations:

```text
bs	en	kind	id
Dobro jutro	Good morning	word	guten morgen:Dobro jutro
Gdje je stanica?	Where is the stop?	sentence	s0041
```

`parallel.jsonl` and `parallel.tmx` also contain the 52 stories as whole
texts; they are not sentence-aligned. Words are short phrases, often with
variants separated by ` / ` (*Laku noć / Lahku noć*); split or drop them as
your task requires. With 11,109 pairs per language this is evaluation or
fine-tuning data, not a training corpus, and the translations other than
German are not yet native-reviewed (see below).

## How it was made

```mermaid
flowchart LR
  R["AI research passes<br/>draft words, sentences, stories"] --> N{"native speaker<br/>review"}
  N -- corrected --> K["WORTSCHATZ_KORREKTUREN.md<br/>overrides everything"]
  N -- accepted --> B[Bosnian content]
  K --> B
  B --> DE["German meaning<br/>(source language)"]
  DE --> MT["machine translation<br/>en tr sv nl nb da fr"]
  MT --> AI["2 independent AI review passes<br/>141 confirmed findings"]
  AI --> T["translations<br/>not yet native-reviewed"]
  B --> TTS["Azure neural TTS<br/>4,103 MP3"]
  TTS --> H["native speaker spot check<br/>docs/TONBEFUNDE.md"]
```

**Bosnian text.** Words, sentences and stories were drafted with the help of
AI research passes and then reviewed and corrected by the maintainer, a native
speaker. Every correction is logged in
[`WORTSCHATZ_KORREKTUREN.md`](../WORTSCHATZ_KORREKTUREN.md); where the
native speaker and the research disagree, the native speaker wins. The spelling follows Senahid Halilović,
*Pravopis bosanskoga jezika*; further references are listed in the app under
Settings → Sources. Regional variants are kept where families really use them
(*kahva/kafa*, *babo/otac*, *hiljada/tisuća*).

**Translations.** German is the source language. The seven other languages
were machine-translated and checked by two independent AI review passes; the
[report](../docs/uebersetzungen-pruefbericht-2026-09-18.md) lists 141
confirmed findings, 35 of them wrong meanings. They
have **not yet been reviewed by native speakers**. Corrections are very welcome:
use the *Language correction* issue form.

**Audio.** Synthesised with Azure Neural Text-to-Speech: `bs-BA-GoranNeural`
(2,386 files), `bs-BA-VesnaNeural` (1,704: one per story and the
1,652 words of the B2 stories) and `hr-HR-SreckoNeural`
(13, where the Bosnian voice mispronounced a word). It is synthetic speech,
not a recording of a person. Known pronunciation issues are documented in
[`docs/TONBEFUNDE.md`](../docs/TONBEFUNDE.md). If you republish the audio, say that it is
synthetic. It must not be used to train speech synthesis or other speech or
voice models, because Microsoft's terms for Azure TTS output do not allow
that; the store version of the Zmaj app uses other word and sentence
recordings, which are not part of this dataset.

## Intended uses

- language-learning apps, flashcards and classroom material for Bosnian;
- heritage-language learners in the diaspora (Germany, Austria, Scandinavia,
  Turkey, the Netherlands, France), which is why these eight languages exist;
- low-resource NLP: parallel phrase pairs and evaluation or fine-tuning data
  for Bosnian machine translation.

<!-- 06.10.2026: "TTS" und "pronunciation lexicon" als Verwendungszweck
gestrichen. Die MP3 sind Ausgabe von Azure TTS; Microsofts Bedingungen
verbieten, sie zum Bauen oder Trainieren von Sprachsynthese zu nutzen, also
darf der offene Datensatz dafür nicht werben. Die Store-App spricht ab
Build 96 Wörter und Sätze mit anderen Aufnahmen (ElevenLabs). Die gehören
nie nach web/audio/ oder data/: ElevenLabs verbietet, sie in Datensätzen
weiterzugeben, die für KI-Training taugen. -->

## Limitations

- Ijekavian Bosnian only. Ekavian/Serbian or Croatian standard forms appear only
  where the course explains the difference.
- Small by NLP standards; it is a curated course, not a corpus.
- The `id` of a word is `"<german meaning>:<bosnian>"` and is **stable**: the
  app stores progress under it. It is not meant to be read as a translation.
- Non-German translations can contain errors (see above).

## Maintenance

Released together with the app. A change of fields raises `format_version`;
new words do not. Report problems at
https://github.com/zmaj-lernapp/zmaj/issues.
