# Design

Why the thing is built the way it is: the two filing axes, the morphology,
the database schema, and what was deliberately left out.

## Two Axes: Tag and Kind

A memory sorted only by project answers the question "where does this
belong" and no other. At 984 entries, 340 sat under a single tag — that's
no longer a filter. Whoever looks for one specific detail gets the
chronicle thrown in for free.

Hence a second axis. The **tag** (`marke`) says WHERE (the project), the
**kind** (`art`) says WHICH SORT of knowledge:

| Kind (`art`) | What goes in |
|---|---|
| `schnittstelle` (interface) | signature, file name, command, data format — what you need verbatim |
| `fallstrick` (pitfall) | the obvious approach is wrong because … |
| `entscheidung` (decision) | chosen this way and not another, with rationale |
| `messwert` (measurement) | a number plus its measurement criterion |
| `arbeitsweise` (way of working) | how to work with this user |
| `verlauf` (chronicle) | chronicle: what was built when |
| `gemischt` (mixed) | not yet classified (the column default) |

Three design decisions behind this:

**The vocabulary is closed and enforced by the database** (a foreign key
on `art_vokabular`, see below), not by convention in a free-text field. A free field decays within weeks into `fallstrick`,
`fallstricke`, and `pitfall`, and after that nothing filters anymore.

**`verlauf` (chronicle) is excluded from `recall`'s default view.** The
chronicle is what drowns out every search for a specific detail. Not
deleted, only muted — the same pattern as with outdated entries. **But not
silently:** `recall` reports in its header how many chronicle entries it
held back. Silently hiding them would be worse than the noise — with
three mediocre hits you'd otherwise never notice that the good one is
sitting in the chronicle. The count takes the same road as the search
(a question with punctuation is counted as a question, hand-written
syntax only on content and tags), but only the all-terms stage: it errs
low rather than raise a false alarm.

**Exactly one kind per entry.** That's inconvenient, and that's the point:
it puts pressure, at write time, to separate the chronicle paragraph from
the knowledge paragraph. If a text belongs to two kinds, it's two entries.

**Unclassified means `gemischt` (mixed).** When kinds were introduced they
lived in a side table, and a missing row meant `gemischt`, so the
migration needed no backfill across 984 rows. Since schema version 5 the
kind is a column of the entry with `gemischt` as its default — the backlog
stays visible as a value of its own instead of hiding behind a guess.

### The Tag Is a Free-Text Field — With Consequences

What the database forbids for the kind is allowed for the tag, and the
data demonstrated it. Cleaned up on 2026-09-15, 176 → 166 tags
(`migration_marken.py`, an internal one-off script not included in this
repository, 86 entries):

- **Two separators side by side** — `spiel3d-test Nachtfrost` and
  `spiel3d-test,Nachtfrost`. Unified to spaces. The space separator had
  also torn the two-word project name `DEEP HULL` into two tags.
- **Split project names** — `leuchtturm`(13) next to
  `leuchtturm-project`(14), arising from two different working habits: the
  imported memos carried the long name, the ones set by hand later
  carried the short one. Merging was **decided by hand**, not by a prefix
  rule: `atlas-kern-found` and `atlas-kern-16k-limit-absicht` share the
  same beginning too and are nevertheless different things.
- **Kind-words used as tags** — `fallstrick`(6), `arbeitsweise`(4): exactly
  the duplication the second axis was supposed to end. Removed only where
  the entry's kind said the same thing.

**What was left standing is the more interesting part.** In three entries
the tag says something *different* than the kind — `#1117` is classified
as `fallstrick` (pitfall) and carries the tag `messwert` (measurement),
because a calibration value sits in the middle of the text. The
single-valued kind axis can't capture that, the tag can. Strictly speaking
the entry should have been split ("if a text belongs to two kinds, it's
two entries"); until then, the facet tag is the more honest state than a
kind that hides half the story.

**Cleanup is not prevention.** The free-text field re-accumulates the same
clutter the moment nobody's watching — so, since the schema rebuild, the
database keeps a **directory of assigned tags** (`marken`), and `remember`
checks every new tag against it:

```
Gespeichert #1429 [2026-09-15 10:12:03] als messwert (Tags: mcp-memory)
Neue Marke 'mcp-memory' - dem Bestand schon bekannt ist: mcp-memory-server. Dieselbe Sache?

Gespeichert #1431 [2026-09-15 10:13:41] als messwert (Tags: fallstrick)
Marke 'fallstrick' ist ein Art-Wort. Die Marke sagt WO, die Art WELCHE SORTE - dafuer ist art= da.
```

(This is the tool's actual output, which stays German — see [A Note on Language](../README.md#a-note-on-language).)

Exactly the three decay patterns from above are recognized: spelling
variant (case, typos via `difflib`), split project name (`x` next to
`x-...`), and kind-word used as a tag. **Warned, not forbidden** — a tag
that never existed before is the normal case for the first entry of a new
project, and a tool that aborts over that would be worse than the
clutter. Same pattern as the duplicate hint: show it, let the human
decide.

**The guard asks about the number of entries, not about the entry's
presence in the directory** — and that's a correction to its own first
draft (`#1459`). That draft bailed out on every known tag and immediately
entered the just-flagged one into the directory itself. Result: the
warning appeared exactly once, the second typo of the same kind sailed
through silently — and the same for the kind-word, which can never be a
valid tag. After a few test runs, `fallstrick`, `messwert`,
`arbeitsweise`, and the misspelling `mcp-memry-server` sat in the
directory as accepted tags, and the guard offered them up as neighbors: it
checks against a list that it itself pollutes with what it's warning
about.

Since then the rule is: the kind-word is **always** flagged and never
entered, and the guard only goes quiet on a tag once it carries
`MARKE_ETABLIERT` (3) living entries. A typo never gets there; a genuine
new project does after three entries. Only something carrying more
entries than the tag in question gets suggested as a neighbor — otherwise
the guard would recommend yesterday's typo. Counting here is **exact by
character**, unlike search: `recall(tag="mcp-memory")` deliberately
picks up `mcp-memory-server` too, but for the guard those are two
spellings of the same thing, not confirmation. The index only narrows
down, `_marken` verifies; counting stops at the threshold at the latest,
so a 315-entry tag doesn't slow down `remember` (measured 2.7 → 3.6 ms).

After a rename outside of `remember`, `nachziehen.py` brings the directory
back into sync — tags without a single entry drop out in the process, as
do tags that only carry outdated entries, and kind-words. This is also
the way to get rid of a misspelling: retire the entry, then re-sync.


## How Inflection and Compounds Work

`morphologie.py`, no third-party library and no dictionary:

- **`stem`** — rule-based stemmer (Snowball German, condensed). Strips the
  participle `ge-` prefix and the usual endings. `gesperrt` and `sperrte`
  both fall to `sperrt`. The result doesn't have to be a real word, it
  only has to collide. The `ge-` prefix only falls from 7 letters on, so
  `Gesetz` and `Gesetze` still don't meet; indexing both readings (with and
  without the prefix) equated `Geste` with `gestern` and `Gerät` with
  `geraten` in the counter-check, so it stays as it is. Since 0.5.1 the
  stemmer runs **before** the umlaut spelling is folded (see Database):
  folding first ate the `e` of an ending, `Steuern` became `steurn` and
  `issues` became `issus`, so they no longer met `Steuer` and `issue`.
  In German a written "ue" is read both ways, as umlaut (`Schluessel`) and
  as letters (`neuen`), and the entry stands under both stems; "ae" and
  "oe" are folded first, as before (read as letters, `noetige` fell to
  `not`). Words are split at underscores like the FTS5 tokenizer does, so
  `retries_exhausted_hook` is three stems. The English stemmer also folds
  acronym plurals (`APIs` → `api`), keeps the silent e of short stems
  (`tuned` → `tune`, which also keeps `noted` apart from `not`) and takes
  `implementation` down to the stem of `implement`. Still apart:
  `migrate`/`migration`, `embed`/`embedded`, `control`/`controlled`.
  German derivations (0.5.1): `abhängig` fell to `abhang`, `Abhängigkeit`
  to `abhangig`, and the two did not meet; neither did `bestätigen`
  (`bestat`) and `Bestätigung` (`bestatig`). A word on `-ig` or `-lich`
  keeps its stem and gets up to two more. One it shares with its noun on
  `-keit` and with nothing else: `abhangigkeit`, under which the noun
  stands as well, next to its old stem. The other is the word with its
  syllable (`bestatig`), the stem of the noun on `-ung`, and only a form
  on `-en` gets it, the one that can be a verb: `bestätigen` meets
  `Bestätigung`, `veröffentlichen` meets `Veröffentlichung`. A first
  version gave that stem to every form, and then `billig` found
  `Billigung`, `kundig` found `Kündigung`, `steinig` found `Steinigung`
  and `fertig` found `Fertigung`: derivations by form, different words
  today. An independent check found the first three among 20 pairs of its
  own; of 30 pairs then chosen against the rule 22 newly met, now 3 do.
  Stripping the noun's `-ig` as well, the way Snowball does, joined
  adjective and noun too, but handed the noun every false friend its
  adjective already has: `Abhängigkeit` met `Abhang`, `Zuständigkeit` met
  `Zustand`, `Häufigkeit` met `Haufen` (14 false hits among 27 pairs
  chosen against it, none this way).
  **Limits that remain**, none of which can be lifted without parts of
  speech. `billigen` is the verb and also the inflected adjective, so
  "den billigen Wein" still meets `Billigung`; with umlauts folded the
  same holds for `kundigen`/`Kündigung` and `massigen`/`Mäßigung` (4 new
  false hits among 33 pairs chosen against exactly this, every one an
  adjective on `-en`). Folding also reaches the own `-keit` stem: `massig`
  (bulky) falls together with `mäßig`, carries its stem `massigkeit` and
  so meets `Mäßigkeit` in every form, not only on `-en`.
  `-er` and `-e` do not count as verb forms; that
  keeps `billiger` and `billige` out, and with them `Verteidiger`, who
  does not meet `Verteidigung`, and "ich bestätige", which does not meet
  `Bestätigung`. Where the noun on `-keit` is itself a
  different word no stem helps: `fertig` meets `Fertigkeit`. And a prefix
  on one side only keeps the two apart, as before
  (`deutlich`/`Verdeutlichung`).
  `sicher` no longer falls to `sich`, which made the question for it hit
  every `sich`: after exactly that stem the `er` belongs to the word, so
  `sicher`, `sichere`, `sichern`, `Sicherheit` and `Sicherung` are one
  stem. It is the only such exception on purpose; a list of function
  words has side effects (`andere` would stay `ander` and meet
  `Änderung`). It holds for the word alone: with a prefix the `er` falls
  as before, and `unsicher` does not meet `Unsicherheit`, nor
  `versichern` `Versicherung`.
- **`zerlege`** (split) — splits long words against the dataset's own
  vocabulary, accounting for linking sounds. `Fusionskatalysator` ->
  `fusion` + `katalysator`. **What's already stored is the dictionary.**
  A part has 5 to 20 letters (counted in the "ae" spelling). Through 0.5.0
  the upper bound was 12, which kept exactly the long technical words out:
  `Schnittstelle`, `Konfiguration`, `Geschwindigkeit` were found in no
  compound. Where the bound sits matters little (16: 169 new connections
  on the measured dataset, 20: 178, none: 180). The longest known first
  part wins, so with long words in the dictionary `Bestätigungstaste`
  would read `bestaetigungs` + `taste` and lose `bestaetigung`. A word
  whose split contains a long part therefore keeps the split with parts
  up to 12 letters as well; nothing that was found before is lost.
  **Limits that remain:** a first part that is itself in the dictionary
  with its linking letter hides the base form. `quantisierungs` got there
  from a hyphenated `Quantisierungs-Fehler`, so `Quantisierungsfehler`
  splits into `quantisierungs` + `fehler` and `Quantisierung` does not
  find it. That holds for short parts just the same (843 of 3,913 first
  parts in the dataset) and is not changed here. A part under 5 letters
  (`Baum`, `Wert`, `Ton`) is never split off, so `Abhängigkeitsbaum` stays
  whole. And a cut-off word in the dictionary (`Verbindungsfehl-` at a
  line break) is taken as a first part like any other. A long known word
  can also reach across the real boundary: with `Ertrag` and
  `Wertschätzung` in the dictionary, `Ertragswertschätzung` splits into
  `ertrag` + `wertschaetzung` instead of `Ertragswert` + `schätzung`, and
  `Wertschätzung` finds it. That is an ambiguity of the split itself, not
  of the length bound, and it stays.

  **Known gap: an inflected last part.** The last part has to be in the
  dictionary letter for letter, so `Reaktorkatalysatoren` stays whole as
  long as `Katalysatoren` stands nowhere on its own, and `Katalysator`
  does not find it. A rule for this (a known word of at least 7 letters
  plus `n`, `e`, `s`, `en` or `es`, the ending checked against the
  word's own ending) was tried in 0.5.1 and dropped before the release:
  it joined 31 of 41 pairs that should meet, but also 18 of 31 that must
  stay apart (allowed: 10 %). Without parts of speech a known word plus
  an ending is too often a different word: every noun on `-e` plus `n`
  is also a verb (`Stütze`/`unterstützen`, `Scheide`/`unterscheiden`),
  a participle plus `-e` is a noun (`abgeordnet`/`Bundestagsabgeordnete`),
  `Dividend` plus `-e` is another noun, and even a noun whose plural is
  `-en` can be a verb with it (`Wirtschaft`/`herunterwirtschaften`). See
  MEASUREMENTS.md.
- **`kandidaten`** (candidates) — says which substrings `zerlege` could
  even look up for a given text. This lets the dictionary be fetched
  selectively instead of read whole; the cost scales with the entry, not
  the dataset.

Since 2026-09-15 the dictionary lives in its own table `vokabel` (before
that it was read from `fts5vocab` on every write). Two reasons: there it
cost 18.5 ms per `remember` and grew with the dataset — and the words sat
in the FTS5 tokenizer's rendering, i.e. **without umlauts**, while
`zerlege` looks things up with umlauts. 634 German words were unreachable
because of this: `bildschirmflaeche` (with "ae" as an umlaut spelling)
didn't split, because `flaeche` was only in the dictionary without
diacritics. Since 0.5.1 the dictionary and the splitting both use the long
spelling (`fläche` → `flaeche`), so a compound written with "ae" also
splits when its part only occurs with the umlaut. Not the folded spelling:
that would merge `Kamera|einstellung` into `kamerainstellung`.

Both are stored in two columns of the entry (`stems`, `teile`), computed on
save; the triggers copy them into the index, and the search uses them as
its fourth stage.

**Cold start:** splitting needs a filled memory. In a fresh database, the
word-part search finds nothing, because the individual pieces don't occur
anywhere yet. This improves as the dataset grows, but only for entries
saved later: `teile` is computed once, against the dictionary of that
moment. A compound stored before its parts stays unsplit until
`frugal-memory-nachziehen` recomputes the column.


## Database

One SQLite file (SQLite 3.31 or newer for generated columns; 3.35 or newer
to rebuild an older file, which needs `DROP COLUMN`):
`MEMORY_DB` if set (an absolute path; a relative one resolves against the
client's working folder and draws a warning), otherwise
`$XDG_DATA_HOME/frugal-memory/memory.db` (usually
`~/.local/share/frugal-memory/memory.db`) for a pip install, and
`memory.db` next to the script for a checkout. Since **schema version 5** (2026-09-15),
`eintrag` is an **ordinary table** and `suche` is just an index over it.
Since **schema version 6** (2026-10-18) the index reads `ncontent`/`ntags`
instead of `content`/`tags`: the same text in one spelling (ä/ae → a,
ö/oe → o, ü/ue → u, ß → ss), so "Blättern" and "Blaettern" are one term.
The ae/oe/ue part applies to German only (since 0.5.1): in English it
only produced collisions, "AES" became "as" and "does" became "dos"; there
only ä, ö, ü and ß are folded. They are generated columns — SQLite computes
them, so no write path can forget them. `stems`/`teile` and every query go
through the same folding (`_einheitlich`, its SQL twin `_einheit_sql`),
applied to the finished stem; a test holds the two equal.

**One Unicode spelling (0.5.1).** Text from macOS file names and from some
PDFs writes "ä" as "a" plus a combining mark (NFD). The word pattern split
there: "Blätter" became the stems `bla tter`, and neither "Blatt" nor the
same word typed decomposed found the entry. Everything is now composed
(NFC) before it is stored, stemmed, split or asked: every string argument
of every tool (`_kanonische_eingabe`), the import, and inside
`morphologie.py` each function that reads text. The stored text itself is
composed too, not just the derived columns, because `ncontent` is computed
in SQL and SQL cannot compose: "Müesli" folds to `musli` composed and
stayed `muesli` decomposed, "ệ" keeps its accents composed and lost them
decomposed, Hangul and Cyrillic "й" differed outright. So leaving the text
alone would have kept the exact stage different. Entries stored decomposed
by older code are rewritten in the rebuild to schema 7
(`_kanonisch_nachtragen`, also run by `frugal-memory-nachziehen` for rows
written by hand), to a text that is canonically equivalent, i.e. the same
for the reader. Only composition, no exchange: a character that NFC would
replace by a *different* one stays as written (the angle bracket U+2329
would become the wide CJK bracket, a Japanese name variant the unified
ideograph, the ohm sign an omega). Neither NFC nor NFD text contains
those, so the goal does not need them. No compatibility folding either:
"²" is not "2", the ligature "ﬁ" is not "fi". The lab notebook keeps its
text as typed; only its stem search composes.

```sql
CREATE TABLE eintrag (
  id      INTEGER PRIMARY KEY,
  content TEXT NOT NULL,  tags TEXT NOT NULL DEFAULT '',  ts TEXT NOT NULL,
  stems   TEXT NOT NULL DEFAULT '',  teile TEXT NOT NULL DEFAULT '',
  art     TEXT NOT NULL DEFAULT 'gemischt' REFERENCES art_vokabular(art),
  art_am  TEXT,
  kopf    INTEGER REFERENCES eintrag(id),  nr INTEGER,
  ncontent TEXT GENERATED ALWAYS AS (/* folded content */) VIRTUAL,
  ntags    TEXT GENERATED ALWAYS AS (/* folded tags */) VIRTUAL)

CREATE INDEX eintrag_nach_art  ON eintrag(art)
CREATE INDEX eintrag_nach_ts   ON eintrag(ts)
CREATE INDEX eintrag_nach_kopf ON eintrag(kopf) WHERE kopf IS NOT NULL

CREATE VIRTUAL TABLE suche USING fts5(ncontent, ntags, stems, teile,
                                      content='eintrag', content_rowid='id')
-- triggers eintrag_ai / eintrag_ad / eintrag_au keep `suche` in sync
CREATE VIRTUAL TABLE suche_vocab USING fts5vocab(suche, col)

CREATE TABLE veraltet      (vermerk INTEGER PRIMARY KEY AUTOINCREMENT,
                            id INTEGER NOT NULL, durch INTEGER, am TEXT, grund TEXT)
CREATE INDEX veraltet_nach_id ON veraltet(id)
CREATE TABLE art_vokabular (art TEXT PRIMARY KEY)
CREATE TABLE marken        (marke TEXT PRIMARY KEY, seit TEXT)
CREATE TABLE vokabel       (wort TEXT PRIMARY KEY) WITHOUT ROWID
CREATE TABLE nachfrage     (schluessel TEXT NOT NULL,
                            id INTEGER NOT NULL REFERENCES eintrag(id) ON DELETE CASCADE,
                            frage TEXT NOT NULL, seit TEXT NOT NULL,
                            PRIMARY KEY (schluessel, id)) WITHOUT ROWID
CREATE TABLE schema        (schluessel TEXT PRIMARY KEY, wert TEXT)
```

`nachfrage` holds the feedback loop's search→fetch pairs (see below);
`schema` holds the version (`stand`), the spelling the index was built
with (`einheit`) and the stemmer language (`sprache`).

**Timestamps are UTC** in the memory and the archive (`ts`, `art_am`,
`veraltet.am`, `marken.seit`, `nachfrage.seit`: SQLite's
`datetime('now')`), and they are shown as stored, without a zone. Around
midnight local time an entry can therefore carry the date of the day
before (or after, west of Greenwich). The lab notebook writes **local
time** instead. This stays as it is: converting at display time would
move every day-precise stamp from the markdown import (`00:00:00`) to
another day.

A new file is created with mode 0600 and a new folder with 0700; SQLite
gives `-wal` and `-shm` the mode of the file. Existing files and folders
keep whatever permissions they have. On Windows the mode bits are not
enforced: the file inherits the ACL of its folder, so a `MEMORY_DB` in a
folder others can read is readable by them too.

### Why It Was Different Through Schema Version 4 — and What the Rebuild Brought

Through schema version 4, `mem` **was** the FTS5 table and, at the same
time, the source of truth: a search index doubling as storage. That
inevitably meant every new property became a side table (`art`, `kette`)
— FTS5 can't add a column after the fact — that no foreign key applied,
that every column was indexed and `ts` had to be forced in via
`UNINDEXED`, and that a filter on `art` stayed affordable only through an
EXISTS trick.

**Measured for the rebuild** (1332 entries, a copy of the real dataset,
median after warm-up, schema 4 vs. schema 5 on the same 40 real
questions):

| | schema 4 | schema 5 |
|---|---:|---:|
| `recall(query)` | 2.38 ms | **1.71 ms** |
| `recall(tag=…)` | 2.72 ms | **1.72 ms** |
| `recall(art=…)` | 2.29 ms | **1.78 ms** |
| `topics()` | 6.46 ms | **5.23 ms** |
| `remember()` | 12.0 ms | **10.3 ms** |
| `show()`, `consolidate()` | | same |
| file size | 3.71 MB | 3.65 MB |
| the migration itself | | 128 ms, one-time |

**The proof isn't the timing, it's the equality check:** the same 200 real
questions before and after the move, **200 line-for-line identical hit
lists**, 0 deviations.

**What the rebuild did NOT bring**, for the sake of an honest balance
sheet: the file is the same size as before (−1.6 %), the **number of
tables stayed the same** (`art` and `kette` became columns, but `suche`
and `art_vokabular` were added), and the source code shrank by a net 52
lines only. Whoever justifies the rebuild with space or code volume is
justifying it wrongly.

### Seven Things That Are Different Than They First Appear

**`ts` is not in the index.** The date is there for display, never a
search term. As an ordinary FTS5 column, the tokenizer split it into bare
numbers, and `MATCH '2026'` thereby matched **every** one of 1284
entries, `'09'` still matched 1001. Through schema version 4, `UNINDEXED`
was the countermeasure — an agreement within a table that indexes
everything by default. Since schema version 5 it's structural: `ts` is a
column of `eintrag`, and `suche` doesn't know it exists.

**`veraltet` is append-only, not overwriting — and rightly stays a table
of its own.** One row per event, not per entry. If the same entry is
superseded twice, that's two notes; with `INSERT OR REPLACE` the second
would have erased the first's origin — in a table whose entire purpose is
preserving history. This is the one case where keeping it as a separate
table wasn't a stopgap: a log is not a property of the entry.

**The vocabulary of kinds lives as rows, not as a `CHECK`.** A `CHECK`
freezes its vocabulary: `CREATE TABLE IF NOT EXISTS` treats an outdated
table as complete, so a newly added kind would pass the check in Python
and then fail against the database — with a raw traceback and lost text.
In `art_vokabular`, a new kind is an `INSERT`, and the foreign key on
`eintrag.art` still catches every typo. `PRAGMA foreign_keys` applies
**per connection** and gets set on every open — without this line, the
foreign key sits in the schema and does nothing.

**`stems` and `teile` are derived — the index can no longer drift, the
columns can.** The three triggers keep `suche` in sync with `eintrag`, so
an `UPDATE` can no longer leave the index behind. What the triggers
**can't** do: recompute the columns themselves, because that needs
Python. After any intervention outside of `remember`, and after any
change to `morphologie.py`, this still applies:

```bash
frugal-memory-nachziehen [--dry-run]         # pip install
.venv/bin/python nachziehen.py [--dry-run]   # checkout
```

`--archive` points it at the literature archive. Its output follows the
server's language, like every message. If there is no file at the path,
it stops with exit code 2 and creates nothing, `--dry-run` included: a
mistyped `MEMORY_DB` used to get an empty new database and "Written.".
`--dry-run` also leaves the journal mode alone; until 0.5.1 it switched a
file to WAL for good while reporting "nothing written".

**No write in the connection path.** The server opens the database per
tool call. If anything writes there, **every** call pays an fsync for it:
during the rebuild, first an `INSERT OR IGNORE` into the kind vocabulary,
then an `INSERT OR REPLACE` of the version number, each cost around
5.5 ms — on everything, from `show` (0.7 ms) to `topics` (6.5 ms). The
telltale sign is the **constant** overhead across all tools, while
`consolidate`, with its single connection, stays unchanged. Hence: read
first, then write only what's missing.

**`kette` sits beside the text, not inside it** — nowadays as `kopf`/`nr`
directly on `eintrag`, with a foreign key to `eintrag(id)`. The note that
an entry is the fragment of a cut-apart memo could also live in
`content`; it's just that the cutting hurts in the **preview**, and a
hint inside the content would only become visible after the full text —
i.e. after exactly the expensive step the preview is meant to save.
Only `kopf` and `nr` are stored; the total count is computed, since a
carried-along length would be derived data and would drift apart on the
next intervention. Where the chains come from is covered under
[What the Import Broke](IMPORT.md#what-the-import-broke).

**The setup carries a version number** (`schema.stand`, currently 7).
Without it, no migration would notice it's due. The move from 4 to 5 runs
by itself on first connect (`_umzug_auf_5`), takes 128 ms, and leaves
behind a file that's roughly twice as big until the next `VACUUM` — the
discarded pages are still in there. The move from 5 to 6 (`_index_umbauen`)
is triggered not by the number but by `schema.einheit`, the spelling the
index was built with: if it differs from the current one — on the way from
5 to 6, from 6 to 7, when the `UMSCHRIFT` switch is flipped or the
language is switched, and for a file that an unreleased 0.5.1 state
already brought to 7 with `umschrift2` (0.5.1 writes `umschrift3`) — index and triggers are dropped, the generated
columns recreated, the dictionary, `stems` and `teile` recomputed in the
new spelling, and the index rebuilt from `eintrag`. The move from 6 to 7
(0.5.1: stems before the folding, folding per language) runs the same way
and takes 8.5 s on a 2,141-entry dataset at schema 6; other calls wait
for it. (It took 13.6 s until the rebuild stopped copying the whole
dictionary once per entry.) The
number goes up all the same, so that a guest, who never rebuilds, refuses
an old file instead of searching it with stems of the old rules, and
0.5.0 refuses a new one. **Stages before 4 are gone**: there's
no longer a database that needs them. An older copy gets checked out to
schema version 4 before the rebuild, then continues from there; the
server states this itself, rather than silently touching it.

The connection is opened and closed per tool call — that keeps locks
short. Plus **WAL and a generous `busy_timeout`**: under SQLite's
defaults (`journal_mode=delete`, 5 s), one writer locks the whole file,
readers included, and eventually throws `database is locked`. Measured
5.0 s until the exception before, 0.002 s for the same reader under WAL.
`busy_timeout` applies per connection and is set fresh on every open, WAL
sticks to the file.


## The Feedback Loop: Vocabulary, Not Ranking

Every ranking idea this project tried came to nothing. Sorting by term
coverage instead of BM25 *lowered* the hit rate; filling free slots with an
OR pass gained zero; relaxing the AND stage term by term gained 2 cases out
of 164. Three independent attempts, three duds — and that pattern is the
finding, not the failures.

The reason showed up in the sessions themselves. Where a real search failed
and the caller rephrased, the rescuing question was classified against the
failed one: **68 % swapped vocabulary, 30 % shared no word at all, 2 %
merely added a word, and 0 % were just shorter.** The entry that answers
"threepvoid backstory" is filed under "VOID SHAFT lore" — no reordering of
the same words reaches it, because the words are not in it. Ranking was the
wrong half of the problem.

What *is* reachable: **53 % of real queries are questions asked more than
once.** So the server stores what the previous round already discovered —
the wording that was searched for, and the entry that was fetched right
after. That pair is free; it falls out of normal operation, and it comes
from the caller's own judgement rather than from the search being graded by
itself.

Measured in a time-ordered replay of 164 questions from 30 sessions, where a
pair can only ever help a *later* question: expected characters per question
**−23 %**, first-round hit rate **73 % → 84 %**, 19 questions gained, none
lost. See [MEASUREMENTS.md](MEASUREMENTS.md) and `messung/RUECKKOPPLUNG.md`.

### The Two Axes Pull in Opposite Directions

Building it meant choosing on two axes, and the measurement separated them:

| | What is stored | How it is looked up |
|---|---|---|
| narrow | only failed reformulation chains | word-for-word |
| broad | every search→fetch pair | fuzzy (full-text over stored questions) |

**Broad storage carries the gain.** Questions that used to work and no
longer do are the largest group rescued — the loop counteracts the decay a
growing dataset causes, because it grows along with it.

**Fuzzy lookup only costs.** It fires more often, misfires 19 times where
word-for-word misfires never, and loses five questions — three of them the
same family of sibling questions ("Flüstern im Eis …"), where a neighbour's
ids displace the right entry from rank 1. The damage lands where the search
is already at its best.

So the rule is: **be greedy about collecting, cautious about firing.** That
was the opposite of the expectation going in, where the narrow, better
evidenced pairs looked like the safe start.

### What Keeps It From Rotting

The loop tolerates roughly 10 % wrong pairs and is worse than no loop at
25 %. Three guards, in order of how much they carry:

1. **Word-for-word firing.** The key is the set of search terms — order and
   case aside, nothing fuzzy. A wrong pair can only damage the exact
   question that produced it, not a neighbourhood of questions. Searches
   written in explicit FTS5 syntax, and everything in guest mode, neither
   collect nor fire.
2. **A shared content word** between question and entry, or nothing is
   stored. It is checked as a string, not as a word, so compounds count
   ("server" in "Hafenserver") and so do accidents ("rate" in "separate").
   A `show` that merely looks something else up after a search is a
   change of subject, not an answer.
3. **Visibility.** The header says `(+ schon einmal so gesucht)` when the
   loop fired. A ranking that depends on earlier sessions is otherwise
   impossible to reason about, and a wrong pair would never surface.

`RUECKKOPPLUNG = False` switches off both firing and collecting.

## What's Deliberately NOT in the Code

**"Is this worth remembering?"** is not scored automatically. Two cheap
signals were measured and discarded: rarity of word stems and identifier
density (paths, function names, numbers). Both separate technically
phrased text from vague text — but not valuable from worthless. Seven of
200 real entries have identifier density 0.00, among them the most
useful: "The obvious fix is wrong: putting the body in a function does
NOT help." A threshold would have flagged exactly that one.

What's left is a question instead of a number: **Would this change a
decision next time?** That belongs in the context file, not in the tool.
The other half of the question — "is this already known?" — is answered
by the duplicate hint in `remember`.

