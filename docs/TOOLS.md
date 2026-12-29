# Tools

Reference for all nine MCP tools. The fact check behind `check` has its
own page: [FACTCHECK.md](FACTCHECK.md).

Names are the English defaults. With `MEMORY_LANG=de` (or a German memory
from before 0.3.0) the same tools and parameters are called:

| English | German |
|---|---|
| `show(ids, full)` | `zeige(ids, voll)` |
| `topics(tag, limit, page, all)` | `themen(marke, limit, seite, alle)` |
| `forget(ids, reason, undo)` | `vergessen(ids, grund, rueckgaengig)` |
| `classify(ids, kind)` | `einordnen(ids, art)` |
| `consolidate(tag, kind, threshold, groups)` | `verdichten(marke, art, schwelle, gruppen)` |
| `check(ids)` | `pruefe(ids)` |
| `edit(id, text, tags, kind, reason)` | `bearbeiten(id, text, tags, art, grund)` |
| `remember(…, kind, supersedes)`, `recall(…, kind, tag, full, include_superseded)` | `remember(…, art, ersetzt)`, `recall(…, art, marke, voll, mit_veraltet)` |
| kinds `interface`, `pitfall`, `decision`, `measurement`, `workflow`, `history`, `unsorted`, `all` | `schnittstelle`, `fallstrick`, `entscheidung`, `messwert`, `arbeitsweise`, `verlauf`, `gemischt`, `alle` |

The schema of `remember`, `edit` and `classify` lists the kinds of the
server's language as an `enum`, with `""` (the default: unsorted, or keep
as it is) for `remember` and `edit`. Kind names of the other language are
still accepted by the server, but a client that validates against the
schema will refuse them.

A tool switched off with `MEMORY_TOOLS_OFF` also drops out of the
instructions; with `show` off, the output of `recall` and `topics` no
longer points to it (their tool descriptions still mention it).

The example outputs come from the author's own memory, which is German.

When the server refuses the file itself (built in the other language,
switched since the server started, a schema version it does not know, a
guest without write access to the folder, a file that is missing or
cannot be created), every tool returns an error
whose text names the reason and the way out. Up to 0.5.0 the client saw
only `Error executing tool recall`. A tag containing a NUL character is
refused with a message too, and nothing is stored.

## Ids

Every tool that takes ids reads `12`, `#12` and `name#12` (the memory's
own name; another name is refused), separated by commas, spaces or
semicolons, and ranges `3-7` (also `3..7`, `3 to 7`, at most 100 ids).
Anything else is refused with a message and nothing is done: a date
(`2026-11-28`), `-1`, `v2`, `mein-laptop #2` with a space, free text. Up to
0.5.0 every run of digits counted, so a date in `forget` retired 19
entries. `edit` takes exactly one id, as a number or in the same forms.

## Across `recall` and `show`: the feedback loop

These two tools share one piece of state. When a search is followed by a
`show`, the server stores the pair — the **wording that was searched for**
and the **entry that was then fetched**. Ask the same thing again and those
entries come first, and the header says so: `(+ schon einmal so gesucht)`.

Four things about it are deliberate, and each one was measured before it was
built (`messung/RUECKKOPPLUNG.md`):

- **It fires on word-for-word repeats only.** The key is the sorted set of
  search terms, so word order and case don't matter, but a *similar*
  question inherits nothing. Fuzzy lookup was measured and was worse: it
  pushes sibling questions out of rank 1 while gaining nothing.
- **It records every search→fetch pair**, not just the ones where the search
  visibly failed. That is where the gain comes from — such pairs work
  *against* the decay that comes with a growing dataset, because they grow
  with it.
- **A pair needs a shared content word.** If the fetched entry's text and
  tags do not contain any content word of the question (four letters or
  more, filler words like "with" aside), it was a change of subject, not
  an answer, and nothing is stored. "Contain" means the string, not the
  word: "server" pairs with an entry on "Hafenserver", which is what
  catches German compounds, and the known price is that "rate" also pairs
  with "separate". Without this guard the loop collects exactly the poison
  it cannot tolerate.
- **Boosted hits pass the same filters as any other.** A superseded entry,
  or one excluded by `kind=` or `tag=`, stays out.
- **They never take every slot.** Pairs don't age, so once as many were
  stored as there are slots, a newer entry that matches the question word
  for word never showed up again. Since 0.5.1 one slot stays with the best
  hit of the search itself (except at `limit=1`).

A guest (`--guest`) neither collects nor fires: its ranking does not depend
on what the owner fetched in earlier sessions.

`RUECKKOPPLUNG = False` in `memory_server.py` is the kill switch; it stops
both firing and collecting. Measured tolerance: the loop survives about 10 %
wrong pairs and is worse than no loop at 25 %, so if `nachfrage` is ever
suspected of being polluted, flip the switch and clean the table rather than
blaming the ranking.

A `show` with no search before it stores nothing — whoever already knows
the id was not answering a question.

## `remember(text, tags="", kind="", supersedes="")`

Creates an entry with the current timestamp (UTC, shown without a zone;
the lab notebook uses local time) and returns its **id**.
`tags` are free-form keywords and get searched too — convention: the
project. `kind` is the kind of knowledge (see [DESIGN.md](DESIGN.md#two-axes-tag-and-kind)). `supersedes="12,34"`
supersedes the named entries.

Text, tags and every other string a tool receives are stored and searched
in one Unicode spelling: characters written with combining marks (NFD, as
macOS file names deliver them) are composed first. The text reads the
same; a decomposed and a composed "Blätter" are one word in every search
stage (since 0.5.1, see [DESIGN.md](DESIGN.md#database)).

Without `kind`, the entry lands as `unsorted` and the return value
flags it. `kind="all"` is a search filter, not a kind: `remember` and
`edit` refuse it, and their error lists only the six real kinds. It also flags the **scope**: over 900 characters, or a date as
the very first thing in the text (optional `**` asterisks before it) at
more than 400 characters. Both are signs that chronicle and knowledge are
stuck together in one paragraph. The date check is deliberately anchored
at the start of the text: it used to search the first 200 characters and
thereby flagged 232 entries of the dataset instead of 57 — a title line
with "checked on 2026-09-11" on line 2 is not a chronicle, and a warning
that's wrong three-quarters of the time gets ignored. As with the
duplicate hint, it only shows, never decides.

Afterward `remember` reports **similar existing entries** — so
contradictions get noticed instead of being silently placed side by side.
Nothing is decided automatically there: the tool shows, the caller
judges.

The similarity measure is the rarity-weighted share of the new text that's
already contained in the old one (rarity comes from `fts5vocab`, i.e. from
the index itself). Measured distribution across 60 samples: genuine
duplicate 1.00 — related paragraph from the same memo at most 0.49 —
unrelated at most 0.25. Threshold therefore **0.55**.

For every hit shown, it also states which numeric value is being
superseded:

```
Aehnliche Eintraege - pruefen, ob einer davon ersetzt gehoert:
  #249 (85% Ueberschneidung, Zahlen 186 -> 242) Gesamt jetzt 186 Checks, alle…
```

(Real, German, tool output — "similar entries, check whether one of them should be superseded" / "85% overlap, numbers 186 -> 242, total now 186 checks, all...".)

This is deliberately **not a second detector**, but a label on the first
one. The number comparison has no precision on its own: across 983
entries and 144,723 candidate pairs, only 11 pairs reach 30 % overlap or
more, and of the 6 with differing numbers, none is a contradiction —
they're progress snapshots, both true at their respective time. So it
finds nothing new; it only says why you should look at a hit that's
already shown, and that's the path to `supersedes=`. It's only shown when
both sides have numbers the other side lacks — otherwise the condition
would fire on every newly added date.

**What it can't do:** recognize a genuine contradiction phrased
differently ("the limit is 8" vs. "the default is ten"). That needs
meaning, not word overlap — the same boundary as with language mixing.

That is exactly where the **opt-in fact check** comes in (see [FACTCHECK.md](FACTCHECK.md)): if
you have pointed `MEMORY_FC_URL` at a small language model of your own,
named it in `MEMORY_FC_MODEL`, and it answers, every line additionally gets a note on how the two
entries relate to each other. Unset — the default — none of this happens
and no network call is made.

```
  #249 (85% Ueberschneidung, Zahlen 186 -> 242, Fortschritt?) Gesamt jetzt 186 Checks, alle…
  (die Vermerke mit ? sind die Einschaetzung eines kleinen Sprachmodells, kein Befund - selbst nachsehen)
```

If the device isn't there, the note is missing and otherwise nothing
changes.

**One fact per call, not one document.** That's the most important rule of
the whole tool: `recall`'s return consists of whole entries. Whoever
saves a 180 KB file as a single entry also gets it back as a single hit —
and has gained nothing.

## `consolidate(tag="", kind="all", threshold=0.5, groups=5)`

Finds groups of entries that say largely the same thing — typically: an
old state next to a new one ("version 0.2" next to "version 0.3", "186
checks" next to "242 checks"). **Doesn't summarize anything itself.** You
write a new entry from a group and supersede the old ones via
`remember(..., supersedes=...)`.

`kind="history"` tackles the chronicle on its own — that's where most
duplicates sit, because the same piece of work gets described multiple
times.

`threshold` is a share from 0 to 1, not a percentage. Since 0.5.1 a value
outside that range is an error; before, `threshold=80` answered "nothing
above 8000% similarity", as if there were no duplicates.

Pairwise comparisons would be quadratic (400,000 pairs at 900 entries).
So only pairs sharing a **rare** word stem are compared — a stem that
occurs in more than 25 entries connects everything to everything and is
skipped. Two kinds of entries are compared regardless: those with the same
stems, and since 0.5.1 those with the same stems apart from the ones only
they carry — the usual shape of a state written forward ("0.2 … 186
checks", "0.3 … 242 checks"). Up to 0.5.0 a stem also counted as common
once it was in more than 5 % of entries, at least 2: below 60 entries
any group of three such states went unnoticed, and above 25 states even in
a large memory. Without the fixed 25 the number
of pairs still grew roughly quadratically: at 1,593 entries 509,500 pairs
and 61 s on a two-core laptop, with it 147,941 pairs and 19 s, finding the
same pairs. Most of the rest went into summing the weights of both entries
for every pair; computed once per entry instead, it is 5 s, with output
identical to the character (measured in `messung/verdichten_deckel_2026-10-27/`
and `messung/verdichten_vereinigung_2026-10-27/`, before the 0.5.1 rule
above; that one adds at most one candidate per entry).

Each group lists its first 10 entries and counts the rest: a loop that
stored the same fact 300 times made one group of 300 lines, 37,000
characters, until 0.5.0.


## `forget(ids, reason="", undo=False)`

Marks entries as outdated. **Nothing is ever deleted** — they only
disappear from the default view and remain findable with
`include_superseded=True`, along with a note of why and what replaced them.

`undo=True` takes it back: the entries return to the default view
with their old id and date. This works for superseded entries too, and what
happens to the successor depends on how it came about:

- **After an `edit`** the two are versions of the same fact, so they swap:
  the old one comes back and the newest version is hidden in the same
  transaction, with the note `reverted`. Undoing that swaps them again. This
  also holds across several edits in a row. To see both, name both:
  `forget("1,2", undo=True)`. Through 0.5.1 both stayed visible.
- **After `remember(..., supersedes=)`** the new entry is a fact of its own
  and stays. The answer says that both count now and which call hides the
  new one.

If the successor is already superseded or forgotten, the answer says so.
Unknown ids are named, as without `undo`. The
notes of the undone retirement are not deleted either, they move to the
table `veraltet_aufgehoben`.

## `edit(id, text="", tags="", kind="", reason="")`

Changes one entry's text, tags or kind. Fields left empty keep their value,
so fixing a tag doesn't mean retyping the text.

**Under the hood it is a successor, not an overwrite.** The changed entry
gets a new id and the old one is marked as superseded by it, with the note
`edited: <reason>`. `show` on the old id still returns the old wording, so
it stays traceable what was valid when — the same principle as
`remember(..., supersedes=)`, just without copying tags and kind by hand.
The new entry carries today's date (UTC). What hangs on the old id moves along:
the learned query pairs of the feedback loop (copied, so an undo keeps them)
and the place in a split memo.

It refuses instead of forking: an entry that is already superseded by
another is not edited (the answer names the successor to edit instead), and
a forgotten one has to be brought back with `forget(..., undo=True)` first.
The check and the write share one write lock, so two parallel edits of the
same entry give one successor and one refusal.
An edit that changes nothing is reported and stores nothing.

`edit` is for correcting the same fact (a typo, a wrong number, a wrong
tag). When the knowledge itself has moved on, store a new entry with
`remember(..., supersedes=)` instead, so the history reads as such.
To undo an edit: `forget(old id, undo=True)`. The newer version is hidden in
the same step.

## `recall(query, limit=8, kind="", tag="", full=False, include_superseded=False)`

Full-text search, best match first. The default is a **preview**:

```
#376 [schnittstelle] 2026-09-02 **Fusions-Katalysator** (`item.fusions_kata… (raumschiff-project)
```

That is: id, kind, date, title line, tag. Get the full text of the
interesting ones afterward with `show("376,481")`, or set `full=True`
right away if the question is narrow enough.

The title is **not** the first line of text: entries are hard-wrapped at
~75 characters, so a line ends mid-sentence. A bold heading at the start
takes priority, with "…" when more text follows it; otherwise the cut
happens at a word boundary.

If the title line starts mid-sentence **or with a role instead of a
subject** (`**Werkzeuge:**`/tools, `**How to apply:**`, `Enthaelt:
…`/contains), the preview appends a note —
`[Stueck 1 von 4, zerschnittenes Memo #872-#875]` ("piece 1 of 4, a memo
cut apart"). From piece 2 onward it names the head's subject too, since
that's not in the piece itself: `[Stueck 2 von 4 von "<subject>",
zerschnittenes Memo #872-#875]`. Once a piece has been edited, its
successor carries a new id far away; the note then lists the live pieces
instead of a span (`#872, #990, #874, #875`), and the subject is taken
from the live head. In that case the entry is a
fragment from the file import, the context does **not** live in it, and
the whole chain needs reading (`show("872,873,874,875")`). Why these
exist: [What the Import Broke](IMPORT.md#what-the-import-broke).

**A chain takes one of the eight slots, not several.** If more than one
piece of the same memo matches, only the best-ranked one is listed; the
others are not missing but folded in, and the span (or list) in the note is the
complete information. The freed slots are refilled from the next hits
down, so the list stays at `limit` instead of getting shorter. Pieces
are folded **before** exact hits are capped at `limit`, so a freed slot
goes to the next exact hit, not to a stem match. Before
this, 8.5 % of real questions had slots taken by sibling pieces, in one
case four of eight ([MEASUREMENTS.md](MEASUREMENTS.md#one-slot-per-chain)).

`kind="pitfall,decision"` restricts to kinds of knowledge,
`kind="all"` also lifts the chronicle's exclusion.

`tag="raumschiff-project"` restricts to one project — the usual case,
because a session almost always belongs to one project. Multiple tags are
OR-combined. **Sub-tags are included:** the tag is searched as a phrase
and the tokenizer splits on hyphens and underscores, so `tag="leuchtturm"`
also matches `leuchtturm-project`; conversely `tag="mcp-memory-server"`
does not match `mcp-memory`, because the phrase needs all three tokens in
sequence. **It is not a prefix match:** the phrase matches anywhere in the
tag, so `tag="ai"` also matches `home-ai` and `game-ai-bots`. With a short
or common tag, foreign projects can slip into the hits; check the tag in
each hit, or pick a more specific tag. `topics("ai")` counts exactly and
shows only `ai` itself, so the two can disagree. Spelling is folded as in
the text (`gedächtnis` = `gedaechtnis`). `topics()` lists which tags exist.
A tag without letters or digits (`++`, `*`) leaves the phrase empty and can
never be searched: `remember` warns when storing one, and `recall` with such
a `tag=` says so and points to `topics("++")`, which compares exactly. In a
list next to a searchable tag (`tag="hafen,++"`) it is only skipped, with a
note on top of the hits; `consolidate` reads `tag=` the same way.

The filter sits **in the MATCH query, not in the WHERE clause**. A row
filter of the form `rowid IN (SELECT …)` alongside `ORDER BY rank LIMIT n`
looks like an index to SQLite and ends up driving the query — about twenty
times the cost on the author's dataset. The rule is: no filter may drive
the query. The kind and the outdated mark are checked per hit on columns
of the entry (`e.art IN (…)`, `NOT EXISTS (… veraltet …)`); for the tag
that doesn't work, so it goes where FTS5 has indexed it anyway. Measured,
it costs 4.3 → 10.3 ms this way, a factor of 2.4 instead of 20.

The search runs in **stages**, from exact to permissive:

1. **The word sequence** — all terms as a phrase, i.e. adjacent and in
   this order. Its hits are placed ahead of the next stage's, but don't
   crowd them out.
2. **All terms** — FTS5 implicitly joins multiple words with `AND`.
3. **Any term** (`OR`) — only if stage 2 found nothing.
4. **Stem and word part** — fills whatever slots are still open.

Stage 1 exists because `AND` across separate tokens only lets BM25 score
frequency, not adjacency. With `recall("Deck 5")`, the entry with exactly
that sequence ended up at rank 7, behind entries that mention "Deck"
often and a 5 somewhere; the cap from stage 4 then pushed it entirely out
of the eight-result window. As a phrase, it's rank 1. Costs one extra FTS
query, measured at 1.1 ms per `recall`.

Stage 4 doesn't *replace* anything: word-form hits only fill slots the
exact hits leave open. Until 2026-09-15 exact hits were capped at 60 % of
the slots so that morphology would show up at all — which pushed exact
hits from ranks 6 to 8 out. Without the cap, the hit rate on 47 real
reformulation chains rose from 53 to 64 %; what the fix costs on a grown
dataset is covered in
[MEASUREMENTS.md](MEASUREMENTS.md#the-ranking-fix-corrected-twice).
The output notes which stage contributed, judged by the slots shown, not
by the candidates behind them: `(+ stem matches)` when a shown hit came from
stage 4 and holds every term in some form, `(+ hits without all of the
terms)` when a shown stage-4 hit holds only some of them — stage 4 joins
the terms with `OR`.

Whoever writes FTS5 syntax themselves (`"`, `*`, `()`, `AND`/`OR`/`NOT`)
gets exactly that and no extension. If it isn't valid FTS5 — usually a
plain question with punctuation, `Ueberblick: welche Werkzeuge?` reads as
a column filter — the same question runs through the stages as a word
sequence instead, with the note "Sonderzeichen ignoriert" (special
characters ignored). That's why you're allowed to type whole questions.
The note also stands behind "No hits for: …", so an empty result says
that the syntax was not used. Inside a phrase, `tags:` and `content:` are
text, not columns: `"tags: lighthouse"` finds the quoted line.
Single letters are dropped as noise (digits are kept). A query made only
of them runs no search at all; the answer says so and suggests quotes
(`"R"`), which do search the letter.
The hyphen deliberately does **not** count as syntax — it shows up
constantly in German questions. FTS5 rejects it inside syntax, though:
`mcp-memory NOT fts5` is invalid as written. Before falling back,
`recall` therefore tries the same query once more with every hyphenated
word quoted (`"mcp-memory" NOT fts5`), which is how the tokenizer reads
it anyway. Only if that fails too does the fallback run, and there
`AND`/`OR`/`NOT`/`NEAR` are dropped instead of being searched as words
(note: "operators ignored") — searched as a word, `NOT fts5` used to put
the excluded entry first.

On `limit`: the default is 8; a larger one mostly grows the returned
payload. The maximum is 50; above that the header says
`(limit capped at 50)` when all 50 slots are filled.

### `tag=` is a hard filter — and says so when it hurts

The tag is joined with `AND` to **every** stage of the cascade, the `OR`
fallback included. Nothing outside the project can appear among the hits.
That is what makes short questions precise inside a project, and it is
also a trap: a question about general knowledge (the machine, a tool, a
way of working), asked from inside a project session, used to come back
as eight project entries that merely share a word with it.

So when a search under `tag=` falls back to `OR`, `recall` runs the
same search once without the tag. If the best hit of that search lies
outside the project, a last line names it:

```
Ausserhalb von raumschiff-project passt besser: #812 [fallstrick] 2026-09-12 Die Shell bricht bei Umlauten im Pfad ab… (shell-fallen) - ohne marke= noch einmal probieren.
```

It is a pointer, not a ninth hit: the list itself stays inside the tag.
Often the line already is the answer and `show("812")` finishes the job.
Two simpler triggers were measured and dropped — see "A Project Tag Hides
Everything Outside It" in [MEASUREMENTS.md](MEASUREMENTS.md).

## `frage()` — removed 2026-10-01

Same search as `recall`, but with the top hit in full text and split memos
merged into one citation. It went through a trial with a criterion fixed in
advance (zero calls → remove): named in the instructions since 2026-09-25,
it was not called once in 14 sessions with 35 searches, and measured over 275
real questions it cost +10 % characters against `recall` → `show`. Its
description, 2,570 characters, was paid in every session regardless. The
source is in the git history, the measurements in `messung/`.

*Added 2026-10-04:* "paid in every session" holds for clients that load all
tool definitions up front. Claude Code was observed loading them on demand
— see "Tool Definitions Are Not Always a Fixed Cost" in
[MEASUREMENTS.md](MEASUREMENTS.md). The trial's verdict does not hang on
that sentence: zero calls was the criterion.

## `topics(tag="", limit=0, page=1, all=False)`

Counterpart to `recall`: that searches for words, this **browses**.

```
topics()                               -> which projects exist, how big, how distributed
topics("mcp-memory-server")            -> this project's 30 newest title lines
topics("mcp-memory-server", page=2)    -> the next 30
topics("mcp-memory-server", all=True)  -> the whole index, grouped by kind
```

**What's this for, when there's already a search:** `recall` only finds
what you already know to ask for. Whoever picks a project back up after
months doesn't remember the terms anymore — and needs a list first, from
which to pull up the entry. The sequence is then
`topics("project")` → `show("id")` or `recall(query, tag="project")`.

**One page, newest first.** Until 2026-10-04 the title index showed up to
40 entries *per kind*; for a project with 351 entries that was 26,506
characters before a single entry had been read. Now it is one page across
all kinds, a line with the distribution over kinds, and a last line that
counts what is missing and names the call that fetches it, with your own
`limit` in it if you set one. `limit` is the page size (default 30 for the
index, 40 rows for the board, at most 200); `page` pages the board as well.
The board ends with a line counting entries without a tag, which appear in
no row and are reachable only through `recall`. Pieces of a split memo
carry the same "part n of m" note in the title index as in `recall`.

That makes page 1 the answer to "what happened here lately" — and
nothing more. It is sorted by date, so in a large project an older entry
is not on it: of 60 randomly drawn entries from the twelve largest
projects, 18 were (the old index had 57, at two and a half times the
size). **For anything older, `recall(query, tag="project")` is the
way**, not paging.

The board without an argument also shows, incidentally, where the kind
backlog sits. As of 2026-09-15 it's almost entirely in the legacy data
(raumschiff 278, lehrling-rpg 90, atlas-kern 46); the projects since
09-11 are fully classified. So the backlog isn't growing, it's just
sitting there.

A typo in the tag gets a suggestion instead of an empty list — substring
**and** similarity, because one catches the sub-tag (`leuchtturm` →
`leuchtturm-project`) and the other catches the typo (`leuchttur`), and
neither catches the other's case.

Unlike `recall`, the **chronicle is not hidden here**: when browsing it's
the scaffolding, not the filler that drowns out every search.

## `show(ids, full=False)`

Counterpart to the preview: `show("376,481")` returns exactly those
entries in full text. Outdated ones explicitly included — whoever asks
for the id means that one too. This output also carries the chain note:
it names the neighboring ids, and that's exactly when you want them —
when you're already looking at the full text.

**About 6,000 characters per call**, in the order asked — so the id you
want most goes first. What doesn't fit comes back as a title line, with
the call that fetches it (at most ten title lines, then "... and N more";
consecutive ids in the call are written as a range like `16-100`);
`full=True` lifts the cap:

```
3 weitere verlangt, nicht gezeigt (Deckel 6000 Zeichen je Aufruf) - weiter mit zeige("481,502,77"), alles auf einmal mit voll=True:
#481 [fallstrick] 2026-09-03 …
```

The cap is per call, not per entry, because that is where the cost was:
only 5 of 1,907 entries are longer than 4,000 characters, but sixteen
ordinary ones in one call came to a median of 24,595. Three rules keep it
from cutting silently:

- The pieces of one cut-up memo are **one unit** — shown together or
  deferred together, and never truncated. The longest chain in the
  dataset (4,609 characters) is why the cap is not lower.
- The first unit is always shown, whatever its size.
- A single entry longer than the cap is the only thing ever cut
  mid-text: at a line break, with both lengths and the call for the rest.

## `classify(ids, kind)`

Sets the kind of knowledge for existing entries and reports how many are
still without a kind. Meant for doing in passing: whatever `recall`
surfaces anyway gets its kind assigned along the way.
`classify(ids, "unsorted")` undoes the classification. It never touches the
text: a wrong wording is fixed with `edit`, knowledge that has moved on is a
new entry with `remember(..., supersedes=)`.

