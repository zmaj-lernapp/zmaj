# Changelog

All notable changes to this repository. The app's user-facing release notes
are in the Play Store listing. Format:
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### For 2.2 (not released yet)

- Spaced review in sentences: a due word is asked inside a sentence where one fits, as
  a gap or with tiles, and each time in a different sentence than last time. Without a
  fitting sentence it is asked alone, as before. About 4,300 example sentences from B1
  and B2 are used for this once the learner has met them (`beispielsaetze.py`).
- Five instead of three word slots per lesson for due words. If more than 20 are
  waiting, a lesson brings two new words instead of five.
- Gaps can ask for an inflected form (*rade* for *raditi*): four answers to choose
  from, and the answer counts for the base word.
- Prepared, switched off: a subscription bought in one store also counts on devices
  with the other store, through the Zmaj account. Without `abo_dienst` in the private
  build settings the app behaves as before.
- Accessibility: every window has a role and a spoken name, takes the focus, keeps
  the Tab key inside, closes with Escape where the back key closes it, and gives the
  focus back. Every view has one main heading. The heart button keeps its focus.
- A short message appears if the device cannot save progress because its storage is
  full.
- Large system font: tab names are no longer cut off and nothing sticks out of the
  screen at 200 %.
- Danish uses one word for the streak protection everywhere.
- In the installed app the content is read directly, without first asking for a
  local server.
- Source comments are removed from the packaged copy (about 720 KB); line numbers
  stay the same.
- Two devices, one account: opening the second device no longer uses up a streak
  protection for a day that was learned on the first; removed stars and solved
  mistakes stay removed (new field `entfernt` in the saved state); both devices show
  the same daily goals from the day after signing in or updating.
- First start with 2.2: if something has not been synced yet, the cloud copy is read
  and merged once before anything is written.
- If the age check never answers, the app asks again after returning to it, at most
  twice.
- Gender questions in the grammar units also offer the word to listen to; two
  sentences read *s bratom*, *s mlijekom* in every language, as recorded.

### For 2.1 (not released yet)

- 1,309 new B2 words, each with an example sentence, in 111 new levels: clothes and
  looks, cooking, children and old age, weather, garden and village, phone and
  parcels, homesickness and farewells, feelings, jobs, verb pairs and adjectives.
  409 levels, 10,809 entries.
- After every answer the solution can be played again, in all exercise types and in
  the grammar units.
- Typing: *bostan* counts for watermelon.
- The card shown to children under 13 links to the page for deleting an account and
  says where to cancel a subscription.
- The cloud backup is compressed as soon as the larger vocabulary no longer fits
  uncompressed; smaller backups keep the form that versions 1.1 to 1.3 can read.
- Progress is backed up every time you leave the app if something has changed, at
  most every ten minutes (before: once a day). Two devices used at the same moment
  no longer overwrite each other: a device only writes if nobody else has written
  since it last looked, otherwise it merges first.
- If a device loses its saved progress but is still signed in, it now loads the
  backup and merges instead of overwriting it with an empty state. Signing out or
  deleting the account still clears the device.

### After 1.5 (goes out with 1.6)

- 20 B2 reading texts in the style of the B2 exam: official letters,
  complaints, comments, news reports, interviews and instructions, 300 to 500
  words each, with six questions in every interface language. Vesna reads
  them aloud with word timings, and every tappable word has its own audio.
  The stories path now has 52 stories; only C1 still shows "soon".
- The "Skip" button in listening, speaking and tile exercises no longer wraps
  its arrow alone onto a second line. Chrome broke the line before the arrow
  despite the non-breaking space, for example in German at 364-376 px and in
  Swedish at 344-356 px screen width.
- Browser test for the privacy text "How often" reads the account version from
  `sprachen.texte()` instead of the gitignored `web/inhalt/`, so it also runs
  in CI.

### Android 1.5 (Google Play, versionCode 118, store package built 28.11.2026)

What learners notice compared with 1.4. The details of each change are in the
commits on `sammeln-v113`.
- 97 new words, 66 of them with an example sentence, such as *patike*
  (sneakers), and a new B1 level "Ordinal numbers" after "Time expressions"
  (*četvrti* to *hiljaditi*; feminine and neuter forms and "4." count when
  typing): 298 levels.
- "Trousers" is now *pantalone / hlače*, *radnja* is the small shop and the new
  *trgovina* the big one. Progress, stars and review boxes move along.
- Typing: 954 more forms with the same meaning count as right (Croatian or
  Serbian standard forms, everyday Bosnian forms and synonyms such as
  *krumpir*, *tjedan*, *kava*). The app still shows and teaches only its own
  form, and the forms the maintainer rejected stay wrong.
- New recordings for eleven words (*kuća*, *grad*, *most*, *more* …), and words
  spelled the same get a recording for each meaning (*sam* "am" no longer
  sounds like *sam* "alone").
- Gap sentences: after "Check", "Listen" plays the whole sentence again, and a
  wrong choice shows what the chosen word means (*jezero* = lake).
- Review tab: "Due today" comes first, and a red counter on the tab shows how
  many words are due today.
- "Sign out" shows a spinning circle with "Saving your progress …" until the
  last upload is done; the button is locked meanwhile.
- The back key on the start page puts the app away instead of closing it.
- A double tap after the last word card no longer costs a heart, lessons in
  late levels start faster, and the app is about 12 MB smaller (audio at 20
  instead of 24 kbit/s, shorter silence after each word).
- "At the dentist": words can be starred and come up in the round "Marked".

### Added
- Achievements (approved by the maintainer on 13.11.2026): 18 badges for
  learning days (7, 30, 100, 365, 1000), the longest streak (blue 30, purple
  100, gold 365), words learned (100, 500, 1,000, 2,500), all levels of A1, A2
  and B1, stories (the first, all) and 100 words that reached the 90-day step
  of the review boxes. Badges are earned
  retroactively from what the app already stores (one short note "Du hast
  schon 6 Abzeichen" after the update, once the splash screen is gone; a
  device's first sync with an account counts the same way, so old badges get
  no invented date and no red dot) and stay once earned, even if the number
  behind them drops. They show as a compact row at the top of the profile (the
  three newest and "7 of 18"; a tap opens the whole wall on a page of its own,
  and back leads to the profile) and a quiet line on the result screen of a
  lesson, test, review round or story. On the start page only a red dot on the
  profile button says that a badge has not been seen on the wall yet (moved
  there on 14.11.2026 at the maintainer's request; until then the row stood
  under "Weitermachen"). The profile button is now always there, also without
  an account (web demo, the first lesson before the mandatory sign-in); without
  an account the profile shows achievements and streak only. On the wall,
  screen readers hear the whole sentence ("100 Wörter sitzen, geschafft")
  instead of "100, geschafft" (review for 1.4, S15). The card with confetti
  stays reserved for learning days. No new field in the saved progress: `e:<id>`
  in `gefeiert`, the date in `wann` where it cannot be recomputed, about 360
  bytes with all 18. Which badges were already seen is kept on the device only.
  Every badge has its own picture painted with Gemini in the style of the
  dragon (`web/erfolge`, 128 × 128 WebP), and the picture grows along its
  chain: a calendar with a check, star, trophy, crown and a golden calendar
  with a gem; one card, three cards, a thick deck and a full card box; one, two
  and three steps (their ring now shows A1, A2, B1); one book and a pile of
  books; the brain. The flame badges keep the painted streak flame in their
  colour. Texts in all eight languages (not by native speakers).
- Stage tabs A1 · A2 · B1 · B2 · C1 in the learning path (13.11.2026, variant B
  of the maintainer's decision). The path opens in the tab of "Continue"; section
  numbers, level numbers and colours start again in every tab; C1 is empty
  ("soon"). Unlocking stays one chain across all tabs. A locked tab can be opened
  early with a skip-ahead test: 15 questions from the previous tab, 12 correct
  opens it; every wrong answer costs a heart like the level test, skipped levels
  are open but not passed. Levels with known words always stay open. Two new
  levels hold 40 frequent words that came only in B1 before (*Little words* in
  A1, *Everyday words* in A2); the entries only moved, IDs, audio and progress
  stay. *tako* and *pa*, now in the same level, never appear in the same multiple
  choice (`NIE_NEBENEINANDER`; in English *pa* is "and then / so"). "At home"
  now comes after "Cases 1"; "Building sentences" is split into
  two sections. 297 levels, 27 sections: B2 went from 14 sections to nine,
  one per colour (old 18+19, 21+22, 23+24, 28+29 and 30+31 merged; level order
  and progress unchanged). The tab bar shows the progress as "112/129" so that
  it fits 360 px in all eight languages (screen readers hear the full sentence);
  at 320 px or with a large system font the line gets smaller (down to 7 px),
  and if that is not enough, "done" and "locked" show only their sign and the
  progress only the number passed, so no number is ever cut off. Dutch "soon"
  is now *volgt* instead of *binnenkort*. Tapping a tab keeps the tab bar exactly
  where it is on the screen and only changes what is below it (reported by the
  maintainer on 14.11.2026: after tapping B1 the page jumped back to the top,
  because the page was briefly shorter than the screen while the sections were
  redrawn).
  Learners placed before the tabs get the two new levels as "Continue" even
  though they lie before their placement; once passed, "Continue" and the
  button after the test lead to the other new level and then back to the
  placement, not to level 1 (passing them does not count as "learning from the
  start"). A placement from 1.3 at "Asking questions" also covered "At home";
  those five levels stay open, and "Continue" skips them as it did in 1.3.
  Without hearts the skip-ahead test
  offers the same ways to a heart as the level test (video, coins).
- 20 reading stories for B1 (decided by the maintainer on 13.11.2026), in four
  packages, in the same chain as the twelve older stories (since 17.11.2026
  ordered by stage and difficulty, see *Changed*): the three
  approved samples (*Ljeto kod nane na selu*, *Voz Sarajevo–Mostar*,
  *Izgubljeni telefon*) and 17 more written the same way, 160 to 200 words
  each, in paragraphs, with three questions whose wrong answers are about as
  long as the right one, and every word tappable. Three topics that came up
  twice were replaced by a weather report (*Vrijeme za vikend*), a flat advert
  (*Izdajem stan*) and an e-mail (*Mejl rođaku*). Texts, translations and
  questions in all eight languages (translations not by native speakers).
  Every word form stands in exactly one glossary block, with one meaning that
  fits every story: 32 stories and 1,515 glossary entries in total. Since
  16.11.2026 the Azure voice Vesna reads all 20 aloud, like the older stories,
  with word timings for the read-along highlight (`g13.mp3` to `g32.mp3`), after
  the maintainer had answered every open Bosnian question about the texts. The
  words that occur only in these stories have no recording yet: words and
  sentences are spoken by the Emir voice, not by Azure
  (`tests/offen_lesetexte.json`, `WOERTER` in `tests/offen_b1_teil2.py`).
  `ton_bauen.py --nur-geschichten` synthesises stories only, and
  `ZMAJ_TTS_ZUGANG` points `ton_bauen.py` and `wortzeiten_holen.py` to an access
  file outside the repository. `tests/test_offen_lesetexte.py`, `tests/test_wortzeiten.py`.
- A sandbox in the test app only (8.11.2026): when Android reports the app ID
  `de.smartdragon.zmaj.test` and the build carries a "-test" version, every
  level, section, level test and story is open, without writing anything into
  `passed`, `known` or `read`; the version line says "Sandbox: alles offen".
  Hearts, ads, the placement test and saving work as before. The store app and
  the browser version stay locked exactly as before.
- Ten grammar lessons for B1 (approved by the maintainer on 7.11.2026), each in
  the level it explains: verb pairs, present-tense stems, the imperative, dates
  and times, ne-/ni- words and collective numbers, the conditional, possessive
  adjectives, the future II, relative clauses and the order of the small words.
  26 lessons and 175 exercises in total. Their answers and Bosnian table cells
  are in `GLEICH`. All 255 new texts are translated into en, tr, sv, nl, nb,
  da and fr (not by native speakers).
  In the past tense lesson "to a man" moved into the brackets of „Šta si ___?“,
  so its solution line no longer shows a stray quotation mark.
- Vocabulary packages 10 to 20, level B2 (reviewed by a native speaker on 7.11.2026):
  1,773 words and 1,774 example sentences, each word right before its sentence
  (3,546 new entries; *zaposlenik / uposlenik* was already there and only gets its
  sentence, and *nego i / već i* sounded odd on its own, so only its sentence stays,
  decided by the native speaker on 8.11.2026). 14 new sections behind B1, each in the next colour: 18 · Thinking and
  opinion, 19 · People and relationships, 20 · Work and economy, 21 · Media and
  culture, 22 · Environment and technology, 23 · Society and politics, 24 · Law and
  authorities, 25 · House and home, 26 · Health and sport, 27 · School and knowledge,
  28 · Town, traffic and travel, 29 · Land, animals and plants, 30 · Acting and
  changing, 31 · Saying it more precisely (129 levels; groups of more than 20 words
  are split into two levels). 201 new pairs with `partner` on both words, also on
  the older verb (*pitati* - *upitati*, *iznajmiti* - *iznajmljivati*); *izvršiti* has
  two partners. Existing words change instead of getting a second entry, progress
  moves along through `UMBENANNT`: *iznajmiti* now means "to let" (renting is the new
  *unajmiti*), *produžni kabl* becomes *produžni kabel*, *zaposlenik* becomes
  *zaposlenik / uposlenik*. 41 words show two forms (*prijevoz / prevoz*,
  *gas / plin*, *dosad / dosada*); second forms count when typing exactly as the
  native speaker decided, forms he ruled out do not (*kabl*, *kemija*, *znanstveni*,
  *vaspitanje*, *ubijeđivati*). 80 more pairs that share part of a meaning never
  appear in the same multiple choice (`NIE_NEBENEINANDER`).
  The 15 entries that waited for a recording (*rub*, *ivica*, *poteškoća*, *smijeh*,
  *rat*, *dova*, *mezarje*, *dići*, *dizati*, *plakati*, *mrtav*, *uopšte*,
  *naime / jer*, *poput / kao*, *ukupno*) now stand in their levels, with their
  sentences: 7,997 entries in total, 295 levels, 31 sections. "At the dentist" gets
  its 8 waiting entries (127 entries). All new texts are translated into the seven
  other languages. Emir speaks the new words and sentences (3,634 recordings,
  w5317–w8952, in the Android app only); the sentence for *smijeh* keeps its older
  recording (w5331, checked by the native speaker on 8.11.2026). "Besitz" and "Einzahl" are also table headers of the
  B1 grammar, so the words *posjed* and *jednina* get their meaning through
  `woerter` in every language and the tables keep theirs.
- Hidden section "At the dentist" (`zahnarzt.py`, 7 levels, 111 entries, reviewed by a
  native speaker on 6.11.2026), written from the dentist's point of view: tap the
  version line in the settings seven times and enter the word `zahnarzt`. It unlocks
  nothing paid. Without the word nothing changes; even with it the section stays out of
  every count (levels, words, learning days, daily goals, "continue", review), the dataset and the
  Anki decks. Progress goes with the account. Recordings only in the store version
  (`ton_nur_emir.json`, w5206–w5316).
- Vocabulary packages 5 to 9 (reviewed by a native speaker on 6.11.2026):
  738 words and 741 example sentences, each word right before its sentence (1,479
  new entries, 4,421 in total, 166 levels, 17 sections). Section 10 gets 22 levels of verbs before
  "When something happens", 136 new pairs with `partner` on both words, also on
  the older verb (*nositi* - *ponijeti*, *snimiti* - *snimati*); *povući* has two
  partners. Three new sections, each in the next colour: section 15 · Basic
  concepts (12 levels), section 16 · People and society (13 levels) and section
  17 · How, where and when (12 levels). *mačak* (tomcat) joins *mačka* in Animals
  & nature. Existing words get a second form instead of a second entry:
  *doktor / ljekar*, *dozvoliti / dopustiti* ("to allow / to permit"),
  *dozvoljavati / dopuštati*; progress moves along through `UMBENANNT`, and the
  finished sentences of *ljekar*, *dopustiti* and *dopuštati* are entries of their
  own. Second forms approved by the native speaker count when typing (*uvjet*,
  *utjecaj*, *dečko*, *organizirati*), forms he ruled out do not (*poduzeće*,
  *projekt*, *strana* for "page", *sudjelovati*, *preći*, *sopstven*, *natrag*).
  Four pairs that share a meaning never appear in the same multiple choice
  (`NIE_NEBENEINANDER`: *sav* / *cijeli*, *tu* / *ovdje*, *tako* / *ovako*,
  *vrlo / veoma* / *jako*). The app speaks all new entries with recordings that
  only the store version contains (`ton_nur_emir.json`, w3724–w5205); the web demo,
  the dataset and the Anki decks have no audio for them. 15 entries whose recording
  is still missing or unusable wait outside the app.
- Vocabulary packages 3 and 4 (reviewed by a native speaker on 31.10. and
  1.11.2026): 300 words, each followed by its example sentence (600 new
  entries, 2,942 in total, 107 levels). Section 10 gets three levels before
  "When something happens": "Buying and returning", "Spending and saving
  money" and "Pairs: more verbs". Three new sections complete the B1 stage
  of the course plan, each in the next colour: section 12 · Body and health
  (8 levels: body parts, illness, ailments, at the doctor's office, at the
  pharmacy, healthy living), section 13 · Time and leisure (6 levels: time
  expressions, sports, hobbies, media, travel) and section 14 · Learning
  and working (4 levels: school, studying, jobs, at work). `partner` is set
  on both words of 27 new pairs, also on the older verb from packages 1 and
  2; *izabrati* ("to decide / to choose") and *birati* ("to pick / to
  choose") are a pair with different meanings, like *popiti* and *piti*.
  Second forms approved by the native speaker count when typing (*nogomet*,
  *naočare*, *momenat* …), forms he ruled out do not (*ranac*, *grudi*,
  *rentgen*, *prepisati*, *odabrati*). Words spelled like another word
  (*jezik* "tongue" and "language", *vrijeme* "time" and "weather") never
  appear together as answer options. *budućnost* has its own translations,
  because "Zukunft" is also the title of the future-tense lesson. The app
  speaks all new words and example sentences with recordings that only the
  store version contains (`ton_nur_emir.json`, w3124–w3723; *zarađivati*,
  *jezik*, *vrijeme* and *još* already had theirs); the web demo, the
  dataset and the Anki decks have no audio for them.
- Vocabulary package 2 (reviewed by a native speaker on 31.10.2026): 151
  words, each followed by its example sentence (302 new entries, 2,342 in
  total, 86 levels). Section 10 gets four levels before "When something
  happens": three that bring the second verb of a pair (*gubiti* to
  *izgubiti*, *pokazivati* to *pokazati*) and "Around the house". The new
  section 11 · How things are has seven levels of adjectives (opposites,
  character, feelings, the five senses) and carries the second colour. The
  app shows the masculine form (*dug*); the feminine and neuter forms
  (*duga*, *dugo*) count when typing. Words spelled like another word
  (*dug* "long" and *dug* "debt", *jako* "very" as the neuter of *jak*)
  never appear together as answer options. `partner` is now set on both
  words of each new pair. *okus* (taste of food) and *ukus* (taste in
  style) are two words. In Norwegian, "putzen" is now "gjøre rent", because
  "vaske" is the new word for "waschen" in the same level. The app speaks
  all new words and example sentences with recordings that only the store
  version contains (`ton_nur_emir.json`, w2822–w3123; *dug* and *skuhati*
  already had theirs); the web demo, the dataset and the Anki decks have
  no audio for them.
- Section 10 · Doings and dealings (vocabulary package 1, reviewed by a
  native speaker on 31.10.2026): 140 verbs and 10 emergency words in 10 new
  levels, each word followed by its example sentence (300 new entries,
  2,040 in total). Aspect pairs such as *ostati* / *ostajati* (both "to
  stay") are learned separately, with their own IDs; the app does not show
  the aspect. The two never appear together as answer options, and typing
  the other verb of the pair gives a one-time "Almost right! It's the other
  verb of the pair." instead of costing a life (new field `partner` in
  `vokabeln.py`, new text `task.partner` in all eight languages). Forms with
  " / " (*boljeti / boliti*) count one by one when typing, `auch` adds
  *izići*, *dobijati* and three words for the ambulance. The new section has
  no tenth colour yet and repeats the first. The app speaks the 146 words
  that were not in the app before and all 150 example sentences with
  recordings that only the store version contains (`ton_nur_emir.json`,
  words w2521–w2671, sentences w2672–w2821); the web demo, the dataset and
  the Anki decks have no audio for them.
- The iPhone and iPad page is up to date with 1.3 (6.11.2026, branch `ios-web`): all new
  vocabulary, feedback through the contact form, the ad switch for subscribers, tablets and
  the audio path, and the iOS terms and privacy policy follow the wording of 1.3. The hidden
  section "At the dentist" does not exist there: the build leaves out its content and audio,
  and the switch from an account stays in the saved progress without showing anything
  (App Review Guideline 2.5.19). Android is unchanged.
- Groundwork for the iPhone and iPad app (30.10.2026, branch `ios-web`):
  one platform switch (`PLATTFORM`: `android`, `ios` or `web`, decided once
  in the small script in the page head). On iOS only: the back button in
  the header (there is no system back key), the page respects the notch
  and home indicator (`viewport-fit=cover` plus `env(safe-area-inset-*)`),
  interface texts without Google Play or Android (`<key>_ios` in all eight
  languages, and iOS versions of the terms and the privacy policy with
  Apple as the seller), "Sign in with Apple" next to Google (Firebase
  `signInWithIdp` with nonce; deleting the account revokes Apple's token
  first), "Later" on the sign-in page (once a day), the subscription box
  with Apple's required details, "Restore purchases" and "Manage
  subscription" via Apple, Apple's own rating prompt instead of the rating
  card, "Report ad" after full-screen ads and in the settings, App
  Tracking Transparency after Google's consent form, iOS test ad units,
  no vibration switch, no hidden switches, no in-app updates.
  `app_bauen.py --ios` builds the content for the iOS shell (AAC audio,
  `npx cap sync ios`), `--ios --ci` without anything private for the cloud
  build. Android behaves exactly as before.
- Demo run for the iOS cloud check (30.10.2026, stage A8):
  `app_bauen.py --ios --ci --vorfuehrung` adds `vorfuehrung_ios.js` to the
  cloud build only. On the second start in the simulator the page opens
  the learning path, a lesson, the settings, the subscription box and the
  sign-in page by itself and names each screen in the log, so the shell's
  workflow can take screenshots. Never part of a store build; the switch
  only works together with `--ci`.
- Spaced review of learned words (Leitner box, decided on 28.10.2026):
  every word you know has a level with a fixed interval of 1, 3, 7, 14, 30,
  90 or 180 days. A right answer moves it up one level, also before the
  due date, but at most once a day (a word you already practised today
  stays where it is, and a right answer never brings the date closer); a
  wrong answer moves it back two (never below the first). Every lesson fills up to 3 of its
  10 word slots with due words, marked "Review: <level>" as in the level
  test, never as a speaking task (those can be skipped); new words and the
  "Continue" button stay as they are. The Review tab has a third box, "Due
  today", below the two existing ones, with its own round: lives, streak,
  coins and daily quests as in the other rounds, and a wrong answer also
  goes to the mistakes box. At most 30 due words a day; the rest stays due
  for the following days. The most overdue relative to its interval comes
  first, so a word learned yesterday comes before one that is a few days
  late after 90 days. The review day starts at 4 a.m., so a word learned
  just before midnight is not due minutes later. Words learned before the
  update get their first date spread over the coming weeks, at most 10 a
  day, oldest levels first. Answers in lessons, rounds and level tests
  count, the placement test does not. The progress keeps this in a new
  field `kartei` (level, due day and last practised day per word, days
  counted from 2026-08-01, about 40 bytes per word): in the device
  storage, the backup file (older files without it still load) and the
  cloud backup, where per word the more recently practised state wins.
  New texts in all eight languages.
- Account (Android app, v109): after the first lesson – or the placement
  test – the app asks you to sign in, with Google or with email and
  password ("Forgot password?" included). Existing learners sign in once at
  the next start; the progress on the phone is merged into the account, never
  overwritten. You stay signed in across restarts and updates until you sign
  out or delete the account. Without internet you just keep learning; the
  sign-in comes when the connection is back, never in the middle of a lesson.
  If Firebase or Google fails, "Keep learning for now" works the same way
  until the next start. Progress is backed up at most once a day to Cloud
  Firestore in Frankfurt. Signing out and deleting the account are on the
  profile page; both reset the progress on the phone. Deleting first asks
  for the password or the Google account, so cancelling deletes nothing.
  Accounts can also be deleted by email
  (`konto-loeschen.html`). Switching phones keeps you signed in (Android's
  backup plus a restore key through the Credential Manager). The source keeps
  `CLOUD_AN = false`: without the private `cloud_zugang.json`, the app and the
  web demo behave exactly as before, and a release build (`app_bauen.py
  --aab`) stops unless `--ohne-anmeldung` is given.
- Typing exercises and cloze sentences: an answer one keystroke away from a
  correct one (a letter wrong, missing, extra or two swapped; answers of four
  letters or more) shows "Almost right!" and leaves the field open for one
  more try, without costing a life. This includes a wrong ending ("nedjelji"
  for "nedjelja") and another real word ("deset" for "devet"). One hint
  per task; missing diacritics still count as correct straight away.
- Cloze and tile sentences: in 36 sentences the number now changes from
  task to task ("Sada je sedam sati." – "It is 7 o'clock now."), only with
  the numbers a native speaker approved (`"zahl"` in `vokabeln.py`). The
  Bosnian sentence spells the number out, the translation shows it as a
  digit (Turkish with the right suffix: 7'de, 3'te). Another number only
  comes once its word has been learned (or the numbers level has been
  passed or skipped by the placement test) and the sentence has a recording;
  the new recordings exist only in the store version, so the web demo keeps
  today's number. A retry keeps the number, and mistakes and stars stay one
  entry per sentence. "Dva plus dva je četiri." is now "Dva plus dva su
  četiri."; mistakes and stars on it carry over.
- Family level: twelve more relatives, so that aunts, uncles and cousins
  are named by side as in Bosnian (strina / amidžinica, ujna / daidžinica,
  tetak, amidžić, daidžić, tetić and their female forms, rođaka, nećak,
  nećakinja). amidža and daidža now also show stric and ujak; the pet
  names striko, adžo, ujo and dajo count as correct when typed. Progress
  on the four renamed words (tetka, amidža, daidža, rođak) carries over.
  The app speaks the new words with recordings that only the store
  version contains (`ton_nur_emir.json`); the web demo, the dataset and
  the Anki decks have no audio for them.
- Lessons, review rounds and level tests: a round star button at the top
  right of the exercise card, next to the dragon, marks a word, cloze
  sentence, tile sentence or grammar exercise for later (one star per
  word, up to 300; not in the placement test or on result screens). The
  Review tab shows a second box, "Marked", built like the unchanged
  mistakes box above it; its round picks up to ten marked items, least
  recently practised first, costs lives like a lesson, and stars stay
  until the learner removes them. The big "Continue" button is
  unchanged. Stars are part of the backup file.
- Lessons: a new exercise builds whole Bosnian sentences from word tiles
  (two per lesson, from level 1 on). Several word orders count as correct,
  a sentence only appears once its words have been met, and mistakes go to
  the Review tab. 357 sentences across all 65 levels (`SATZBAU` in
  `vokabeln.py`), 48 of them new with audio; requested by a tester.
  The answer area is ruled like a notebook with each row of tiles standing
  on its own line, and tiles glide to their place instead of jumping
  (unless "reduce motion" is switched on).
- Settings: monthly subscribers can switch to the yearly plan in the app; the
  price is shown right above the button.
- Reminders: several texts per reminder type that change by day, with Zmaj as
  the sender, and one gentle comeback note after a longer break.
- `huelle.py`: the build scripts find the Android shell as `../zmaj-android`
  or `../zmaj-huelle` (fresh clone), or via `ZMAJ_HUELLE`.
- OpenSSF Best Practices entry (project 15225) with badge in the README.
- DOI 10.5281/zenodo.23146609 (Zenodo, all versions) in the README, `CITATION.cff` and the
  dataset documentation.
- Settings: "Rate Zmaj", "Recommend Zmaj" and links to Zmaj on TikTok,
  Instagram and YouTube; the website footer links the same channels.
- Settings: a short notice with a link to Google Play when a subscription is
  on hold because a payment failed.
- In-app updates through Google Play: an update normally downloads in the
  background while you keep learning, then a small bar offers a restart.
  An update that fixes a severe security issue or another serious bug is
  mandatory (Google's update priority 4 or higher, or a `versionCode` that is
  a multiple of 100).
- `app_bauen.py --pflicht` builds such a mandatory update (next multiple of
  100); normal builds skip multiples of 100, and an unknown switch aborts the
  build before anything is copied.
- Website: `links.html`, a link page for the TikTok, Instagram and YouTube
  profiles (`links.html?von=tiktok` and so on), in all eight languages,
  chosen from the phone's language list (English otherwise). Four large
  buttons of equal width: the official "Get it on Google Play" badge in the
  page's language, with the channel as campaign source in `referrer=`
  (`utm_source=tiktok|instagram|youtube&utm_medium=bio`, otherwise
  `utm_source=linkseite`, also without JavaScript; until 12.11.2026
  `utm_medium=social&utm_campaign=bio` and `web`), then Instagram, TikTok
  and YouTube with their logos. Below,
  in small print, contact, legal notice, privacy policy, terms of use, the
  note "Characters & voices made with AI" and the Google Play trademark
  notice. The badges and logos are stored unchanged in `grafik/marken`
  (sources and checksums in `QUELLEN.md`); nothing is loaded from other
  servers. No counter, no cookies, nothing stored on the device; a Content
  Security Policy allows only the page's own script, style and images.

### Changed
- Reading stories by stage (maintainer's decision, 17.11.2026: only A1, A2 and so
  on, from very easy to harder, no "official language"). Every story now has the
  stage A1, A2, B1 or B2 like the learning path instead of a theme ("Kinderbuch",
  "Einfach", "Mittel", "Fortgeschritten", "Amtssprache"); the themes and their
  translations are gone in all eight languages, also from the hidden summary line.
  The list goes stage by stage and from easy to hard within each stage, measured by
  length, sentence length, subordinate clauses, tenses, cases and vocabulary: A1 has
  five stories (*Mira i Rex*, *Moja porodica*, *Naša kuća*, *Na pijaci*, *Moj dan*),
  A2 six (*Na općini*, *Jučer*, *U gradu*, *Kupujemo kuću*, *Put u Bosnu*, *Pismo
  nani*), B1 the 20 B1 reading stories from easy to hard and *Razgovor za posao*
  last; B2 has none yet. The order is `REIHENFOLGE` in `geschichten.py`, and
  `inhalt.pruefe_vokabeln()` reports a story without a valid stage or out of order.
  The stories tab shows the same stage tabs as the learning path (same look,
  "read/total" per tab, B2 and C1 "soon", a tab with no open story says which stage
  comes first, and tapping a tab keeps the bar where it is). It opens on the tab of
  the next unread story; a tab picked by hand stays until that story moves to
  another tab. Numbers and "Story 2 of 6" count per tab, and the header of a story
  reads "A1 · goes with level …". Unlocking: a story is open when it has been read,
  when the one before it has been read, or when the one before it in the old order
  has been read (`GESCH_ALTE_FOLGE`), so nothing that was open before closes, for
  any saved progress, from the cloud or a backup file too. Without that, *Razgovor
  za posao* (12th before, now last in B1) would have locked again for everyone who
  had read up to *Kupujemo kuću*. IDs, texts, questions, translations and recordings
  stay (the recordings are found by their text); `data/stories.json` and the
  parallel corpus follow the new order, with `stage` "A1" etc. in every language.
- Speaking: targets of three sounds or fewer, counted the way the comparison counts
  them (*Da*, *Ne*, *pas*, *sin*, *čaj*), now count only when heard exactly
  (maintainer's decision, 16.11.2026). Until now one letter could differ, so *pa*
  counted for *pas*, *sir* for *sin*, *na* for *ne* and *dva*, *dan* or *pa* for *Da*.
  In return, repetitions and the filler words *pa, eto, evo, ovaj, hm, aha, ok* around
  the word are fine, and so are the hesitation *e / ee / eee* and *okay / okej /
  okey* (maintainer's decision, 16.11.2026): *Pa da*, *Da da*, *Ćao ćao*, *Eee da* and
  *Okej da* count, *e* alone, *Pa dva*, *Ne znam* for *Ne* and *Ko je* for *Ko?* do
  not, and neither does the word written together (*dada*), which would let *nana*
  count for *na* and *jaja* for *Ja*. Targets of four sounds or more are unchanged.
  Of 559 short single-word targets, 498 accepted another word of the app before and
  314 now (of those with three sounds or fewer only *Šta?*, which takes *što*, see
  below); wrong short words that pass in the test corpus drop from 453 of 555 to 0.
- Speaking: the way the Croatian recognizer writes a few short words now counts for
  the app's form (maintainer's decision, 16.11.2026): *Tko* for *Ko*, *Što* for *Šta*,
  *Ćau*, *Čau* and *Ciao* for *Ćao*, as a word and in sentences (*Tko je to?* for
  *Ko je to?*, *Ćau ćau* for *Ćao*). Only whole words of what was heard are rewritten,
  and only where the target has the app's form and not the recognizer's own, so
  *sto* (hundred) never becomes *šta*, *zašto* and *nešto* stay as they are, and the
  app's word *što* ("that") does not take *Šta*. Typing is unchanged. In the test
  corpus no correct transcript is newly rejected; no other word of the app newly
  passes for a target of four to eight sounds (9.27 million pairs).
- Skipping a speaking task after a failed try in that task (a recognizer error, the
  time limit or a result judged wrong) no longer costs the daily task "without
  mistakes" (maintainer's decision, 16.11.2026). Skipping without trying counts as
  before, and statistics, the result screen and reviews still count every skip. No new
  field in the saved progress. When speaking is switched off for the session because
  every language keeps failing on Android, the speaking tasks still ahead in the
  running lesson are taken out at once instead of only from the next lesson on, so
  they no longer have to be skipped (17.11.2026); a refused microphone stays as it
  was.
- Browser tests no longer hand `mailto:` links to the operating system
  (16.11.2026). With the installed Chrome on Windows every feedback,
  withdrawal or recommend test opened a Windows "Choose an app" window,
  32 of them after one run. `tests_e2e/conftest.py` now adds a small script to
  every browser context that stops navigations to foreign schemes (`mailto:`,
  `tel:`, `intent:` …) through the Navigation API before Chrome passes them on;
  `page.route()` does not catch them. The address still reaches `Seite.fremd`,
  where `test_feedback.py` and `test_widerruf.py` read it. The app itself is
  unchanged. `tests_e2e/test_schema_sperre.py` (fails without the script).
- Golden heart with the full version (14.11.2026, the maintainer's wish after the
  purchase test on the iPhone): wherever the heart stands with ∞ (header, the heart
  in lessons and tests, the statistics on the result screen) it is now golden
  instead of red. Unlimited hearts without a purchase (test mode, gift) keep the red
  one. Painted with Gemini like the other symbols (`web/symbole/herzgold.webp`,
  128 × 128 WebP); screen readers still hear "Leben". `tests/test_symbole.py`,
  `tests_e2e/test_symbole_einheitlich.py`.
- The last emojis of the interface are painted pictures now, the same on Android
  and iPhone (14.11.2026, the maintainer after the iPhone test: "das muss einheitlich
  sein"): a chequered flag before "Level-Test" (was 🏁), a star before "Zmaj
  bewerten" (⭐), a blue heart after "Danke!" (💙), three painted sparkles around the
  golden streak flame (✨) and an envelope before the e-mail address in the profile
  (✉). The texts in all eight languages no longer carry the emoji; the picture comes
  from the code and is decoration next to the word (`web/symbole/ziel.webp`,
  `stern.webp`, `herzblau.webp`, `funken.webp`, `brief.webp`). Emojis in the
  notifications stay, the system shows those. `tests/test_symbole.py`,
  `tests_e2e/test_symbole_einheitlich.py`.
- 🎉 and ▶ are painted pictures as well (15.11.2026, the maintainer: "Male sie",
  approved with "Passt"): a painted play sign before "Lektion starten", "Weitermachen
  · …" and "Weiterlesen", and a painted party popper after "Lektion geschafft",
  "Runde geschafft", "Bestanden! Bravo", "… die ganze Sektion fertig" and "Geschichte
  geschafft!". The texts in all eight languages no longer carry the sign; the popper
  never stands alone on a line, it stays with the last word (`web/symbole/play.webp`,
  `konfetti.webp`). `tests/test_symbole.py`, `tests_e2e/test_symbole_einheitlich.py`,
  `tests_e2e/test_mitlesen.py`.
- Skip, pause, stop and cancel (14.11.2026, same request) no longer use ⏭ ⏸ ⏹ ✕,
  which every phone drew differently and the iPhone as coloured emoji. They are
  small signs drawn in the app itself (inline SVG in the colour of the button's
  text, as large as the text and centred to it): on the skip links of listening,
  speaking and tile tasks, on the pause and stop buttons when a story is read
  aloud, and on "Lektion abbrechen", "Test abbrechen" and "Test beenden". The
  texts in all eight languages no longer carry the sign. A no-break space keeps the
  sign with its word, so it never stands alone on a line; the stop button keeps its
  name "Stopp" for screen readers. `tests/test_symbole.py`, `tests/test_stern.py`,
  `tests_e2e/test_symbole_einheitlich.py`, `tests_e2e/test_mitlesen.py`.
- The B1 section "Körper und Gesundheit" is now called "Arzt & Gesundheit"
  (14.11.2026, the maintainer's choice; "Doctor & health", "Doktor ve sağlık",
  "Läkare & hälsa", "Dokter & gezondheid", "Lege & helse", "Læge & sundhed",
  "Médecin & santé"). Only the name changed: the section keeps its ID, colour and
  levels, and the A1 level "Körper & Gesundheit" keeps its name.
  `tests/test_sektion_arzt.py`.
- Terms of use, section 2 (review for 1.3, S30, the maintainer on 14.11.2026:
  "ja mach"): the app replaces no lessons, human translation and legal advice,
  and now also no medical explanation; health joins office, bank, property and
  employment contract among the levels where the words only help to follow a
  conversation. All eight languages, with and without an account, dated
  14.11.2026. A clarification, so no "terms changed" note.
  `tests/test_nutzungsbedingungen_s30.py`.
- Privacy policy, ads (review for 1.4, S23, the maintainer on 15.11.2026: yes):
  besides the advertising ID, Google's ad component also collects the app set ID,
  according to Google's data disclosure for AdMob. The sentence on what Google
  receives now names it, "the app set ID (an identifier that only applies to the
  apps of one developer)", in all eight languages, with and without an account;
  dated 16.11.2026. The website (`seite_bauen.py`) takes the same text.
  `tests/test_datenschutz_s23.py`.
- Privacy policy for iPhone and iPad, ads (the maintainer on 21.11.2026: yes):
  the sentence added on 16.11.2026, "Google processes the data for us under the
  same rules as in this privacy policy", described Google as our processor and
  contradicted the pointer to Google's own privacy policy. For AdMob Google is
  an independent controller (Google Ads Controller-Controller Data Protection
  Terms). The sentence now says so, says that Google does not act on our behalf
  and has committed to complying with the GDPR, and keeps Apple's point that
  the data is protected to an equal standard. All eight languages, with each
  language's GDPR term for the controller as in section 1; the iOS policy is
  dated 21.11.2026, Android is unchanged. `tests/test_ios.py`.
- Privacy policy, section 3, "How often" (with an account only; approved by
  the maintainer on 17.11.2026): it said the app reads the account at most
  once a day on start and writes at most once a day on leaving, which no
  longer matched the cloud check on every opening. It now says that on
  opening the app briefly checks whether the account holds more recent
  progress, for example from another device, and loads it only then, and
  that it writes the progress at most twice a day, after learning and on
  leaving, plus once on signing in and once on signing out. All eight
  languages; the date of the policy stays and is set to the release day
  before the upload. The README and `FIREBASE_EINRICHTEN.md` (section 9, test
  step 4, and section 13: up to two writes per device and day, reads now the
  tighter Spark limit at about 5,000 daily active users) follow. In Turkish,
  French, English, Norwegian and Danish the sentence names who learns and
  what is left (you, the app), so it cannot be read as the app running or
  as leaving the progress. `tests/test_datenschutz_wie_oft.py`.
- Family level (13.11.2026, approved by the maintainer): *stričević* now counts
  as correct when typed next to *amidžić*, and *stričevka* next to *amidžična*,
  through `"auch"` like the pet names *striko* and *adžo*. IDs, display and
  recordings stay; both are not separate words and are never spoken.
- Cloud backup (1.4, decided by the maintainer on 13.11.2026): the app reads
  the old form and a packed one. Packed, every learned word is stored once
  instead of twice (in `gewusst` and in the review box), then gzipped with the
  browser's own `CompressionStream` and stored as Base64 in the same text
  field. A full 1.3 learner shrinks from about 857,000 to about 195,000 bytes,
  and 30,000 entries fit in about 783,000 of the 900,000. Step 1: the app
  packs only when the old form no longer fits (`CLOUD_IMMER_PACKEN` stays
  `false`), so a device with 1.3 notices nothing; 1.3 carries a packed backup
  along unchanged as a field of a newer version, and 1.4 merges both. Before
  each upload the app unpacks the packed text and compares it with the
  progress; if anything differs, it uploads the old form or nothing. If the
  device already knows the backup, it first fetches only `rev` (field mask)
  and loads the full backup only when another device wrote. `firestore.rules`
  is unchanged. `app_bauen.py --immer-packen` builds a test app that always
  packs, for the phone test with a device on 1.3. A device that received a
  packed backup while still on 1.3 carries it in its own progress; after the
  update to 1.4 it unpacks and merges it before its next upload, so the words
  of the device that wrote it stay in the cloud even when step 2 always packs
  (review finding, 13.11.2026). Only a packed field that cannot be unpacked is
  left out of a packed upload; it stays in the old form and on the device.
  `tests_e2e/test_cloud_packen.py`.
- Evening notifications with personality (decided by the maintainer on
  13.11.2026, thinned out on 14.11.2026): 17 new texts with Zmaj's humour
  replace the twelve plain reminder, streak and come-back texts, in all eight
  languages. Which group comes depends on the evening: streak at risk at 8 pm
  (A, from 7 days also praise), learned yesterday but no warning due at 7 pm
  (praise), a break of 2 to 6 days (come-back), the quiet message after 14
  days, otherwise "better late than never" or "grain by grain", after a
  learning day also the come-back texts. Of the 24 drafts the maintainer
  struck one streak text, the one showing a learned word on the lock screen
  and all six Bosnian word jokes. Placeholders are filled on the device:
  streak, next milestone, record, words learned (rounded down to 100), days
  of the break, the next open level and the flame colour. The text that has
  not come for the longest time wins, so the same one never comes two
  evenings in a row, and every situation has at least two texts. No name, no
  server; 7 pm and 8 pm stay fixed, at most one message per evening, the
  switches work as before. Hearts-refilled texts are unchanged.
- Tablets: from 600 points on the shorter side (Android's "sw600dp") the
  whole app scales up with the screen. Upright, the column fills about
  88 % of the width (10-inch tablet: everything 1.3 times larger); in
  landscape the column is 640 points wide and centred, and the app scales
  only as far as a lesson still fits without scrolling (7-inch: not at
  all); at most 1.4 times. Lessons, level tests
  and the placement test fill the screen: upright, the dragon and the task
  sit in the middle, the answers below, and Check/Continue at the bottom,
  with room reserved so nothing jumps after an answer. Phones (under 600
  points) look exactly as before. `tests_e2e/test_tablet.py`.
- Legal notice (app and website, all eight languages): it now says that it
  also applies to our profiles on TikTok, Instagram and YouTube.
- Account (v109): a new password needs 8 characters with an uppercase and
  a lowercase letter, a digit and a special character, and must not contain
  the part of the email address before the @. A checklist under the field
  ticks off each rule while typing (letters count only A–Z and a–z, as in
  Firebase); the same rules can be enforced in Firebase's password policy.
  The top bar (lives, coins, shop, profile, settings) stays in one row on
  phones down to 360 px wide; the profile button shows only its symbol, and
  the round buttons and the heart take taps on a 48 px tall area. The "You
  are signed in." message is gone. Wherever the app
  says a mail is on its way (confirming a new account, resetting the
  password), one short line says to look in the spam folder too.
- Settings → About shows the legal notice (Impressum) in all eight
  languages, the same text as on the website, readable offline; the
  sign-in screen has it too. Links in the legal texts open in the
  device's browser.
- Privacy policy (app and web demo, all eight languages, dated
  28.10.2026): a paragraph on the website zmaj-lernapp.github.io, which
  GitHub Pages hosts and where GitHub logs visitors' IP addresses. The
  contact form paragraph refers to it instead of repeating it.
- Cloud backup: up to 900,000 bytes per learner instead of 400,000
  characters (`firestore.rules` and `CLOUD_GROESSE_MAX`), measured in
  UTF-8 so the document stays below Firestore's 1 MiB. Merging, the
  backup file and the device storage keep new top-level fields that a
  newer app version adds to the progress, so this version does not drop
  them: the cloud's copy wins, a field the newer version removed stays
  removed, and when space runs short single fields stay out of the
  cloud, never all of them. A newer version keeps its own data in such
  fields only, not inside existing ones like the mistakes box or stars.
- Privacy policy and terms of use in all eight languages describe the
  account: what Firebase stores and where, how long, and how to delete it.
  The terms changed materially (account required), so existing users see the
  "terms changed" note once.
- The cloud backup no longer stores a device identifier (`rev` is a random
  value per write).
- Version number: the footer and Settings → About no longer show a fixed
  "v1.0". `app.fuss` and `app.ueber_kurz` hold `{version}` in all eight
  languages, and `t()` fills it from `APP_VERSION` in `web/index.html`. The
  number lives only in `versionName` in the private shell's
  `android/app/build.gradle` and is always the next store version (v109 is
  1.1, then 1.2, 1.3 … 1.9, 1.10). `app_bauen.py` writes it into the copy
  `www/index.html` (debug and `--nur-abgleich` with "-test") and, only after
  a finished `--aab`, raises it for the next release; a debug build,
  `--nur-abgleich` or a failed build leave it alone. A `versionName` that is
  not `major.minor` stops the build before anything is written. In the
  source, `APP_VERSION` is only a fallback for the web demo and the tests.

### Security
- The hidden developer switch no longer compares against a word in the
  source. `web/index.html` holds a placeholder; `app_bauen.py` inserts a
  PBKDF2 check value from the private Android shell at build time
  (`dauer_wort_setzen.py` creates it), and the build stops without it.
  Switches set with the old word no longer count.

### Added
- A one-time notice after a material change to the terms of use (section 9
  of the terms promised it). `AGB_WESENTLICH` in `web/index.html` holds the
  date of the last material change; new installs only remember it.
- Google Play's own payment-issue message ("fix payment") when a
  subscription payment failed, shown when the app comes to the foreground.

### Changed
- Lessons in the levels Numbers, Days of the week, Months, Numbers in a
  sentence, the verb levels (Conjugating verbs, Past tense, Future &
  plans, "Can, must, want", Daily routine) and Comparing & describing
  introduce their new words in order (jedan to deset, then nula;
  ponedjeljak to nedjelja; januar to decembar; jedan brat, dva brata,
  pet braće …; ja sam, ti si … oni su; bio sam, bio si, bio je …;
  morati, moram, moraš …; velik, veći, najveći; from getting up to going
  to bed) instead of at random (`"reihenfolge": True` in `vokabeln.py`).
  In Basics, Time and Weather & nature only a short series keeps its
  order (the greetings from Dobro jutro to Laku noć, the times of day,
  the seasons; `"reihe"`), the rest stays random. Learners already
  part-way through such a level get the words they have not learned yet
  in the same order; exercises within a lesson, reviews, level tests and
  the placement test stay shuffled.
- `app_bauen.py` converts the audio in the app bundle to Ogg/Opus at
  24 kbit/s (`ton_verkleinern()`, needs ffmpeg; cached in the shell): the
  audio inside the package shrinks from 26.9 MB to 10.2 MB. `web/audio`
  stays MP3 for the web demo, the dataset and the Anki decks.

### Fixed
- Story list: the level badge behind each title is gone; the level already stands in the tab above (decided by the maintainer on 18.11.2026).
- Cloud backup on Android (field test on a phone, 17.11.2026, with the
  maintainer's approval of "check the cloud on every opening"): progress
  learned on one phone did not reach the account for three days, and a second
  device that had already read the account that afternoon showed "your streak
  is broken" and an old level count until the next day. The app uploaded only
  when it went to the background, and Android ends an app that is swiped away
  before those requests finish; it read only once a day. With an account it
  now works like this:
  - On every start and every return to the foreground the app checks the
    account, but only the revision (`rev`, one read of a few hundred bytes).
    The whole progress is loaded only when another device has written; then it
    is merged and the start page shows it at once (in the middle of a lesson
    or story it counts from the next one, as before). At most once every two
    minutes (`CLOUD_NACHSEHEN_MS`), so switching back and forth costs nothing.
    Without a cheap check (an adapter without `kennung`, or Firestore refusing
    the field mask, then for the rest of that day) it stays at one full read
    a day.
  - If the progress changed since the last upload and today's upload on
    leaving has not arrived, the next start or return uploads it, exactly as
    leaving would (it then counts as that day's upload).
  - Right after the result screen of a lesson, review round, test, story or
    jump test the app also uploads once a day, while it is still in the
    foreground, so a second device knows about the learning day the same day.
  - At most two uploads per device and day (plus signing in and out), each
    only if something changed, and at most four upload attempts a day
    (`CLOUD_SCHREIBVERSUCHE`) even if none of them gets an answer; what is
    left over goes up with the first opening on the next day. Every upload
    still reads first and merges a foreign revision; signing out, packing
    (`gepackt1`) and devices with 1.3 work as before. Offline or signed out,
    nothing is shown.
  - Deleting the account waits for a sync that is still running instead of
    failing with "that did not work".
  - After review of the change: a single failed check (a 503 from Firestore
    or from the token service) no longer switches the cheap check off until
    the next start; only Firestore rejecting the field mask (HTTP 400) or two
    failures in a row do, and only for that day. Merging another device's
    progress while nothing of this device was waiting to go up no longer
    counts as a change, so it no longer uses up the day's upload. Before,
    an upload whose answer never came could be repeated on every start,
    return and result screen (15 uploads in one day in the review).
  - `tests_e2e/test_cloud_nachsehen.py`; the Firebase stand-in can now lose a
    write (`schreib_abbruch`) and fail a check or a token refresh once
    (`maske_fehler`, `token_fehler_folge`). The source keeps
    `CLOUD_AN = false`, so the web demo is unchanged.
- Top bar on the iPhone and in the browser (review of the App Store pictures,
  16.11.2026): the back button stands in the bar there (the iPhone has no back key;
  Android never shows it), and since the profile button was added, "← Learning path"
  or "← Stories" no longer fitted next to lives, coins and the round buttons, so the
  coins moved alone into a second row: in the level view at every iPhone width up to
  430 points, in a story still at 440 points in German, Swedish, Norwegian and Danish.
  When its label does not fit, the button now shows only the arrow, as a round 38 px
  button like shop, profile and settings; screen readers still hear the label
  (`aria-label`), and the tap area is 48 × 46. Where the label fits (wide screens,
  tablets, short words) nothing changes. The bar now stays in one row from 375 points
  up to 9,999 coins, from 390 points also with 99,999; below that the second row comes
  as before. Only the colours of the button fade now, so the bar is never measured
  with a half-changed button. `tests_e2e/test_kopfleiste.py`.
- Speaking tasks (feedback through the form, 16.11.2026: even a native speaker is not
  always recognized). On Android the app now listens only in Bosnian
  (bs-BA) and Croatian (hr-HR). Until now every "No match" moved the next tap one
  language further, so after two failed tries in one task it listened in Serbian
  (sr-RS), whose Cyrillic transcript always counted as wrong, and other errors ran
  silently through to the phone's own language within a single tap (offline that gave
  a German transcript instead of the offline message). Now "No match" and "No speech
  input" keep the language and show the message; only two of them in a row with
  bs-BA, as long as bs-BA has delivered nothing in this session, move the next tap to
  hr-HR (two "Network error" in a row while the phone reports a connection do the
  same). "Didn't understand" (where Android reports a missing language), "error from
  server", "Client side error" and "RecognitionService busy" first try the same
  language once more after 0.4 s, within the same tap and with "Listening…" still on
  the screen, at most once per language and tap. A second "busy" shows the message;
  after a second refusal of the other kinds the tap switches to hr-HR, so phones
  without Bosnian keep speaking. On a Samsung phone (17.11.2026) the recognizer
  sometimes refused a start at once with "Didn't understand" right after a start that
  had listened, and the start after that listened again; until then that single
  refusal showed "That did not work" without listening on about every second tap, or
  sent the whole session to hr-HR. Now the app tries once more within the same tap,
  and a language counts as missing for the session only when both starts were refused
  at once (within 1.5 s, before the microphone opened). "Network error" shows the
  offline message at once, also on the second try.
  The language that delivered a result is used first for the rest of the session, and
  hr-HR when bs-BA is missing; once bs-BA has delivered, it stays first even when hr-HR
  fills in for it in a single tap. If every language fails with language or
  service errors on two taps in a row, speaking tasks leave the lesson mix for this
  session only (not remembered like a refused microphone, the next start tries again);
  a refusal after which the second try listens does not count. Every start has a
  15-second limit (the Samsung phone once reported "No match" only after 11.5 s): a
  recognizer that never answers no longer leaves the task on "Listening…", and a late
  result of that start is discarded. The iPhone keeps its own path.
- Speaking: a Cyrillic transcript (*хвала*, *добар дан*, *два*) is written in Latin
  letters before it is compared, for what was heard and for the target; typing is
  unchanged. In the test corpus of 94,538 possible transcripts, Cyrillic rejections
  drop from 9,388 to 49 (the rest are Ekavian forms such as *млеко*).
- Speaking: plural entries such as *brat → braća* also count when only the plural is
  said, as long as it sounds exactly like the plural (*Pa braća* and *braća braća* are
  fine); a merely similar word (*brava* for *braća*, *doći* for *noći*) or a sentence
  with the plural in it does not count, and the singular alone still does not (all 26
  entries checked).
- Speaking: tapping the microphone right after "Vorsprechen" stops the recording
  first, so the recognizer no longer hears the speaker together with the learner; the
  task stays valid. In the browser, a recognition that ends without a result and
  without an error shows "That did not work" instead of leaving "Listening…" on the
  screen. `tests_e2e/test_sprechen.py`.
- Reading stories (review for 1.4, V1; 16.11.2026): "Vorlesen", its stop button and
  the speed bar appear only when the story has a recording. The Android shell has no
  computer voice, so the button stood under the B1 stories that had no audio yet and
  did nothing when tapped. Every story has its recording now; the check catches the
  next one that comes into the app before its audio, on the PC as well.
  `tests_e2e/test_vorlesen_nur_mit_ton.py`.
- Grammar exercises now speak the answer for 93 more answers (recorded on 15.11.2026,
  approved by the maintainer after listening on 15 and 16.11.2026). After a grammar
  exercise the app speaks the right answer when it is Bosnian, but 94 of the 175
  exercises had no recording and stayed silent on the phone, which has no computer
  voice. The recordings exist only in the store version; the web demo stays silent
  there. Fifteen of the answers are also words in the B1 stories, which now speak
  when tapped. The audio check now knows the answers of the grammar exercises, so
  the next one without a recording is reported before the build.
  `tests/test_grammatik_ton.py`, `tests_e2e/test_grammatik_ton.py`.
- Every word in the 20 new B1 reading stories can now be tapped and heard (823
  words recorded on 16.11.2026, approved by the maintainer after listening the same
  day). Tapping a word in a story speaks it when there is a recording, but the words
  that occur only in these stories had none and stayed silent on the phone, which has
  no computer voice. The recordings exist only in the store version; the web demo
  stays silent there. The lists of story words still waiting for audio are empty
  now, so the audio check reports the next word without a recording before the build.
  `tests/test_geschichtenwoerter_ton.py`, `tests_e2e/test_geschichtenwoerter_ton.py`.
- Typing (review for 1.4, 14.11.2026, V3): four correct answers no longer cost a
  heart. *Kad dolaziš?* and *Kad ćeš doći?* count next to *Kada …*, *Kada se ženiš?*
  next to *Kad se ženiš?* (as single words *kad* and *kada* already did), *Zdravo* in
  the gap "___, kako si?" (the word *Merhaba* already took it), *Uspio sam!* next to
  *Uspjela sam!* (the task names no gender) and *Šta se dogodilo?* next to *Šta se
  desilo?* (as for the verb). One `"auch"` each; IDs and recordings stay. No pair
  *kad*/*kada* for everywhere, because *kada* is also "bathtub".
  `tests/test_pruefbericht14_antworten.py`, `tests_e2e/test_pruefbericht14_antworten.py`.
- Typing *sa* (review for 1.4, 14.11.2026, V8; decided by the maintainer, F1): *sa
  bratom*, *sa djecom*, *sa tobom*, *sa nama*, *sa mlijekom*, *sa mojom ženom* and *Sa
  poštovanjem* now count next to the *s* form; the grammar of the level itself writes
  *sa bratom*. One `"auch"` each, IDs and recordings stay. No pair *s*/*sa* for
  everywhere, which would also allow *s mnom*. `tests/test_pruefbericht14_tippen.py`.
- Typing the other usual word (review for 1.4, 14.11.2026, V9; decided by the
  maintainer, F2 to F5): "sehr" (*jako*) and the gap "Kahva je ___ vruća." also take
  *vrlo* and *veoma*; *poslije* and *nakon* count for each other in "nach (zeitlich)",
  "nach (einem Ereignis)", "nach der Arbeit" and the gap "___ posla idem kući."; the gap
  "___ pada kiša, ostajem kod kuće." also takes *Kad* and *Kada*, and "Kada ___
  autobus?" also *kreće*. Only at these places, no pair for everywhere. In sentence
  building *vrlo*, *veoma*, *kad* and *kada* are no longer wrong tiles next to "Kahva je
  jako vruća." and "Ako pada kiša, ostajem kod kuće.". `tests/test_pruefbericht14_tippen.py`.
- Typing another usual wording (review for 1.4, 14.11.2026, B1; decided by the
  maintainer, F12): *Gdje živiš?*, *To je skupo*, *Tačno je*, *Treba mi voda*, *Treba
  mi potvrda*, *Fališ mi*, *Kako ti je ime?*, *Ne brini se*, *Ja ću raditi* and *očev
  auto* now count next to the phrase the app shows. One `"auch"` each, IDs and
  recordings stay. The gap "___ mi." (*Nedostaješ*) follows the word and takes *Fališ*
  too. `tests/test_pruefbericht14_tippen.py`, `tests_e2e/test_pruefbericht14_antworten.py`.
- Typing another word order (review for 1.4, 14.11.2026, B2; decided by the
  maintainer, F13): *Kiša pada*, *Snijeg pada*, *Voda curi*, *Meni je svejedno* and
  *Meni je dosadno* now count next to *Pada kiša* and the others, as sentence
  building already allowed. `tests/test_pruefbericht14_tippen.py`.
- Typing a word the app itself lists with the same meaning (review for 1.4,
  14.11.2026, B3; decided by the maintainer, F14): "sagen" (*reći*) also takes
  *kazati*, *plašiti se* takes *bojati se*, *ukoliko* *ako*, *poći* *krenuti*, *žena* and
  *muž* take *supruga* and *suprug*, *zastoj* *gužva*, *uskoro* *skoro*, *ovdje* *tu*,
  *prije* ("früher") *nekad* and *nekada*, *budući da* and *nakon što* *pošto*,
  *pripremiti* *spremiti*, *spojiti* *povezati*, *moderan* *savremen* (all three forms),
  *pravac* *smjer* and *nedostajati* *faliti*. Only in this direction; the other word
  does not take the first. `tests/test_pruefbericht14_tippen.py`.
- Typing *Dobrodošli* as one word (review for 1.4, 14.11.2026, B4; decided by the
  maintainer, F15) now counts for "Willkommen" next to *Dobro došli*; until then it
  was "Almost right!" and then cost a heart. `tests/test_pruefbericht14_tippen.py`.
- Gap sentences (review for 1.4, 14.11.2026, S1; decided by the maintainer, F18):
  "Šta si po ___?" also takes *struci*, "Možemo li platiti ___?" *posebno*, "Moram sipati
  ___." *benzin*, "Ovo je jako ___." *fino* and "Poslije posla ___ večeru." *spremam* and
  *pravim*. *Ajde* without h in "___, idemo!" stays wrong ("no longer Bosnian").
  `tests/test_pruefbericht14_tippen.py`.
- *Ćao* is also "Hallo" (review for 1.4, 14.11.2026, B5; decided by the maintainer,
  F16). Typing it for "Hallo" (*Merhaba*) and in the gap sentence "___, kako si?" now
  counts; *Merhaba* stays what is shown and spoken. In sentence building "Merhaba, kako
  si?" *ćao* is no longer a wrong tile (`"ohne"`), and in multiple choice it no longer
  stands as a wrong button next to "Hallo". *Zdravo* ("Hallo (neutral, überall)")
  takes it when typing too; both words hold it out of multiple choice through their
  `"auch"`, so no pair in `NIE_NEBENEINANDER` is needed. *Ćao* itself ("Tschüss")
  takes neither. `tests/test_pruefbericht14_tippen.py`, `tests_e2e/test_antworten.py`,
  `tests_e2e/test_pruefbericht14_antworten.py`.
- *Gdje* for "wohin" (review for 1.4, 14.11.2026, V11; decided by the maintainer, F7
  a: colloquially it also means "where to"; table 2c, row 30): "Wohin gehst du?"
  (*Kuda ideš?*) and the gap "___ ideš?" now also take *Gdje*; *Kuda* stays what is
  shown and spoken. In the grammar lesson "Asking questions" *Gdje* is no longer the
  wrong button next to *Kuda* (now *Kada*), and the tip says "in speech often also
  Gdje", in all eight languages. The story *b1_voz* keeps "Gdje putujete, djeco?".
  Since the third round (14.11.2026 evening, the maintainer: "gdje also works on its
  own") "Wohin?" (*Kuda?*) on its own takes *Gdje?* as well, and "Kuda idete na
  ljetovanje?" takes "Gdje idete na ljetovanje?" (too long to be typed today). "Wo?"
  (*Gdje?*) still does not take *Kuda*; *Kuda?* and *Gdje?* no longer stand next to
  each other in multiple choice.
  `tests/test_pruefbericht14_tippen.py`, `tests_e2e/test_pruefbericht14_antworten.py`.
- "Minze" (review for 1.4, 14.11.2026, B6; decided by the maintainer, F17 b) is now
  *nana / metvica* like *kahva / kafa* instead of *nana (auch: metvica)*, which showed
  the German word "auch" on the Bosnian button in every language. Both forms count
  when typing and speaking. The ID changes from `minze:nana (auch: metvica)` to
  `minze:nana / metvica`; `UMBENANNT` moves progress, review box and stars along. A
  new recording by Emir says both forms, "nana, metvica." like *kahva / kafa* (app
  only, `ton_nur_emir.json`, w8955, 14.11.2026). Until then only the first form *nana*
  played, the same recording as "Oma"; the web demo still does, and `NUR_ERSTE_FORM`
  in `ton_pruefen.py` is empty again.
  `tests/test_pruefbericht14_antworten.py`, `tests/test_paket1020_ton.py`,
  `tests_e2e/test_pruefbericht14_antworten.py`.
- "Kollegin" (review for 1.4, 14.11.2026, S2; decided by the maintainer, F19) is
  *kolegica*, not *koleginica*: the word, the gap "Ovo je moja ___." and the sentence
  to build "Ovo je moja kolegica.". The ID changes from `kollegin:koleginica` to
  `kollegin:kolegica`; `UMBENANNT` and `SAETZE_UMBENANNT` move progress, review box
  and stars along. New recordings of the word and the sentence by Emir (app only,
  `ton_nur_emir.json`, w8953 and w8954); `web/audio` keeps the old ones, which no
  longer play. The reordered sentences "Plava je voda u jezeru" and "Pet godina ima
  moja sestra" stay wrong. `tests/test_pruefbericht14_antworten.py`,
  `tests/test_paket1020_ton.py`, `tests_e2e/test_pruefbericht14_antworten.py`.
- Typing the second forms of table 2c (review for 1.4, 14.11.2026, V10; decided by
  the maintainer, F6: Croatian and the others too, "they are just not visible"):
  writing tasks and gap sentences now also take *kruh* for *hljeb*, *juha* for *supa*,
  *plaća* for *plata*, *juče* for *jučer*, *hefta* for *sedmica*, *spanać* for *špinat*,
  *stanarina* and *najamnina* for *kirija*, *hladnjak* for *frižider*, *kola* for
  *auto*, *pare* for *novac*, *meni* for *jelovnik*, *Oprosti* for *Izvini*, *je li* for
  *da li*, *Puno hvala*, *Hvala lijepa* and *Hvala mnogo* for *Hvala puno*, *Do viđenja*,
  *Dobra večer*, *musafir* for *gost* and the rest of the table, row by row in
  `varianten.py`. Shown, spoken and taught is still only the app's own word. Only in
  that direction: "mir" (*meni / mi*) never takes *jelovnik*, *nekad* not *ponekad*.
  Where gender or number differ (*šerpa*, *kola*, *pare*, *kuče*), only where the word
  stands alone; where the other form also means something else (*meni*, *kola*,
  *pare*, *sahat*, *tikva*, *šipak*, *ujesti*, *promet*), only at that one word.
  *prodavnica* and *radnja*, *dvorište* and *avlija* take each other and, like
  *ponekad* and *nekad*, no longer stand next to each other in multiple choice. A
  form may now have several second forms (*kafena*: *smeđa*, *kahvena*, *braon*). Row
  30 (*Gdje* for "wohin") belongs to F7; *tisuća* still counts as 1000 (row 38).
  `tests/test_varianten.py`, `tests_e2e/test_varianten.py`.
- Typing *Oprostite* (third round, 14.11.2026 evening; decided by the maintainer):
  "Entschuldigung (Sie)" (*Izvinite*) and the gap "___, molim Vas." now also take
  *Oprostite*, like *Oprosti* for *Izvini* (table 2c, row 29). Only the formal form
  was asked; "Entschuldigung (du)" and "Verzeih mir" do not take it.
  `tests/test_varianten.py`, `tests_e2e/test_varianten.py`.
- Typing *nekada* for "manchmal" (third round, 14.11.2026 evening; decided by the
  maintainer): *ponekad* now also takes the long form *nekada* next to *nekad* (table
  2c, row 20). Still only in that direction.
  `tests/test_varianten.py`, `tests_e2e/test_varianten.py`.
- Typing the second form in whole phrases (third round, 14.11.2026 evening; decided
  by the maintainer): "Imam kola", "u kolima", "Nemam para", "na pazaru", "na
  sokaku", the gap "Supa je u ___." with *šerpi* and "On ima kuče" now count next to
  *Imam auto*, *u autu*, *Nemam novca*, *na pijaci*, *na ulici*, *loncu* and *On ima
  psa*. Only at these seven places and only these forms; *autom*, *Putujemo ___.*,
  *uplatiti novac*, *Tražimo ulicu*, *Čuvaj se psa!* and the others stay as they were.
  "Koliko je sahat?" and "Moja je ovo kolegica." stay wrong (the maintainer: no).
  `tests/test_varianten.py`, `tests_e2e/test_varianten.py`.
- Typing the second form at nine more places (questions of 15.11.2026, 9a to 9i;
  decided by the maintainer, forms confirmed one by one): *kolima* for *autom* and in
  the gap "Putujemo ___.", "kola oca", "podići pare", "uplatiti pare", "Tražimo
  sokak", "Bojim se kučadi", "Čuvaj se kučeta!" and "Kuče me je ujelo" now count next
  to *auto oca*, *podići novac*, *uplatiti novac*, *Tražimo ulicu*, *Bojim se pasa*,
  *Čuvaj se psa!* and *Pas me je ujeo*. Only there and only these forms; "očev kola",
  "Bojim se kučeta", "Kuče me je ujeo" and the like stay wrong. Nothing changes in
  sentence building. `tests/test_varianten.py`, `tests_e2e/test_varianten.py`.
- Typing at two of those places again (questions of 16.11.2026, 8a and 8b; decided by
  the maintainer): for "das Auto des Vaters", "očeva kola" now counts as well, next to
  *auto oca*, *očev auto* and *kola oca*; "očev kola" stays wrong. For "Der Hund hat
  mich gebissen" only *Pas me je ujeo* and *Ujeo me je pas* count ("only pas, but
  both"): *Ujeo me je pas* is new when typing (one `"auch"`, as in sentence building;
  ID and recording stay), and "Kuče me je ujelo", allowed on 15.11.2026, is wrong
  again. The other forms with *kuče* ("On ima kuče", "Bojim se kučadi", "Čuvaj se
  kučeta!") stay. `tests/test_varianten.py`, `tests_e2e/test_varianten.py`.
- Multiple choice (review for 1.4, 14.11.2026, V4): a wrong button that was in fact
  right no longer costs a heart. *Molim* ("Please / you're welcome") stood next to
  "You're welcome" (*Nema na čemu*) already in level 1, in all eight languages, and
  *dići* / *dizati*, the short forms of *podići* / *podizati*, next to them. The five
  pairs are in `NIE_NEBENEINANDER`; typing does not change.
- Multiple choice (review for 1.4, 14.11.2026, B8): *zajam* and *pozajmica* (both
  "loan") and *jaran* and *drug / drugarica* (both "buddy") no longer stand next to
  each other as right and wrong answer (`NIE_NEBENEINANDER`).
- *Alejkumu selam* (review for 1.4, 14.11.2026, B9) means "Reply to Selam alejkum"
  instead of "(Reply to this)", in all eight languages. Since the words were sorted
  alphabetically it stood before *Selam alejkum*, so "this" pointed nowhere, and as
  a writing task it could not be solved. The ID changes from
  `(antwort darauf):Alejkumu selam` to `antwort auf selam alejkum:Alejkumu selam`;
  `UMBENANNT` moves progress, review box and stars along. The recording stays.
- Multiple choice (review for 1.4, 14.11.2026, V5): when only one of two words in a
  level had a note in brackets, the question without one fit both buttons, e.g.
  English "How are you?" (*Kako si?*) next to "How are you? (formal)" (*Kako ste?*),
  in 185 of 400 draws. The other side now has a note too, 17 pairs in seven
  languages: en "How are you? (informal)", "to you (singular)", "you will
  (singular)"; tr "üstünde (yukarıda)", "zorundayım", "satıcı (erkek)"; sv/nb "barn
  (ett)"; da "far (formelt)"; nl "of (keuze)", "voor (ten behoeve van)"; nb/da "så (i
  tid)" (not "deretter"/"derefter", that is *zatim* in the same level); fr "Salut (en
  arrivant)", "Bonjour (la journée)", "Où (sans mouvement) ?". Only
  `uebersetzungen.py`, no ID changes; *za* and *onda* only as words (`"woerter"`), the
  story dictionary keeps "voor" and "så". `tests_e2e/test_antworten.py` now strips
  the note at the end before comparing.
- English gap sentences (review for 1.4, 14.11.2026, B7): seven gaps take only the
  informal form (*si*, *te*, *Nedostaješ*, *radiš*, *imaš*, *Imaš*, *Možeš*), but
  "you" also fits the formal or plural one. Their English texts now say
  "(informal)", like "When will you come? (singular, informal)" already did; the
  word and the sentence-building item with the same text get it too. The other
  languages tell *du* and *Sie* apart on their own.
- Reading stories (review for 1.4, 14.11.2026, V2): the bubble with the meaning
  of a tapped word stood after the whole text, and the page did not scroll. Who
  tapped a word near the top only saw the yellow mark, in all 20 B1 stories at
  360 and 412 px and in *intervju* at 360 px (word at 463 px, bubble at 1544 px).
  The bubble now sticks to the bottom of the screen (`position: sticky` inside
  the story card, above the update bar when it shows); its place under the text
  stays, so the text does not jump. A word tapped right above the bottom edge
  is scrolled up just enough to stay visible, and reading along scrolls before
  the current word goes behind the bubble.
  `tests_e2e/test_pruefbericht14_oberflaeche.py`.
- Answer buttons (review for 1.4, 14.11.2026, B13): answers over 14 characters
  are set smaller and without serifs. This was decided per button, so when only
  the right answer was long it stood out as the only different one ("ein alter
  Walnussbaum" in *Ljeto kod nane na selu*), and the other way round: 31 B1
  questions and 38 of the older stories across all languages. `renderChoice()`
  now sets all buttons of a task the same, small as soon as one is long, in every
  language, story, lesson, test and grammar exercise.
- Notifications after "Delete account" (review for 1.4, 14.11.2026, V6): deleting
  the account did not cancel the scheduled notifications, and the next start
  planned again on the empty progress: seven evening messages and "Ima li te?
  Deine 200 Wörter sind alle noch da." Now deleting cancels everything in the
  app's range (IDs 100 to 299), switches reminder, streak and hearts
  notifications off and plans again (`benAllesAus()`), so nothing comes. Signing
  out keeps the reminders on purpose. The return message after 14 days is only
  planned when there is a learning day; without one there is nothing to return
  to. `tests_e2e/test_anmeldung.py`, `tests_e2e/test_benachrichtigungen.py`.
- Heart from a video (review for 1.4, 14.11.2026, B15): watching a video raised the
  number of hearts but not their time stamp, so the next sync with a second device
  kept the smaller number at equal time and the heart was gone (phone and tablet
  with 0 hearts, video on the phone: 0 again after the sync). The video now sets
  the time like a coin purchase (`zeitNachKauf()`, fixed for purchases on
  07.11.2026): one millisecond later below the maximum, so it costs no waiting
  time. `tests_e2e/test_cloud.py`.
- Dictionary of the reading stories (review for 1.4, 14.11.2026, B10): tapping a
  word sometimes showed the wrong meaning. *ti* now says "du / dir" (in the B1
  stories it is always "to you"), *kad* "als / wenn / wann" ("Babo, kad idemo
  opet?"), *vam* "Ihnen / euch" (four places speak to several people). *je* also
  means "sie (Akk.)" in *Razgovor za posao*, *Ljeto kod nane na selu*, *Voz
  Sarajevo–Mostar* and *Stari zanat na Baščaršiji* ("Direktor je pita"), as the
  story's own entry like *smije*; elsewhere it stays "ist". Eight words took the
  meaning of the vocabulary entry with all genders ("zufrieden (m/w)") or the wrong
  one (*važna*: "wichtig (der wichtige)"); they now have their own text with the
  form in the story (*zadovoljan*, *zdrav*, *tužan*, *vaš* masculine, *važna*,
  *njena*, *doktorica* feminine, *svoja* plural). Only the dictionary changed, the
  vocabulary keeps its `de` and so its ID; the story texts (the audio keys) stay.
  New texts in all eight languages (not by native speakers).
  `tests/test_pruefbericht14_geschichten.py`, `tests_e2e/test_pruefbericht14_geschichten.py`.
- "Goes with level" of the reading stories (review for 1.4, 14.11.2026, B12): seven
  B1 stories pointed to a B2 level that B1 learners usually have not opened yet
  (*Izdajem stan* to "Wohnen und Miete"). They now point to a level up to B1 with
  the same topic: *Izdajem stan* → "Wohnung & Hauskauf", *Voz Sarajevo–Mostar* and
  *Dijaspora prvi put u Sarajevu* → "Reisen und Urlaub", *Jahorina* → "Sport und
  Spiel", *Komšiluk bez struje* and *Kahva kod komšinice* → "Miteinander umgehen",
  *Ljeto kod nane na selu* → "Familie". Unlocking does not depend on it, the text
  and audio stay. A test keeps every story at A1 to B1.
  `tests/test_pruefbericht14_geschichten.py`, `tests_e2e/test_pruefbericht14_geschichten.py`.
- Story titles in the list (review for 1.4, 14.11.2026, B14; decided by the
  maintainer, E3 option a): the title was shortened so that its level label could
  stay beside it, in French at 360 px for 14 of 32 stories ("Na op…", "Razgo…").
  The title is now always shown in full and wraps like text if needed (at most
  two lines at normal font size); the label stands after its last word when it
  fits there and otherwise moves to the line below. Where everything fits in one
  line it looks as before. A label wider than the whole line ("Langue
  administrative" next to "À faire maintenant") wraps inside itself instead of
  being cut. `tests_e2e/test_pruefbericht14_oberflaeche.py` (all eight languages,
  360 and 412 px, every story in every state).
- *Komšiluk bez struje* (review for 1.4, 14.11.2026, V13 a; decided by the
  maintainer, F9 a): Hasan's gas stove is now *plinski šporet* instead of *plinski
  štednjak*. Everywhere else the app calls the stove *šporet*, and *štednjak* is
  listed as Croatian. The story dictionary has *šporet* "Herd" in place of
  *štednjak*; the translation stays "Gasherd". The story had no audio yet.
  `tests/test_pruefbericht14_geschichten.py`, `tests_e2e/test_pruefbericht14_geschichten.py`.
- *Pismo nani* (review for 1.4, 14.11.2026, S3; decided by the maintainer, F20):
  Amina hopes her nana will make a pita, *napraviti pitu*, no longer *skuhati
  pitu* ("one says napraviti pitu, not skuhati"). The German translation now says
  "eine Pita machst" like the other seven languages; *skuhati* left the story
  dictionary, *napraviti* was already there. The old recording (g09) belonged to
  the old text, so the story waited for the next Vesna round with the B1 stories
  (`tests/offen_b1_teil2.py`). Vesna read it again on 16.11.2026, under the same
  number g09. `tests/test_pruefbericht14_geschichten.py`.
- *Pismo nani* (decided by the maintainer on 16.11.2026): "Kolege su ljubazni"
  instead of "ljubazne", as in *Prvi dan na poslu* ("Kolege su bili ljubazni").
  Vesna read the letter once more the same evening, still under g09; the
  translations already said "friendly" for both. `tests/test_pruefbericht14_geschichten.py`.
- Polite *Vi* in the reading stories (review for 1.4, S7; decided by the
  maintainer on 15.11.2026: "mach doch alles groß", replacing the rule of
  14.11.2026 that kept it lower case in conversations): *Vi, Vas, Vam, Vaš* are
  capitalised whenever one person is addressed politely, in conversations as well
  as in writing - *Na općini* ("Hvala Vam na pomoći"), *Komšiluk bez struje*,
  *Prvi dan na poslu* ("Prvo ću Vam pokazati Vašu kancelariju"), the phone call in
  *Izdajem stan*, *Kod doktora* and *Stari zanat na Baščaršiji*; *Izgubljeni
  telefon* already had "molim Vas". Lower case stays where several people are
  meant (the train, the rafting group, the e-mail to the cousin's family). The
  grammar hint "Höflich = Vi → ste." follows suit in all languages; vocabulary,
  sentences and the dental section were capitalised already. The audio keys are
  lower case, so nothing needs new audio, and the word timings of *Na općini* (g10)
  match its text again. `tests/test_pruefbericht14_geschichten.py`,
  `tests/test_wortzeiten.py`.
- Commas before *jer* and *ako* (review for 1.4, 14.11.2026, B11; decided by the
  maintainer, F11 a): the grammar lesson teaches no comma before *jer*, *da* and
  *ako* when the clause follows the main clause, yet seven B1 sentences had one
  ("Najviše sam voljela subotu, jer je nana tada pravila pitu."). The comma is gone
  in *Ljeto kod nane na selu*, *Dijaspora prvi put u Sarajevu*, *Jahorina*, *Stari
  zanat na Baščaršiji*, *Zmaj uči bosanski*, *Izdajem stan* ("Može sutra u šest ako
  vam odgovara.") and *Mejl rođaku*. Only punctuation changed; none of the seven had
  audio yet. `tests/test_pruefbericht14_geschichten.py`.
- A new B1 story instead of *Selidba* (review for 1.4, 14.11.2026; decided by the
  maintainer, F10): *Selidba* told the same tale as *Izdajem stan*, a young woman
  moving for work. In its place, under the same ID so reading progress stays, comes
  *Dedo i nana se sele*: Grandpa and Grandma move from their village below Vlašić
  into a small flat in Travnik, and Grandpa, who wanted only his armchair and his
  radio, secretly brings a young plum tree in a bucket. Translation and three
  questions in all eight languages (not by native speakers); the right answer is
  nowhere much longer than the wrong ones. Every word is tappable: 44 new glossary
  forms, *radio* as the device in the story's own entries, and the 31 forms only the
  old story used are gone with their translations (1,515 entries). Vesna read it
  on 16.11.2026 (g25) with the other B1 stories.
  `tests/test_pruefbericht14_geschichten.py`.
- B1 reading stories, the maintainer's answers to the open A/B passages
  (15.11.2026): where he chose the other wording, the story now has exactly
  that, with translation, questions and story dictionary in all eight languages
  (not by native speakers); where he kept the text, nothing changed. *Dijaspora
  prvi put u Sarajevu*: Tarik orders *deset ćevapa* instead of a *desetka*.
  *Vrijeme za vikend*: the radio greets *dragi slušaoci* instead of *poštovani*,
  and the family can *roštiljati* instead of *napraviti roštilj*. *Jahorina*:
  they rent *skijaške cipele* instead of *pancerice*. *Nanina pita*: Grandma
  rolls the dough out with a rolling pin (*razvijala ga oklagijom*) instead of
  stretching it by hand, the filling is *nadjev* instead of *fil*, and the dough
  *trebalo je da odmori* instead of *moralo je odmarati*. *Komšiluk bez struje*
  opens with *Bilo je hladno januarsko veče* (neuter *veče*) instead of *Bila je
  hladna januarska večer*. *Svadba i kolo*: the kolo is danced with *plesati*
  in all four places (*Plesali smo kolo*, *plesala*, *plesati*, *Plesali smo i
  pjevali*), no longer *igrati*. *Prvi dan na poslu*: Haris finished the
  *elektrotehnički fakultet*, *Kolege su bili ljubazni* (the colleagues include
  men like Nedžad) and coffee is *obavezna*, a must, rather than *svetinja*.
  *Izdajem stan*: Selma sleeps *na madracu* instead of *na dušeku*. *Kod
  doktora*: the doctor says *otvorit ću Vam bolovanje na pet dana*, the
  pharmacist *Uzimajte* instead of *Pijte*, and Amar is *ponovo* healthy
  instead of *opet*. *Rođendansko iznenađenje*: *kod tvojih roditelja* instead
  of *kod tvojih*, and Haris blows out *sve svijeće u jednom dahu* instead of
  *ih … odjednom*. *Utakmica*: Kenan hugs *oca*, his father, instead of
  *babu*. *Kahva kod komšinice*: the džezva goes back on the fire *da se digne
  kajmak*, so that the foam rises. *Mejl rođaku*: the subject line starts with
  *Naslov* instead of *Predmet*; the translation keeps "Betreff". *Zmaj uči
  bosanski*: the ćevapi are *izgorjeli* (burnt) instead of *zagorjeli*, and the
  joke at dinner is the maintainer's own version: Zmaj says *Ne, hvala*, Nana
  still serves more sarma, "Kod nane se ne kaže ne." ("At Grandma's you don't
  say no."); the second question now asks why Zmaj still gets more sarma. The
  story dictionary has 1,520 entries. *Izgubljeni telefon* now comes after *Kod
  doktora* and *Dedo i nana se sele*, as in the maintainer's list of topics; it
  keeps its ID, and with it the reading progress.
  None of these stories had audio yet; they wait for the next Vesna round.
  `tests/test_lesetexte_ab.py`, `tests_e2e/test_lesetexte_ab.py`.
- *Svoj* (review for 1.4, 14.11.2026, S6): the grammar lesson on cases said it
  means "mein eigener" and the story dictionary "eigener (mein, dein, sein)",
  yet in *Voz Sarajevo–Mostar* a woman gives "svoj broj", her own number. Both
  now say "der eigene (mein, dein, sein, ihr …)", used when the owner is the
  subject, in all eight languages. The vocabulary entry keeps its `de` and so its
  ID. `tests/test_pruefbericht14_grammatik.py`.
- Future tense lesson (review for 1.4, 14.11.2026, S8): the table cell "ću +
  Infinitiv" was listed as Bosnian and stayed German in every language. It is now
  translated ("ću + infinitive", "ću + mastar", "ću + infinitif" …); the Bosnian
  forms and examples stay. `tests/test_pruefbericht14_grammatik.py`.
- Vocative rule (third round, 14.11.2026 evening; decided by the maintainer): the
  lesson "Cases 4: Instrumental & Vocative" said masculine words add -u only "after
  j, č, š, ž". It now names all soft endings, "after ć, č, j, lj, nj, š, ž, đ, dž",
  with *mladiću!* next to *prijatelju!*, as in the clip *41 Zmajevi*, in all eight
  languages. The app computes no vocative forms itself; the exercise stays.
  `tests/test_pruefbericht14_grammatik.py`.
- Prepositions with the instrumental (questions of 15.11.2026, 10; decided by the
  maintainer): the table in the lesson "Prepositions" listed only "s/sa, pod, pred, za
  (behind)". It now reads "s/sa, pod, nad, pred, za (behind), među" (*nad* "above",
  *među* "between"), in all eight languages; the example "s bratom, pod stolom" stays.
  `tests/test_pruefbericht14_grammatik.py`.
- Prepositions with the instrumental (questions of 16.11.2026, 7; decided by the
  maintainer): the row starts with "s/sa" in all eight languages (the seven
  translations had only "sa"), and *nad* now carries its meaning: "nad (über)" in
  German, elsewhere the word for "above" (*above*, *üstünde*, *över*, *boven*,
  *over*, *au-dessus de*), so that it is not mixed up with "o (about)" one row
  higher. `tests/test_pruefbericht14_grammatik.py`.
- *Kusur* in the gap sentence (review for 1.4, 14.11.2026, S11): "Gdje je moj ___?"
  said "Wo ist mein Wechselgeld?", the sentence-building task "Wo ist mein
  Rückgeld?", and the maintainer's corrections take *Rückgeld*. Both say
  *Rückgeld* now; the other languages already matched. Only the German shown
  changed, the word keeps its ID. `tests/test_pruefbericht14_antworten.py`.
- "Weiter zu B1 →" on the test result (review for 1.4, 14.11.2026, S16): at 360 px
  the arrow stood alone on the second line, in Turkish on a third. A no-break
  space before the arrow keeps it with the word before, in "Weiter zu Level 5 →"
  too, in all eight languages. `tests/test_pruefbericht14_oberflaeche.py`,
  `tests_e2e/test_pruefbericht14_kleinfehler.py`.
- Without hearts (review for 1.4, 14.11.2026, S17) the note "Keine Leben mehr ·
  nächstes in …" stays below the heart pill, and in Danish and Dutch at 360 px it
  covered the top 11 px of the streak number. With 0 hearts the row with streak
  and dragon on the start page now moves below the note (17 px, 20 px when the
  coins have a line of their own); with hearts nothing moves.
  `tests_e2e/test_pruefbericht14_kleinfehler.py`.
- Result screens (review for 1.4, 14.11.2026, S18) no longer show "✕ Lektion
  abbrechen" or "✕ Test abbrechen" below the result: there was nothing left to
  abort, the screen has its own buttons. The same after a review round and on the
  screen without hearts, as after the skip-ahead test; the button is back when the
  next lesson, round or test starts, and the phone's back key leaves as before.
  `tests_e2e/test_pruefbericht14_kleinfehler.py`.
- The number on badges not yet earned (review for 1.4, 14.11.2026, S19) was grey on
  a grey pill, 4.27 to 4.32 : 1, below the 4.5 : 1 that small text needs. It is now
  in the text colour (at least 5.4 : 1 on all nine section colours, light and
  dark). axe now also checks the profile and the achievement wall.
  `tests_e2e/test_pruefbericht14_kleinfehler.py`, `tests_e2e/test_barrierefreiheit.py`.
- "Zmaj bewerten" on the rating card (review for 1.4, 14.11.2026, S21) opens the
  Play Store directly instead of Google's in-app review window
  (`BEWERTUNG_IM_APP = false`): Google advises against starting that window from a
  button, because its quota may keep it from showing at all.
  `tests/test_pruefbericht14_oberflaeche.py`, `tests_e2e/test_pruefbericht14_kleinfehler.py`.
- A lighter answer button (reported by the maintainer on the iPhone, 15.11.2026):
  sometimes the bottom right one of the four answers had the light background of a
  right answer and a blue border, and looked like the solution. On a phone `:hover`
  stays where the finger was, and WebKit hands it to whatever is drawn there next:
  "Weiter" below a new word lies over the bottom right answer of the question that
  follows. On Android a tile that slid under the finger in sentence building lit up
  the same way, and a wrong answer kept the light background. Every hover highlight
  now applies only with a mouse (`@media (hover:hover) and (pointer:fine)`), and an
  answered button no longer lights up under the mouse either. The tab picker in the
  shop and the language picker show focus only via `:focus-visible`, so the keyboard
  focus ring stays and a tap no longer leaves a blue border. The colours for right
  and wrong are unchanged. `tests/test_heller_knopf.py`, `tests_e2e/test_heller_knopf.py`
  (real taps with touch emulation in Chromium and, where Playwright has it, WebKit).
- Typing the other usual word (12.11.2026): writing tasks and gap sentences now also
  accept the common other word for the same thing, in the same form: *boca* for
  *flaša*, *Pijem kafu* for *Pijem kahvu*, *susjed* for *komšija*, *sad* for *sada*,
  *puno* for *mnogo*. Until then "Voda je u ___." took only *flaši*, and *boci* cost a
  heart. Only pairs that are clearly the same are listed, every form written out in
  `varianten.py`; some count only where they mean the same (*zemlja* only in
  "Švicarska je mala ___."). In sentence building the other word is no longer a
  wrong tile (*puno* next to "Ima mnogo djece"), and in multiple choice it is never
  a wrong button. Numbers from 21 to 99 also count with *i*: *dvadeset i jedan*,
  typed and spoken. `tests/test_varianten.py`, `tests_e2e/test_varianten.py`.
- The yellow marks above an exercise ("Review: Weather & nature", "Try again",
  "New word") no longer overlap (reported with a screenshot from a 360-point-wide
  phone on 11.11.2026). When they did not fit side by side, the second one wrapped
  directly onto the first without any gap. Wrapped marks now stand 6 px apart and
  each line is centred; a mark whose level name needs two or three lines becomes a
  rounded box instead of an oval. With one line of marks everything stays where it
  was. The hidden instruction text in that line still took about 11 px of width
  through letter spacing and pushed the marks off-centre; it no longer does.
  `tests_e2e/test_marken.py` (longest level name in all 8 languages, 360 and 320
  points wide, normal and large system font).
- Typing without diacritics (checked 12.11.2026, writing task and gap sentence in
  every mode): a number word without its marks (*sest* for *šest*, *cetiri* for
  *četiri*) now counts like any other word, right with "Correct! With the special
  letters: šest" instead of a plain "Correct!". Digits together with missing marks
  (*5 brace* for *pet braće*) count as right instead of costing a heart. When the
  typed answer is a further accepted one (*cao* for *Doviđenja*, which also takes
  *Ćao*), the message shows that answer's spelling, not the first one's. A space
  after a final "!" or "." no longer stops the "Almost right!" hint, and a mark
  typed as a separate combining character counts as typed correctly.
  `tests/test_haekchen.py`, `tests_e2e/test_haekchen.py`.
- Privacy policy, all 8 languages, web demo included: it said "nothing more than a yes or a no"
  is held about the subscription, but after a purchase the app also keeps Google's purchase
  identifier, the plan and the end of the free week. The subscription paragraph now says so
  and why; section 2 only points to it, so the iOS text stays right. The list of what is in
  the backup now names everything `standAlsObjekt()` writes, and a test compares the two.
- Withdrawal: the email contained the instructions from the dialog. It is now the declaration
  itself with lines for name and order number or account address, as § 356a(2) BGB lists them.
  The button no longer disappears when Google returns no products.
- README and `AGENTS.md`: about 2,900 words and phrases and about 1,500 example sentences
  instead of "4,421 words". The store text and website changes are listed outside the repo.
- Answer options: a meaning that is also part of the wrong button no longer stands
  next to the question ("ziehen" with *povlačiti* "ziehen / zurückziehen", "also" with
  *pa* "und dann / also"), in any language. Tapping it was right and cost a life.
  `NIE_NEBENEINANDER` gets nine pairs; typing does not change. Each meaning shows up
  only once now, and wrong answers come from the same kind first (word with words,
  sentence with sentences), so sentences no longer give away a word question. Lessons
  and level tests get a little harder.
- Signing in on a new device no longer costs a streak protection: on a device's first
  sync the account's value counts, not the fresh default of the new app, which also
  reached the old device. A placement with a starting level now beats one without,
  whatever the date, so "No, I'm starting over" on a new device no longer removes the
  starting level everywhere. `tests_e2e/test_cloud.py` plays both directions with two
  devices.
- A streak protection bought in the shop no longer disappears when a second device
  syncs: the older state won and the protection was gone on every device, the 300
  coins too. A purchase now moves `zeit` forward, by the time of purchase on a full
  stock, by one millisecond otherwise, so the 10-day timer keeps running. Devices on
  1.2 read it as a normal time; a purchase made on 1.2 itself can still get lost.
- A heart bought in the shop had the same gap and now survives a sync the same way,
  the 100 coins count once. Hearts keep refilling on time. Cosmetics never had it.
- Speaking: one word no longer passes for a whole sentence ("mogu" for *Mogu li platiti
  karticom?*). After "no match" or silence the microphone stops instead of silently
  listening again in the next language; the next tap takes the next language, so
  devices without Bosnian still reach Croatian. Not yet checked on a phone.
- Typing without a comma or hyphen (*Racun molim*, *sogan dolma*, *sogandolma*) now
  counts like a missing diacritic instead of costing a life on the second try.
- "Next" after a passed level test leads to the next level not yet passed, not into one
  already passed (after level 102 to level 130, not 103). If everything behind it is
  passed, it goes one level on as before. The same inside the dentist section.
- Back from a level, also after a lesson or a test, lands where you were on the learning
  path instead of at the top. Coming from anywhere else it still opens at the top.
- Shop: a double tap buys once (a heart cost 200 instead of 100 coins) and no longer takes
  off what it just bought.
- Word list on a level page: the speaker and the check mark have a fixed place and are no
  longer cut off, and long entries get two lines. In the dentist section 53 of 111 rows
  are still too long for two lines at 360 points.
- Buying the full version on small phones: the buy button, Cancel and the price of the
  chosen plan are visible without scrolling. The dragon shrinks or goes only as far as
  needed for the language and system font size. Where everything fits, nothing changes.
- Dark mode: the contact link in the legal notice used the browser's blue (1.03:1 to
  1.38:1) and is now readable in all nine section colours.
- Start: the full intro plays only on the first start of the day. Later starts skip the
  pause after the motion and are 1.5 s shorter (4.6 s to 3.1 s, measured on a PC).
- Speed: the speed set under a story now applies only while a story is read
  aloud. It used to slow down every recording in the app, including all lessons,
  and took words off the fast sound path, although it can only be changed in the
  stories. Words, sentences and listening tasks always play at normal speed, and
  so does a word tapped in a story. A saved speed stays valid.
- Sound: the app builds its one audio context in one place now, with
  `latencyHint: 'playback'` and without the option only if a device rejects
  it. On a Galaxy S21 (Android 15, WebView 156) the default short buffer stayed
  silent on 5.11.2026, with the context "running" and no error, while this
  setting played. Feedback tone and word move together; the spacing between
  them stays the same.
- First start on a device set to Norwegian reporting "no" or "nn" (instead of
  "nb") now opens in Norwegian instead of English.
- Settings: "Switch to yearly" is hidden during the free trial week, when
  there is no paid month whose remaining days could be carried over.
- Ads: the maximum ad content rating is "General", matching the app's content
  rating; a session started offline now retries AdMob once the device is
  back online; a rewarded video closed early no longer reports "no ad".
- The rating card no longer appears right after a full-screen ad.
- Every purchase button opens the purchase sheet directly.
- "Words in this level" is complete in all interface languages, the
  "level test unlocked" hint appears, and the daily tasks no longer change
  in the middle of the day.
- Speech check: double letters are collapsed again (broken back-reference).
- The dragon rests when animations are off or reduced motion is set, and
  pauses in hidden views.
- Cancelling "Save backup" shows a neutral note instead of an error.
- Withdrawal and feedback emails: the date under the text is the local day.
  It was the UTC date, so between midnight and 1 a.m. (2 a.m. in summer) the
  email named the day before. `tests_e2e/test_widerruf.py` caught it when it
  ran after midnight on 17.11.2026.
- Typing "Vielen Dank": *Mnogo hvala* counts as well, next to *Puno hvala*, *Hvala
  mnogo* and *Hvala lijepa* (decided by the maintainer on 17.11.2026 after feedback
  through the form). `tests/test_varianten.py`.
- Typing: after a wrong answer, "Richtig wäre:" names the correct form closest to
  what was typed, not always the main form. Typing "Mnogo hvla" twice for "Vielen
  Dank" showed *Hvala puno*, so nobody saw what was wrong with their *Mnogo hvala*
  (found by the maintainer on the phone on 17.11.2026). Now the answer is *Mnogo
  hvala*, and the solution box below says "Auch richtig:" above *Hvala puno*. The
  distance is measured after the same normalisation as the comparison (case,
  diacritics, final punctuation, comma and hyphen); on a tie the main form wins,
  and an input close to no form (more than half of it different) still shows the
  main form. The same in cloze sentences and in the level test and placement test;
  "Mit Sonderzeichen" gets the "Auch richtig:" line as well when it names another
  form. What counts as right, almost right or wrong, the hearts and the recording
  played afterwards (the main form, as in the box) stay as they were. New text
  `task.auch_richtig` in all eight languages. `tests_e2e/test_tipp_rueckmeldung.py`,
  `tests/test_tipp_rueckmeldung.py`.

### Changed
- Full version: the settings row and the purchase box also name what Zmaj
  gets with it (new skins, costumes and a sparkle effect), matching the
  benefits listed on Google Play.
- Terms of service (section 7, all languages, dated 11.10.2026): the full
  version also gives Zmaj skins, costumes and a sparkle effect, which it
  takes off again when the full version ends; "content" now reads
  "learning content".
- The dataset no longer names text-to-speech as a task or intended use
  (Hugging Face card, datasheet, Zenodo, citation and package keywords). The
  audio is Azure TTS output and must not be used to train speech synthesis;
  the store version of the app uses other recordings that are not part of
  the dataset.

## [1.2.1] – 2026-10-04

### Fixed
- Zenodo archiving: metadata now comes from `.zenodo.json`; Zenodo could not
  read the two licences listed in `CITATION.cff`.

## [1.2.0] – 2026-10-04

### Changed
- Patch scripts share one implementation of the dry-run, anchor and CRLF
  rules (`richten.py`); one parametrized test covers every pending script.
- App content and web demo are written by the same function
  (`inhalt_bauen.schreiben`); output is byte-identical.
- CI caches pip downloads and the Playwright browser, lints once, and
  cancels superseded CodeQL runs. Store feature graphic recompressed
  losslessly (529 KB to 208 KB).
- Python 3.10 is the minimum (3.9 is end of life since October 2025); CI runs
  on 3.10 and 3.13.
- Playwright moved from `requirements-dev.txt` to its own lock file
  `requirements-e2e.txt`, used only by the browser tests.
- The Codex workflows start no runner unless the repository variable
  `CODEX_AN` is `true` (besides the `OPENAI_API_KEY` secret).
- `start.py` only serves the app locally; content loading lives in
  `inhalt.py` (`start.lade_daten` still works).
- `werbung_richten.py` and `werbung_texte.py` reduced to the changes that are
  still open; both dry-run cleanly again and are covered by tests.
- Test backups in `testdaten/` cover the whole course again; a test keeps
  them in step with the content.
- German maintainer notes merged into `ANLEITUNG.md`.
- The web demo on GitHub Pages builds on every push to `master`; the extra
  repository variable `PAGES_DEMO` is no longer needed.

### Removed
- Internal working notes, finished one-off patch and migration scripts and
  their intermediate files. Audio and translation review reports moved to
  `docs/`.
- The old local account server (`konten.py`, `mail.py`, accounts, sessions
  and progress files in `start.py`). Accounts were already switched off in
  the app.

## [1.1.0] – 2026-10-04

### Added
- Parallel corpus for machine translation: `data/parallel.tmx` (TMX 1.4b),
  `data/parallel.jsonl` and `data/parallel/bs-<lang>.tsv`, with schema and tests.
- 20 browser end-to-end tests (`tests_e2e/`, Playwright) in their own CI job.
- Accessibility audit with axe-core; fixes prepared as
  `barrierefreiheit_richten.py` (0 serious/critical findings after applying).
- Second security review; two hardenings prepared as `sicherheit2_richten.py`.
- AI pre-check of all seven translations: 59 candidates posted to the
  translation issues for native speakers to confirm or reject.

### Changed
- `mappe/` (school project documents with names of third parties) removed
  from the public repository.
- Anki packages: every language now has its own note IDs, so several language
  decks can live side by side. Packages from v1.0.0 import as new notes.
- Patch scripts work on Windows checkouts with CRLF line endings; `data/` is
  always checked out with LF.
- Release workflow refuses a tag that already points at another commit and
  starts the PyPI workflow after a release run by hand; the PyPI workflow
  checks that the package version matches the tag.
- Codex workflows: a label event no longer cancels a review already running.

## [1.0.0] – 2026-10-04

First open-source release of the repository and the dataset.

### Added
- Open source: code under AGPL-3.0-or-later, learning content under
  CC BY-SA 4.0, REUSE 3.3 compliant, trademark policy.
- Open dataset in `data/`: 1,728 words, 300 sentences, 12 stories, 406
  glossary entries and 16 grammar lessons in eight languages, as JSON, CSV
  and Anki decks, with JSON Schemas, a datasheet and SHA-256 manifest
  (`daten_exportieren.py`).
- Test suite (`tests/`) over content, translations, audio, dataset and
  repository; CI on Python 3.9 and 3.13; CodeQL; gitleaks; OpenSSF Scorecard;
  release workflow that publishes the dataset.
- `AGENTS.md` and Codex workflows for pull-request review and language
  triage.
- Contributor docs: README in English, CONTRIBUTING, CODE_OF_CONDUCT,
  SECURITY, SUPPORT, GOVERNANCE, issue forms, CITATION.cff.
- Live web demo without ads (`demo_bauen.py`, GitHub Pages workflow, off
  until enabled).
- Anki packages with audio, one per language, attached to releases
  (`anki_bauen.py`).
- Hugging Face dataset card (`data/README.md`), English architecture overview
  (`docs/ARCHITECTURE.md`), social preview image.
- 13 Mermaid diagrams (data flow, content model, quality gates, review
  sequence, language-correction flow, backup import, governance, roadmap);
  a test keeps their numbers in sync with the dataset.
- Cross-platform store screenshots in any language
  (`store/bilder_machen/bilder_playwright.py`).
- More tests: grammar tables, duplicate answer options, glossary, level
  labels in all eight languages; dead links in the documentation.

- PyPI package `zmaj-bosnian` (`paket/`), Hugging Face upload in the release
  (`hf_hochladen.py`), weekly metrics workflow, AnkiWeb texts, Bosnian README.

### Changed
- Development tools are locked with hashes (`requirements-dev.in` →
  `requirements-dev.txt`) and installed with `--require-hashes` in CI.

### Fixed
- Security review of the backup import: a hand-written backup could lock
  the app at every start (`"gewusst":[1]`), grant unlimited hearts or break
  the review tab. The fix is prepared as `import_richten.py` and applied for
  the first build after the closed test.
- French terms of service: the heading "Rétractation et remboursement" was
  missing, leaving an unbalanced `</b>` before the withdrawal clause.

## 2026-09-23 – closed test on Google Play

- 65 levels, 1,728 words, 16 grammar lessons, 12 stories, eight interface
  languages, synthetic Bosnian audio for every word, sentence and story.
