# Measurements

What was measured, against what, and where it did not hold up.

The measurements ran against a German memory, so tool and parameter names
here are the German ones (`zeige` = `show`, `themen` = `topics`, `marke=` =
`tag=`, …; the full list is at the top of [TOOLS.md](TOOLS.md)).

Everything here comes from one installation and one user's dataset, which
grew from about 900 to 1,900 entries while these measurements were taken —
so each section names the size it was measured at. Unless a section says
otherwise, the rule is the same throughout: the criterion is fixed before
the measurement, and **under 10 % relative difference is a tie**.

The underlying reports live in [`../messung/`](../messung/), mostly in
German:

| | |
|---|---|
| [MESSKRITERIUM.md](../messung/MESSKRITERIUM.md) | the criterion for the comparison with markdown files, fixed in writing **before** the measurement — so the result could not be argued into shape afterwards |
| [ERGEBNIS.md](../messung/ERGEBNIS.md) | server vs. a folder of markdown files: cost per answered question (2026-09-15) |
| [TOKEN-MESSUNG.md](../messung/TOKEN-MESSUNG.md) | the same comparison in real tokens, after the "3 characters per token" assumption turned out to be wrong (2026-09-16) |
| [ERGEBNIS-2026-09-25.md](../messung/ERGEBNIS-2026-09-25.md) | the comparison repeated ten days later on more than twice the questions, and the ranking figure corrected |
| [SCHEMA-BEFUND.md](../messung/SCHEMA-BEFUND.md) | what using an FTS5 index as the store actually cost, and what the rebuild did and did not fix |
| [RUECKKOPPLUNG.md](../messung/RUECKKOPPLUNG.md) | the criterion and bench for the feedback loop |
| [RANGFOLGE-2026-09-25.md](../messung/RANGFOLGE-2026-09-25.md) | eight ranking levers, eight measurements, none adopted |
| [FIXKOSTEN-AUDIT.md](../messung/FIXKOSTEN-AUDIT.md) | what the tool definitions cost per session, and what shortening them would save |

The scripts behind them are not included: they only run against the
author's own dataset, and their raw data is a verbatim transcript of real
working sessions.

## Measured

### Server vs. Markdown Files

The question that started it all: is the server worth it compared with
what Claude Code does by default — one markdown file per fact, found with
`grep`, read with `Read`? Measured as the cost of an answered question,
with real questions harvested from session transcripts, and the same
content in both forms.

| | 2026-09-15 | 2026-09-25 |
|---|---:|---:|
| real questions with a known answer | 117 from 30 sessions | 275 from 89 sessions |
| live entries | 1,171 | 1,757 |
| A: `recall` → `zeige`, characters per question | 4,152 | 4,471 |
| B: one file per fact, `grep` + `Read` | 17,428 | 22,072 |
| **B / A** | **4.2×** | **4.9×** |
| B: answer among the five files read | 66 % | 53 % |

In real tokens (2026-09-25) it is **2,359 against 11,319 per question,
4.8×**. Characters were the right proxy all along: measured on 690 tool
results, `.md` files, previews and full texts all come to 1.87–1.90
characters per token, so the factor cancels out.

**B is the naive case, on purpose, and the careful case costs more.** B
models an agent that opens the files `grep` found with `Read`, which loads
a file whole. A careful agent would read only the matching lines with a
few lines of context. That was measured on 2026-10-27, on the same 275
questions and files, with plan and criterion written before the run
(`messung/grep_kontext_2026-10-27/`). Cost is the characters of the `grep`
output per question, median, against A's 4,471:

| `grep` output | × A, realistic order¹ | × A, rule fixed in advance² | right file in the output¹ |
|---|---:|---:|---:|
| 3 lines of context (`-C 3`) | 28× | 65× | 75 % |
| matching lines only (`-C 0`) | 15× | 30× | 75 % |
| `-C 3`, cut off after 250 lines | 6× | 6× | 34 % |

¹ Narrow search first (only files that contain all terms), the broad one
(any term) only if that finds nothing — what an agent does without knowing
the answer. **Added after the run**, so it does not count for the
criterion; it is the conservative figure.
² The rule fixed in advance picked, per question, the strategy that showed
the right file, knowing which one it was. That pushed questions onto the
broad search, hence the higher cost (and 92 % right file).

A broad search over 1,756 files returns hundreds of matching lines, and
with context that is several hundred KB. So the naive B, at 22,072
characters, is the cheapest `grep` path measured. The cut-off variant looks
cheap only because it cuts the right file away in two cases out of three:
per answered question (total characters divided by questions with the
right file in the output, also added afterwards) it costs 13× A, and A
finds its answer by construction (see below), which flatters A somewhat.

Not measured: an agent that iterates — sharpens its terms, lists files
first, then reads a few — lands close to B; whether it gets below B is
open. Whether a few lines of context are enough to answer is not judged
either, only whether a line of the right file was in the output. And all
of this compares against markdown notes, not against other memory servers;
for those see the sections further down.

**The gap grew with the dataset.** A stayed flat (+7.7 %, a tie) while
the dataset grew by half, because the preview is capped at eight lines. B
grew with it, because `grep` does: 64 matching files per question in the
median, then 134. `grep` has no ranking, so whoever reads five files gets
the answer about half the time.

**For a small file it is a tie, and that tie carries no verdict.** An
earlier token measurement on three questions (2026-09-16) gave 5,846
against 22,978 tokens, 3.9× — but its first question, against a 3 KB file,
differed by 78 tokens (3.8 %), while a single entry that `zeige` was asked
for weighed 642. One id fewer and the sign would have flipped. Both paths
are the same order of magnitude when the file name already answers the
question; the server's advantage comes from file size, because `Read` does
not read partially. One question against a 188 KB project file costs
94,152 tokens.

**What this does not show: that the search is good.** It is a cost
advantage, not a quality verdict. After a `recall`, 38 % of the questions
were rephrased on 2026-09-15 and 30 % on 2026-09-25; empty answers fell
from 8.3 % to 2.0 %. And the answer on A's side is found by construction —
the gold *is* what `zeige` fetched next — so A's hit rate cannot be read
off this bench.

### Search Against `grep`

Against 898 real entries (34 memo files, paragraph by paragraph), 14
realistic questions, and 60 each of inflection and compound cases
generated from the dataset. The comparison is `grep -n` on the same
files, strictly judged.

| | `recall` | `grep -n` |
|---|---|---|
| keyword question found | 14/14 | 14/14 |
| of those, at rank 1 | 14/14 | — (unsorted) |
| whole question typed in | 14/14, rank 1 for 9/14 | 0/14 verbatim |
| return median | 4.4 KB | 13.0 KB |
| return max | 5.6 KB | 66.2 KB |
| latency | 0.6–2.0 ms | 3.3 ms |
| inflection | 42/60 | 23/60 |
| compounds | 31/60 | 57/60 |

For an open question ("tell me about project X"), the gap was bigger than
in these individual questions: 2 calls at 8.1 KB against 185 KB for
"find the file and read it whole" — a factor of 23.

### LoCoMo

2026-09-10, against the public LoCoMo dataset of English conversations,
first run, nothing tuned: **Recall@10 of 82.3 % when a session is the
unit, 45.1 % when a single dialogue turn is**, at 2.04 ms and 2.7 KB per
query. The German morphology raised the session figure from 79.4 %: its
stemmer also strips English plural and verb endings. (This was before the
English mode existed.)

The turn figure is the stricter one. A LoCoMo conversation has 19 to 32
sessions, so ten session hits already cover a third to half of it. The
script and per-question results are not part of this repository.

**Re-measured 2026-10-19** with the code of schema version 6, following the
protocol of MemPalace's published `benchmarks/locomo_bench.py` (one store
per conversation, one document per session, average recall of the evidence
sessions within the first ten): **89.8 %** in English mode, 89.7 % in
German mode, all 1,986 questions. Ingesting all 272 sessions and answering
every question took 9 seconds. The turn figure was not re-measured. The
comparison this was part of is the next section.

### Against MemPalace

Measured 2026-10-18/19 on one machine (12 cores, 7 GB RAM), MemPalace 3.11.0
from PyPI in its own environment. Both systems were driven through the
functions their MCP tools call (`tool_add_drawer`/`tool_search` for
MemPalace, with its product defaults — hybrid ranking, 800-character
chunks), no language model anywhere in the search path. MemPalace ran with
two embedding models: `minilm`, its default, and `embeddinggemma`, the one
it recommends for anything that is not English.

**Control first:** MemPalace's own benchmark script gave exactly its
published figures on this machine, 60.3 % (raw) and 88.9 % (hybrid mode,
which lives only in that script, not in the product, and is not compared
here). So the setup reproduces theirs.

Because this compares against someone else's system, it is judged by the
usual rule for retrieval benchmarks rather than by the stricter 10 % rule
used elsewhere in this document: a paired significance test, p < 0.05
(permutation test on per-question recall for LoCoMo, exact McNemar test on
hit/miss for the German questions). The rule change was made after the
first results were in, and is recorded with that note in the plan.

| | this server | MemPalace `embeddinggemma` | MemPalace `minilm` |
|---|---:|---:|---:|
| LoCoMo, Recall@10 (1,986 questions) | 89.8 % | 90.3 % (p = 0.40) | 87.2 % (p = 0.0001) |
| 178 real German questions, gold among 8 | 73.0 % | 69.1 % (p = 0.23) | 60.7 % (p = 0.0007) |
| 50 chain first questions, gold among 8 | 54.0 % | 62.0 % (p = 0.48) | 46.0 % (p = 0.42) |
| search, median | 1.8 ms | 131 ms | 55 ms |
| peak memory | 81 MB | 949 MB | 412 MB |
| ingesting 1,593 entries | 27 s | 1,269 s | 168 s |
| on disk | 6.2 MB | 23 MB | 23 MB |
| cold start to first result | 0.8 s | 3.4 s | 1.4 s |
| install, including model | 52 MB | 817 MB | 662 MB |

Against MemPalace with the multilingual model, retrieval is a tie on both
benches — no difference is significant. Against its default model, this
server finds significantly more on LoCoMo and on the German questions.

Two things keep the German row honest. The questions are real `recall`
queries whose gold answers were found with this server, which favours it;
LoCoMo has no such tilt. And the largest free choice in the setup — whether
the project tags go into MemPalace's text as a last line — mattered: with
them, MemPalace with `embeddinggemma` reached only 65.7 % and the gap looked
significant (p = 0.041). Without them it is 69.1 % and not significant. The
table shows the variant that is better for MemPalace.

**Tokens per answer**, measured 2026-10-19 on the same benches against
MemPalace with `embeddinggemma`: what the search tool hands back to the
client, counted in real tokens (calibrated against the running session,
two samples per cell, spread at most 4 %). MemPalace's search already
carries the text; this server needs `recall` and then `zeige` for the
entry. Counted on the questions where both had the gold entry in their
list:

| | this server | MemPalace | factor |
|---|---:|---:|---:|
| LoCoMo, `recall` + `zeige` of the gold entry | 1,876 | 6,204 | 3.3 |
| LoCoMo, `recall` + `zeige` of the first three | 2,459 | 6,204 | 2.5 |
| German questions, `recall` + `zeige` of the gold entry | 1,477 | 4,958 | 3.4 |
| German questions, `recall` + `zeige` of the first three | 2,830 | 4,958 | 1.8 |

All differences p = 0.0001 (paired permutation test). About half of the
gap is packaging — MemPalace's JSON carries ids, four timestamps and
scores per hit, and the hit text is only 46–54 % of it — the other half
is that it sends text for every hit. Not measured: answer quality, and
an agent that searches more than once.

### Against engram, the Official Example and mcp-memory-service

Measured 2026-10-26 against three lightweight, local memory servers, each
in its own environment and at its current release: **engram 3.6.0** (Go,
SQLite FTS5), the **official `@modelcontextprotocol/server-memory` 2.0.0**
(knowledge graph in a JSON file), and **mcp-memory-service 12.4.0** (Python,
sqlite-vec, ONNX embeddings with its default model `all-MiniLM-L6-v2`). All
four, this server included, ran as real MCP servers over stdio and were
called through their tools by the same client — the way an agent uses
them. Same benches, same rule as against MemPalace: paired significance
test, p < 0.05, each opponent judged by its **best** arm. The plan, with
the criterion, was written before the first run.

**Control first:** through this new client path, this server reproduced
its earlier figures exactly (89.8 % on LoCoMo, 72.5 % on the German
questions, read in fresh).

Where a tool offers a choice to the agent in its own description, both
settings were measured: engram's `match_mode` (default: every word must
match; or `any`), mcp-memory-service's `mode` (default `semantic`; or
`hybrid`, which adds BM25 — the plan wrongly assumed `semantic` already
did, so `hybrid` was added after the first results; it does not change
the verdict). The official example has no ranking and searches
the query as one substring; besides the plain call, it was measured with
one search per word of the question, ranked by how many words hit — an
agent doing several keyword searches. That variant is my construction, not
the product.

| | this server | engram | official example | mcp-memory-service |
|---|---:|---:|---:|---:|
| LoCoMo, Recall@10, default call | **89.8 %** | 2.7 % | 0.2 % | 51.7 % |
| LoCoMo, Recall@10, best setting | | 50.7 % (`any`) | 86.6 % (word by word) | 72.3 % (`hybrid`) |
| 178 German questions, gold among 8, best setting | **72.5 %** | 59.0 % | 64.0 % | 55.1 % |
| 50 chain first questions, gold among 8, best setting | 54.0 % | 58.0 % | 58.0 % | 66.0 % |

Against each opponent's best setting, this server finds significantly more
on LoCoMo (+39.1, +3.2 and +17.5 points, all p = 0.0001) and on the 178
German questions (p ≤ 0.014). On the 50 chain questions no difference is
significant; there the opponents are ahead.

**Why the gaps are this large — read in their source, then checked:**

- **engram** switches from its FTS5 search to a `LIKE` search **sorted by
  date, not relevance** whenever the query contains a word shorter than
  three characters. That is 1,492 of the 1,986 LoCoMo questions ("to", "a",
  "do"), but only 24 of the 178 German ones. With those short words removed
  before the call (a diagnostic arm, not counted), engram reaches **87.1 %**
  on LoCoMo — still 2.7 points behind, a significant gap — and ties on
  the German questions. **engram's actual search is in the same
  league;** most of the gap comes from that switch. Its default, every word
  must match, returns nothing for most natural questions (126 of 178 empty).
- **The official example** matches the whole query as a substring, so a
  question almost never finds anything. Asked word by word it gets close,
  at about six calls and 253 ms per question, with no ranking to speak of.
- **mcp-memory-service** rejected **29 of 272 LoCoMo sessions (11 %)** and
  11 of 1,593 German entries as semantic duplicates; what is rejected
  cannot be found. Its default model reads only the first 256 word pieces
  of a text, while a LoCoMo session has 2,783 characters in the median.
  Keyword search runs only with `mode="hybrid"`. And a plain
  `pip install mcp-memory-service` lacks `onnxruntime`, so the server
  silently falls back to "hash embeddings (reduced quality)"; it was
  measured with the `[sqlite]` extra its README's local setup implies.

**Resources** — measured on a 2-core laptop, every call through MCP, so the
times are not comparable with the MemPalace table above (direct function
calls on a 12-core machine):

| | this server | engram | official example | mcp-memory-service |
|---|---:|---:|---:|---:|
| search, median round trip | **15 ms** | 36 ms | 33 ms | 57 ms |
| peak memory of the server process | 91 MB | **37 MB** | 230 MB | 303 MB |
| ingesting 1,593 entries | 306 s | 251 s | **140 s** | 779 s |
| on disk | 6.2 MB | 18.6 MB | **1.8 MB** | 21.9 MB |
| cold start to first result | 2.4 s | **0.1 s** | 0.7 s | 3.8 s |
| install | 54 MB | 22 MB | **15 MB** (without Node.js) | 451 MB (incl. model) |

So this server is leaner in **every** respect only than mcp-memory-service.
engram, a single Go binary, is smaller, starts twenty times faster and uses
less memory; the official example is the smallest install and file. This
server searches fastest. Its slower ingest is the stemming and compound
splitting done at write time, and its cold start was measured from a
development environment.

What this does not cover: answer quality, tokens per answer, and tuned
setups — mcp-memory-service with a multilingual model, engram with titles
written by an agent (here: the first line of each text). engram and
mcp-memory-service do far more than search (sessions, timelines,
consolidation, sync); only the core all four share was compared.

### Against sabmemory, episoda-core-mcp and fellowgeek/mcp-memory

Measured 2026-12-16 to 12-18 against three more servers of the same weight
class, found by a web search that day: local, SQLite with full-text search,
stdio, no API key and no embeddings by default. **sabmemory** at `b3d46c3`
(v0.1.0, Rust), **episoda-core-mcp** at `0d667ef` (Python) and
**fellowgeek/mcp-memory** at `a50a877` (v1.0, Python), against this server
at 0.5.1. The selection was fixed before any run, in this order with
`simple-memory-mcp` fourth and `CPersona` as the reserve. Both dropped out
before measuring: simple-memory-mcp's SQLite module did not build on the
current Node.js within the 15 minutes allowed, and CPersona's recommended
setup uses vector search.

Same client, benches and pairing as in October; each opponent again judged
by its **best** arm. **Control first:** this server reproduced 89.8 % on
LoCoMo and 72.5 % on the German questions.

The arms, each giving the opponent the benefit of the doubt:

- **sabmemory** accepts at most 2,000 characters per entry, so longer
  texts were split at line breaks and the pieces mapped back to their
  entry (20 pieces fetched, deduplicated to 10 or 8 entries). Unsplit
  (`sab-lang`) was measured too. Its links between entries (`include_links`) were left out of the
  quality figures; whether they help is not measured.
- **episoda** returns at most 8 hits, so against it LoCoMo is judged at
  Recall@8 for both.
- **fellowgeek** requires every word of the query to match. Besides the
  plain call, it was asked word by word and ranked by how many words hit —
  my construction, as with the official example in October.

**The rule is stricter than in October.** A paired test is still run
(permutation test for LoCoMo, exact McNemar for the German questions),
but the verdict follows the size: **under 10 % relative difference is a
tie**, however small p is. With 1,986 questions a two-point gap is
significant and still not large enough to call either side better. Read
by the October rule, sabmemory would win on LoCoMo, episoda at Recall@8,
and this server against fellowgeek on both benches.

| | this server | sabmemory | episoda | fellowgeek, word by word |
|---|---:|---:|---:|---:|
| LoCoMo, Recall@10 (1,986 questions) | 89.8 % | 92.2 % (p = 0.0001) | 89.2 % (p = 0.19) | 86.3 % (p = 0.0001) |
| LoCoMo, Recall@8 (against episoda) | 87.5 % | | 89.2 % (p = 0.0007) | |
| 178 real German questions, gold among 8 | 72.5 % | 68.5 % (p = 0.14) | 68.0 % (p = 0.12) | 66.3 % (p = 0.04) |
| 50 chain first questions, gold among 8 | 52.0 % | 64.0 % (p = 0.07) | 62.0 % (p = 0.06) | 64.0 % (p = 0.07) |

fellowgeek with the whole question, the way the product is called, found
13.7 % on LoCoMo and 12.9 % on the German questions.

**Retrieval quality is a tie.** Every difference on the questions is under
10 % (relative to this server's figure): sabmemory +2.7 % on LoCoMo, episoda +1.9 % at Recall@8, fellowgeek
word by word −3.9 %, and on the German questions this server is 5.5 to
8.6 % ahead. The one place over 10 % is the **chains**, where all three
opponents are 19 to 23 % ahead. With 50 chains that is not significant
(p = 0.06 to 0.07), so it is a lean towards the opponents and not a
result; this server was behind on the chains in October as well.

**Where sabmemory's two points come from** — measured, not guessed: a copy
of its real source with four switches, each off on its own, the control
reproducing its hit lists exactly. Without its Porter stemmer in the index
it drops 1.8 points (p = 0.0003). Stop-word removal (−0.1) and field
weights (±0.0) do nothing; requiring every word drops it to 12.6 %. The
counter-test here: putting stems into one OR query ranked by FTS5, as
sabmemory does, raised this server from 89.8 % to 91.6 % on LoCoMo.

**That change was not adopted.** Four further series tried to keep the
gain without the cost. On English LoCoMo every variant gained 1.4 to 1.8
points, about 2 % and so a tie. Three of them (stems and exact words ranked
equally; the same with the phrase and all-words stages kept; the first four
slots reserved for exact hits) lost up to 9 questions on the German
questions or on 260 real questions from working sessions, more than the
one the rule fixed beforehand allowed, and the slot variant also searched 19 %
slower. The fourth used stems only when the server runs in English, so the
German results stayed identical by construction. On a second, independent
English bench (LongMemEval_S, 470 questions) it gained 0.44 points
(p = 0.18): a tie, so the LoCoMo gain did not repeat. The code stays as it
is.

**Old entries.** episoda multiplies its ranking by `exp(-0.05 × days since
last access)` and lowers an entry's importance after 30 days without
access. The main run stores everything within minutes and cannot see that,
so a second bench backdated the stored entries on the German questions:
ages spread evenly over 0 to 365 days, and a stress case with only the
gold entries 180 days old.

| gold among 8 | all new | ages 0–365 days | gold 180 days old |
|---|---:|---:|---:|
| episoda | 68.0 % | 17.4 % (p < 0.0001) | 1.1 % (p < 0.0001) |
| sabmemory | 68.5 % | 68.5 % | 68.5 % |
| this server | 72.5 % | 72.5 % | 72.5 % |

sabmemory and this server return identical hit lists at every age. This
shows that the effect exists in episoda, not how large it is in daily use:
the age distributions are my choice, and episoda refreshes entries that
are retrieved.

**Tokens per answer**, counted on the questions where both had the gold
entry, as in October: this server needs `recall` and then `zeige`, the
others return text with every hit.

| factor (opponent ÷ this server) | German, reading gold / first three | LoCoMo, reading gold / first three |
|---|---:|---:|
| sabmemory, default (with links) | 14.9 / 10.9 | 10.8 / 8.5 |
| sabmemory without links | 4.5 / 3.3 | 6.2 / 4.9 |
| episoda | 2.7 / 2.0 | 5.7 / 4.5 |

Measured in characters and converted with the ratio calibrated in
October, not recalibrated for the other servers' output formats. At
±30 % for that ratio the smallest factor, 2.0, would lie between 1.4 and
2.9. An agent that reads more than about six to nine entries in full
would come close to the others; that is not measured.

**Resources**, on the same 2-core laptop as in October, through MCP:

| | this server | sabmemory | episoda | fellowgeek |
|---|---:|---:|---:|---:|
| search, median round trip | 16 ms | 937 ms (unsplit: 354 ms) | 306 ms | 11.6 ms (word by word: 326 ms) |
| ingesting 1,593 entries | 389 s | about 11 hours | **219 s** | 228 s |
| peak memory of the server process | 93 MB | 33 MB | **28 MB** | 102 MB |
| on disk | 6.4 MB | **5.5 MB** | 10.0 MB | 9.6 MB |
| cold start to first result | 2.1 s | 0.54 s | **0.37 s** | 1.5 s |
| install | 106 MB | **4.2 MB** (binary) | 11.6 MB | 103 MB |

sabmemory's times were partly taken while other runs were going; the
order of magnitude of its ingest stands. This server searches fastest
except fellowgeek's plain call, which finds only 12.9 % on the German
questions, and it is not the lightest: memory, cold
start and install size are higher than sabmemory's and episoda's.

What this does not cover: answer quality, an agent that searches more
than once, sabmemory's links, and the maintenance tools of all four
(duplicate hints, superseding, checks). The German bench was built with
this server and leans its way; LoCoMo does not. The scripts and the full
report (in German) are not part of this repository.

### Preview vs. Full Text

14 realistic questions against 984 entries, 5 runs each after warm-up:

| | median | max | total | latency |
|---|---|---|---|---|
| before (full text, everything) | 4,217 B | 8,771 B | 61.6 KB | 1.0 ms |
| after (preview) | 1,250 B | 1,430 B | 16.9 KB | 6.7 ms |
| after (full, without chronicle) | 4,375 B | 8,771 B | 59.9 KB | 6.6 ms |

**The 73 % saving comes entirely from the preview, not from the chronicle
filter.** The filter doesn't make the return smaller — the freed-up slots
fill with the next hit. It changes *what's* in there, not *how much*.
Both were measured separately, because the intuitive expectation ("fewer
entries = smaller return") is wrong.

The `max` value is also notable: the preview is capped at 1,430 B, the
full text isn't. That makes the worst case calculable.

**The 6.7 ms is almost entirely the chronicle probe.** A first draft had
it run the full search cascade with ranking: 29.6 ms, i.e. 21 ms just for
a number in the header. A positive filter (`rowid IN`, only 103 of 984
entries) forces FTS5 to scan far more hits to fill `LIMIT 8`. As a
`count(*)` without `ORDER BY rank`, the same piece of information costs
0.3 ms.

An intermediate finding that nearly triggered a wrong optimization: the
subquery itself was never the problem. Measured on its own, it costs
0.03 ms, with and without an index, as a parameter and as a literal. Only
a measurement *per query inside* `recall` showed that the expensive
queries were the probe's, not the search's.


### The Feedback Loop

Test bench: **164 questions with a known answer**, drawn from 1,013 real
tool calls across 30 sessions. 117 of them worked on the first try in
production (the answer is whatever `zeige` fetched right after); 47 did not
and were rephrased (the answer is what the chain ended up fetching, so it
does not come from the search itself and cannot be circular).

The replay is **time-ordered** — sessions by their first timestamp, calls by
line number — and a pair is stored only *after* the question it comes from
has been scored. A pair can therefore only ever help a later question.

Four mechanisms, the 2×2 of what is stored against how it is looked up,
plus the baseline:

| Arm | Hit rate | Expected chars | Fired | Misfired | Gained | Lost |
|---|---|---|---|---|---|---|
| A: today | 73 % | 3,218 | – | – | – | – |
| B1 narrow / exact | 77 % | 2,895 | 21 | 0 | 8 | 0 |
| B2 narrow / fuzzy | 77 % | 2,934 | 40 | 8 | 8 | 1 |
| B3 broad / fuzzy | 82 % | 2,565 | 100 | 19 | 21 | 5 |
| **B4 broad / exact** | **84 %** | **2,450** | 68 | **0** | 19 | **0** |

"Expected chars" is first-round output plus the probability of failing times
6,592 characters — the measured median cost of a rescue chain. It matters
because 55 % of the total cost of a search sits in the failures, not in the
payload.

Re-run against the **built** server rather than the simulation, replaying
the same stream end to end: 84 %, −23 %, 19 gained, 0 lost — the build
reproduces the bench.

**Poisoning.** With artificially wrong pairs injected at rate p, B4 survives
p = 10 % (−23 %, one loss), is barely ahead at 25 % and behind the baseline
at 50 %. The fuzzy arm breaks at 25 % already. The *real* poison arm — the
five chains the harvester rejects as changes of subject, fed in anyway —
moves nothing on any arm, but with 5 pairs out of 169 it is far too small to
show damage. That is reported as an underpowered measurement, not as an
acquittal of the relevance guard.

**What this cannot show:** whether the loop helps questions that were never
asked. The bench only knows the 265 real queries, and inventing questions is
ruled out — they would be invented by the same system that is being
measured.

### The Ranking Fix, Corrected Twice

A one-line ranking fix, found by measuring where real search sessions had
failed, raises the hit rate on 47 real reformulation chains from
**53 % to 64 %**. Until 2026-09-21 the README gave **64 % → 77 %**. Two
things were wrong with that figure, and they are wrong in different ways
([ERGEBNIS-2026-09-25.md](../messung/ERGEBNIS-2026-09-25.md)).

The **numbers** were too high because the hit count scanned the output for
any `#id`, which also catches the `[[#1234]]` cross-references *inside*
another hit's title line. That was a counting bug and it was there from the
first run; on the original dataset, counted strictly, the pair is
49 % → 68 %.

The **claim that the fix was free** was true when it was written and is not
true any more. Re-run against the 2026-09-15 snapshot, the fix *gains* 3 of
the 117 questions that already worked; against today's, 29 % more entries
later, it *loses* 3. Net over both sets: +12 of 164 then, +2 of 164 now. More
entries mean more competition for the same eight slots, and this fix spends
part of that budget on morphological variants — so its value shrinks as the
dataset grows. The direction still holds; the margin is thinner than
published, and getting thinner.

### One Slot per Chain

258 entries are pieces of memos the import cut apart (110 chains). When
several pieces of one chain ranked among the eight hits, they said the
same thing and took slots other entries needed. Since 2026-09-25 the
best-ranked piece stays, the rest are folded in, and the cascade fetches
up to twice `limit` candidates to refill the freed slots.

Criterion, fixed beforehand: this is a bug fix, not a ranking lever, so
the measurement had to rule out harm, not justify a gain — anything under
10 % counts as unchanged. 260 real questions with a gold answer, a fresh
copy of the live dataset, `marke=` set, feedback loop off, `limit=8`; the
comparison arm is the same source with the fix disabled at two lines.

| | before | after |
|---|---|---|
| questions with slots taken by sibling pieces | 8.5 % | 0.0 % |
| gold at rank 1 | 39.6 % | 39.6 % |
| gold among the 8 | 81.2 % | 80.0 % |
| characters | — | +0.2 % |
| latency (median of 5 alternating runs) | 1.88 ms | 2.01 ms (+6.8 %) |

No number went up, and that is not an objection — a bug fix does not need
a gain. The −1.4 % among the 8 are an artifact of the measure: in all
three lost questions the gold was a *second* piece of a chain whose first
piece was listed. Counting "gold or a sibling of its chain", it is 81.2 %
either way. A single run's latency swung between +5 and +16 %, hence the
median.

### One Spelling for Umlauts

German has two spellings for the same word: "Blättern" and "Blaettern".
The FTS5 tokenizer folds "ä" to "a", not to "ae", so the two never met.
14.4 % of real queries contain an umlaut or "ß". Since schema version 6
(2026-10-18) the index holds one spelling: ä/ae → a, ö/oe → o, ü/ue → u,
ß → ss, computed by SQLite itself in two generated columns, so it cannot
drift; what is shown stays the original text.

The first attempt did it on the query side instead — each term as
`("Blättern" OR "Blaettern")` — and was dropped: bm25 rates each variant
by its own rarity, so a stray "LOEVE" outranked the common "LÖVE" of the
entry asked for, and four questions lost their rank-1 hit to an unrelated
entry. In the index there is only one term with one rarity.

Measured on a copy of a 2,141-entry dataset, 178 real questions with a gold
answer (each question counted once), feedback loop off, `limit=8`; the
comparison arm is the same source with the switch off:

| | off | on |
|---|---|---|
| real questions, gold at rank 1 | 43.3 % | 42.7 % |
| real questions, gold among the 8 | 83.1 % | 83.1 % |
| first questions of chains, gold among the 8 (50) | 68.0 % | 66.0 % |
| 42 real questions, rewritten into the other spelling: among the 8 | 81.0 % | **88.1 %** |
| latency (median of 5 alternating runs) | 3.52 ms | 3.60 ms (+2.2 %) |

The same 42 questions in their original spelling reach 88.1 % — the
rebuild recovers the whole loss. The criterion fixed beforehand asked for
+10 %, and that was set badly: the gain cannot exceed the loss, and the
loss was 3 of 42 questions, so +8.8 % was the ceiling. By the letter of
the plan the change failed; it is in because it is a bug fix with no
measured harm, the same footing as one slot per chain. The small loss also
says the gap rarely bites: a median query carries five terms, and the
others usually find the entry anyway.

Opening a schema-5 database rebuilds it once (7.8 s on 2,141 entries, file
size unchanged). A guest connection opens read-only and does not migrate:
after an update, guests are turned away until a regular session on that
machine has opened the database once. Server processes still running the
old code have to be restarted — they would set the schema version back.

**Schema version 7 (0.5.1)** fixed a side effect of this folding: it ran
before the stemmer and ate the `e` of an ending, so "Steuern" no longer
met "Steuer" and "issues" no longer met "issue"; in English "AES" folded
to "as". The stemmer now runs first, the ae/oe/ue part is German only. On
the 2,141-entry copy, 275 real questions with gold, feedback loop off,
`limit=8`, 0.5.0 against 0.5.1 on separate copies: gold among the 8 in
**180 of 275 both times** (three ranks moved, no question won or lost;
criterion fixed beforehand: at most one question fewer). On the copy's
30,637 German words the new rules join 98 pairs of forms that did not meet
before ("neu"/"neuen", "Steuer"/"Steuern", "Dauer"/"dauern") and separate
none. The price is a class the gold run did not catch: with "ue" also
read as letters, every word on -auer meets the verb on -auen, which
0.5.0 kept apart: "Trauer"/"trauen", "Schauer"/"schauen",
"Brauer"/"brauen", "Bauer"/"Bau", "sauer"/"Sau". They are not word
families. Dropping the letter reading after a vowel with only "r" behind
it would split them, but also "Dauer"/"dauern" and "Steuer"/"Steuern",
the pairs the change is for; so it stays as it is. Rebuilding a schema-6
file takes 13.2 s there (the gold run's 12.6 s started from a schema-5
copy, 12.7 s in a separate run).

**Decomposed characters (0.5.1, same rebuild).** Text written with
combining marks (NFD, as macOS file names and some PDFs deliver it) is
composed before it is stored, stemmed or asked, and old entries are
rewritten once (see DESIGN.md, "One Unicode spelling"). Criteria fixed
beforehand: gold among the 8 not below 179 of 275, no new false hit among
the pairs that must stay apart, rebuild under 20 s, recall and file size
at most 10 % worse. Measured against the commit before:

| | before | after |
|---|---|---|
| 31 pairs that should meet, one side decomposed (German and English) | 2 | **31** |
| 25 pairs that must stay apart: false hits | 14 | 1 |
| gold among the 8 / at rank 1 (275 questions) | 180 / 68 | 180 / 68 |
| rebuild 6 → 7, median of 3 alternating runs | 13.68 s | 13.82 s |
| recall, median over the 275 questions | 7.43 ms | 7.45 ms |
| file size after the rebuild | 8,957,952 B | 8,957,952 B |

The 14 false hits before were fragments: "Bla" and "tter" found
"Blätter", "rich" found "Zürich". The one that remains is new for
decomposed text and unavoidable: "Bon" finds "Böen", because the folding
turns "öe" into "o". Composed text has always behaved that way (the same
pairs written composed score 31 and 1 on the old code), and behaving like
composed text is the goal. The dataset cannot test the rule beyond that:
one of its 2,141 entries holds a decomposed character ("ergänzt"). Its
text was rewritten canonically equivalent, its two stem fragments became
one stem, nothing else changed and no question moved. The gain is in the
pairs, not in the gold run.

**Long word parts (0.5.1, same rebuild).** The dictionary for compound
splitting took words of 5 to 12 letters; it now takes up to 20, and a
word whose split contains a long part keeps the split with short parts
too (see DESIGN.md). Same criteria as above, plus: at most 10 % wrong
splits in a sample of 40 drawn by position, and no more than 1 % of the
existing connections lost. Measured against the commit before, on the
dataset's own dictionary:

| | before | after |
|---|---|---|
| dictionary | 18,253 words | 23,107 words |
| words split / connections (word, part) | 3,855 / 7,768 | 3,928 / 7,946 |
| connections lost | | 0 |
| 30 pairs that should meet (26 long parts, 4 that held before) | 4 | **21** |
| 24 pairs that must stay apart: false hits | 0 | 1 |
| gold among the 8 / at rank 1 (275 questions) | 180 / 68 | 179 / 68 |
| rebuild 6 → 7, median of 3 alternating runs | 13.63 s | 8.11 s |
| recall, median over the 275 questions | 7.44 ms | 7.49 ms |
| file size after the rebuild | 8,957,952 B | 9,072,640 B (+1.3 %) |
| deriving one entry on save (median of 60 entries) | 2.24 ms | 2.35 ms |

In the sample of 40 changed words every boundary is right
(`abhaengigkeit` + `freiheit`, `konfiguration` + `datei`,
`treffer` + `wahrscheinlichkeit`); in all 104 one is wrong,
`verbindungsfehl` + `schlag`, from a word cut off at a line break. That
is also the one false hit among the pairs ("Schlag" finds
"Verbindungsfehlschlag"). It could only be avoided by dropping the long
reading wherever a short one exists, which would give up 31 of the 104
words. Of the nine pairs that still do not meet, six have a first part
that sits in the dictionary with its linking letter (`schnittstellen`,
`quantisierungs`, `plausibilitaets`) and three a second part under five
letters (`Baum`, `Wert`, `Ton`). Both limits are older than this change.

The gold run lost one question and won none, which the criterion counts
as a tie: for a five-term question ending in "Konfiguration" five entries
with a `Konfigurations…` compound now enter as word-part hits, ahead of
the stem hits, and push the gold from rank 8 to beyond it. Only two of
the 275 result lists changed at all. So the gain is in what a single
long word finds, and the price is the one the cascade already pays for
short parts: in a question of several terms, a word-part hit on one of
them comes before a stem hit. Without the second split the change would
have cost 56 existing connections (0.7 %).

The rebuild got faster although it does more: profiling it for this
change showed that it copied the whole dictionary once per entry
(`vokab | own words`). With the larger dictionary that took the rebuild
from 13.6 to 17.3 s; now the copy is made only when an entry's words are
missing, which after refilling the dictionary is never.

**An inflected last part (0.5.1, tried and dropped).** This rule was in
0.5.1 until the final check and was taken out before the release (the
final check is at the end of this part); the numbers stay as the record.
A compound that did not split at all could end in a known word of at
least 7 letters plus `n`, `e`, `s`, `en` or `es`. Same criteria. Two wider versions
were measured first and dropped; the numbers are against the commit
before, on the dataset's own dictionary:

| | before | wide: base form also beside a known inflected part | narrow, base from 5 letters | **narrow, base from 7 letters (in)** |
|---|---|---|---|---|
| 30 pairs that should meet | 0 | 26 | 4 | 4 |
| 20 pairs that must stay apart: false hits | 0 | **12** | 2 | 0 |
| words newly split / connections added | | 154 / 1,220 | 154 / 345 | 90 / 207 |
| wrong among the newly split words | | not judged | 4 of 40 sampled, **21 of all 164** | 2 of 40 sampled, 3 of all 100 |
| connections lost | | 0 | 0 | 0 |
| gold among the 8 / at rank 1 | 179 / 68 | 179 / 68 | | 179 / 68 |

The wide version is the one that would make "Karte" find
"Speicherkarten", and it did not cost a gold question. It fails on the
pairs chosen against it: "Stelle" found "sicherstellen" and
"bereitstellen", "Falle" found "zusammenfallen", "Weise" found
"zurückweisen", "Reife" found "Zusatzreifen", "schade" found
"Wasserschaden", "Theme" found "Hauptthemen". Without parts of speech a
verb on `-n` cannot be told from a plural, and the rule says: when in
doubt, do not join. The narrow version with a 5-letter base then split
"Fallstricke" (14 entries of the dataset) into `falls` + `trick`,
"thematische" into `thema` + `tisch` and "Regeneration" into `regen` +
`ratio`; in the sample that was exactly the 10 % the criterion allows,
over all 164 words 12.8 %. With 7 letters the two sampled errors and the
third in the full list are one word family: `durchschreiten`,
`überschreiten` (→ `schreit`) and `grundlegendes` (→ `legende`).

What is in therefore reaches little: of the 30 pairs it joins the four
whose inflected form the dataset does not know on its own
("Katalysator"/"Reaktorkatalysatoren", "Zustand"/"Gefechtszustandes",
"Konfiguration"/"Netzwerkkonfigurationen",
"Geschwindigkeit"/"Sturmgeschwindigkeiten"); 22 have a last part like
`karten` or `dateien` that is a dictionary word already, and four are the
announced limits (`-se`, umlaut plural, `-er`). Rebuild 8.31 → 8.33 s,
recall 7.46 → 7.50 ms, file size unchanged. 10 of the 275 result lists
changed in the places below the gold, the gold's own rank in none (an
earlier version of this section said no list changed; an independent
check counted the 10, and the measurement files show them). An
independent check of 16 pairs that should meet and 18 that must stay
apart found all 16 meeting (0 before) and 2 new false hits:
"Mandarin" finds "Dosenmandarine" and "Legende" finds "grundlegendes".
Both are the error class of the 3 wrong splits above, a known word plus
an ending that makes a different word, and no base length avoids it
(`mandarin` has eight letters). The base length is the free parameter here, and the
result depends on it: 5, 6, 7 and 8 letters give 21 of 164, 10 of 133,
3 of 100 and 0 of 72 wrong splits. It was set after seeing the errors at
5, so the 3 % is a fit to this dataset and not a prediction for another
one.

**The ending has to fit (review of the above, also dropped).** A second
check found the error class easy to hit on purpose (below), so the rule
was made to ask the base form's own ending which inflection it takes (no
word list). Against the state before, through `recall` with
a fresh file per pair: the two earlier lists of the checks 19 + 15 of 22 +
17 meeting instead of 20 + 15, false hits 3 of 16 and 0 of 18 instead of
15 and 11; a new list of 27 + 25 pairs, the pairs that must stay apart
chosen against the classes, 22 of 27 meeting instead of 27 and 2 of 25
false hits instead of 21. What is lost is lost on purpose: the dative
plural after `-el`/`-er` and after other consonants (`Dockercontainern`,
`Prüfberichten`, `Folgeproblemen`). The 5 false hits left were: a noun on `-e` plus `n` that is also the verb
(`Schraube`/`zusammenschrauben`, `Schleife`/`Messerschleifen`,
`Schlinge`/`herunterschlingen`) and a noun made from an adjective
(`konstant`/`Federkonstanten`, `senkrecht`/`Mittelsenkrechte`). On the
dataset nothing is newly split; 32 of 8,153 word-part connections are
lost (0.39 %), 6 of them the wrong `schreit` and `legende` splits, the
rest correct ones such as `kettengliedern` → `glieder`. Gold among the 8
179 → 179, at rank 1 68 → 68, none of the 275 lists changed. Rebuild
12.01 → 10.19 s (median of 3 alternating rounds, the first rounds ran
slower for both), recall 7.54 → 7.57 ms, file size unchanged.

**Final check: dropped.** The criterion was fixed before the first
measurement: at least 40 % of the pairs that should meet, at most 10 %
false hits among the pairs that must stay apart, every false hit of a
kind already named, gold at least 179. An independent check with fresh
lists (41 + 31 pairs, chosen against the classes, through `recall` with a
fresh file per pair) found 31 of 41 meeting (0 before the rule) but 18 of
31 false hits (0 before), all of them new. 13 of the 18 are the named
kind, a noun on `-e` plus `n` that is also the verb, and it hit every
such pair tested ("Stütze"/"unterstützen", "Scheide"/"unterscheiden",
"Brücke"/"überbrücken"). Without that group 5 of 18 remain (28 %), still
far over 10 %, so the result does not hang on how the lists were drawn.
The other five: participles that make nouns
("abgeordnet"/"Bundestagsabgeordnete", "beauftragt", "gefangen"),
"Dividend"/"Aktiendividende", and one kind that had not been named:
a noun whose plural is `-en` that is also a verb with it
("Wirtschaft"/"herunterwirtschaften"). Gold 179 of 275 with and without
the rule, 68 at rank 1, so the gold showed neither use nor harm. Two of
four conditions failed clearly, so the rule was taken out (`zerlege` is
again what it was before it). The same lists against the end state:
0 of 41 meeting, 0 of 31 false hits. The figure "5 among 59" above
understated how easy the named kind is to hit; the final check found
13 of 13. The gap stays and is named in DESIGN.md.

**German derivations and "sicher" (0.5.1, same rebuild).** A word on
`-ig` or `-lich` gets further stems beside its old one, and `sicher`
keeps its `er` (see DESIGN.md). Same criteria, with the sample of 40
drawn from the word pairs that newly share a stem. Measured against the
commit before; the middle column is the Snowball way, measured and
dropped, and the table shows the first version that went in (one second
stem for every form):

| | before | noun also loses `-ig`/`-lich` | **second stem for the adjective or verb (in)** |
|---|---|---|---|
| 34 pairs that should meet | 11 | 34 | **34** |
| 27 pairs that must stay apart: false hits | 4 | **14** | 0 |
| dataset, 30,780 German words: pairs newly sharing a stem | | 242 | 201 |
| pairs separated | | 4 | 4 |
| wrong in the sample of 40 new pairs | | not judged | 0 |
| gold among the 8 / at rank 1 | 179 / 68 | | 179 / 68 |
| rebuild 6 → 7, median of 3 alternating runs | 8.33 s | | 8.51 s |
| recall, median over the 275 questions | 7.50 ms | | 7.50 ms |
| file size after the rebuild | 9,072,640 B | | 9,121,792 B (+0.5 %) |

The four false hits before were "sich" against "sicher", "sichere",
"sicheren" and "sichern"; they are also the four separated pairs, the
only ones of 16,416. The 14 of the dropped version are inherited ones:
"abhängig" already meets "Abhang", "zuständig" meets "Zustand", "häufig"
meets "Haufen", "flüssig" meets "Fluss", and a noun that falls to the
same short stem as its adjective meets them all. With two stems the
adjective keeps its old (partly false) friends, and the noun gets only
the adjective. The new pairs in the sample are all of one kind:
"abhängig"/"Abhängigkeit", "häufig"/"Häufigkeit",
"bestätigen"/"Bestätigung", "veröffentlichen"/"Veröffentlichung",
"zuverlässig"/"Zuverlässigkeit", "sicher"/"Sicherungen". The English
stemmer is untouched (0 of 3,199 words changed). No result list of the
275 questions changed, so here too the gain shows in the pairs only.
Not solved, and the same kind of gap: a verb on `-ern` does not meet its
noun on `-erung` (`ändern` → `and`, `Änderung` → `ander`), and `andere`
falls to `and` as well, the English word.

That first version did not hold. An independent check chose 20 pairs of
its own against the rule and found 3 new false hits the pairs above had
missed: "billig" found "Billigung", "kundig" found "Kündigung",
"steinig" found "Steinigung" — an adjective on `-ig` and a noun on
`-igung` from a verb that is a different word today. Its 16 changed
result lists (above: "none") were real as well; the gold's rank moved in
none. So the rule was narrowed, with the criterion for the narrower
version fixed before measuring it: no false hit that the first version
did not have, none of the three left, no pair lost that met before
except at most 1 % of the 201 new ones, no first stem changed, and the
four general criteria. Three arms, each the real source with one
replacement; the one that went in gives the adjective and its noun on
`-keit` a stem of their own (`abhangigkeit`), and the stem of the noun on
`-ung` (`bestatig`) only to a form on `-en`, the one that can be a verb.
Against the commit before K4 (the inflected last part still in), on fresh
files through `recall`:

| | before K4 | first version | **narrowed (in)** |
|---|---|---|---|
| independent check: 21 pairs that should meet | 2 | 17 | **17** |
| independent check: 20 pairs that must stay apart, false hits | 2 | 5 | **2** (both old: "lustig"/"Lust", "richtig"/"Richter") |
| 34 + 27 pairs above (stems) | 11, 4 false | 34, 0 false | **34, 0 false** |
| 28 + 30 pairs against the `-igung` rule (stems) | 0, 4 false | 28, 26 false | 25, 7 false |
| 17 + 33 pairs against the narrowed rule (`recall`) | 2, 9 false | 17, 22 false | 12, 13 false |
| dataset: pairs newly sharing a stem / separated | | 201 / 4 | 199 / 4 |
| wrong in the sample of 40 new pairs | | 0 | 1 ("fertigen"/"Fertigkeit") |
| first stems changed (30,780 words) | | 6 (`sicher`) | 6 (`sicher`) |
| gold among the 8 / at rank 1 | 179 / 68 | 179 / 68 | 179 / 68 |
| rebuild 6 → 7, median of 3 alternating runs | 8.54 s | | 8.49 s |
| recall, median over the 275 questions | 7.52 ms | | 7.67 ms (+2.1 %) |
| file size after the rebuild | 9,072,640 B | 9,121,792 B | 9,166,848 B (+1.0 %) |

What remains is two classes, both named in DESIGN.md and neither
separable without parts of speech. Of the 7 false hits in the third row
three are new against the state before K4, all "fertig"/"Fertigkeit"
(the noun on `-keit` is a different word). Of the 13 in the fourth row
four are new, all an adjective on `-en` that reads as a verb:
"billigen", "kundigen", "steinigen", "massigen" (with umlauts folded,
"Mäßigung"); the other nine were there before K4 ("nötig"/"Nötigung"
falls to one stem already). The price against the first version is
forms the narrowed rule does not count as verbs: "Verteidiger",
"Beschleuniger", "Reinigern" and "ich bestätige" no longer meet their
noun on `-ung` (2 of the 201 dataset pairs, both "Verteidiger"); none of
them met before K4. 12 of the 275 result lists differ from the first
version and 26 from the state before K4; the gold moved in one question,
from rank 4 to 3 (a question the set holds twice).

A second independent check (27 + 27 pairs through `recall`, fresh file
per pair) found 26 of 27 meeting instead of 2 and 5 false hits instead
of 3. One new false hit had gone unnamed: "massig" (bulky) and
"massigen" meet "Mäßigkeit". With umlauts folded "massig" is "mäßig"
and carries its own `-keit` stem `massigkeit`, in every form, not only
on `-en`. It is named now in the code, in DESIGN.md and in the test;
it cannot be lifted without giving up the folding. The same check found
the K3 class easy to hit on purpose: 11 false hits among 18 pairs
chosen against it ("Tablett"/"Schmerztablette",
"Verbund"/"internetverbunden"), against 3 wrong splits of 100 on the
dataset; with the ending fitted to the base form, 5 of 59, and in the
final check 18 of 31, after which the rule was dropped (see above).

**The three that stay, together** (decomposed characters, long word
parts, derivations), the end state against the state before them, on
fresh copies after the inflected last part was taken out: gold among the
8 in 179 of 275 instead of 180 (the one question lost to the long word
parts, none won), at rank 1 68 both times; rebuild of a schema-6 file
13.50 → 8.47 s (median of 3 alternating runs), recall 7.76 → 7.60 ms
(-2.1 %, within the noise of the runs), file 8,957,952 → 9,158,656 B
(+2.2 %). 27 of the 275 result lists changed, the gold's rank in two
questions: the lost one, and one that the set holds twice, from rank 4
to 3. Against the state with the rule still in:
gold unchanged, 7 lists changed below the gold, 8 fewer entries with
word parts (1,827 → 1,819). A file created and filled by 0.5.0, German and English,
reaches this state in one step on the first call of its owner; a
`frugal-memory-nachziehen --dry-run` afterwards finds nothing to change.
The gold run did not improve with any of the four, the dropped one
included. It could hardly
have: its questions are those of past sessions, asked in the words the
entries were written in, and the stem and word-part stage only fills
slots the exact stages leave open. What the three changes buy is in the
pairs: a word asked in another form than it was stored in.

### The Cascade Against Plain OR

Measured 2026-10-04, prompted by a comparison with another memory tool whose
bare FTS5 search, once its queries were rewritten to `OR`, came out level
with this one. The question: do the stages in front of `OR` — word
sequence and all-terms — earn their place?

Criterion, fixed beforehand: under 10 % relative difference is a tie, per
row. Same 260 real questions with a gold answer as above, a fresh copy of
the live dataset (1,903 entries), feedback loop off, `limit=8`. One copy of
the real `memory_server.py` with one switch inside `_kaskade_roh`; index,
tokenizer, filter, tag clause and chain folding are identical in every arm.

| | with `marke=` R@1 | R@8 | without `marke=` R@1 | R@8 |
|---|---|---|---|---|
| cascade as shipped | 35.8 % | 80.8 % | 24.6 % | 66.9 % |
| without stem / word part | 35.8 % | 76.2 % | 24.6 % | 61.5 % |
| `OR` only, ranked by BM25 | 35.4 % | 80.8 % | 27.7 % | 72.3 % |

With `marke=` set — the usual case — plain `OR` is a tie on both measures,
and the two arms differ in one question each way. Without it, `OR` is ahead:
+12.5 % at rank 1, which is over the threshold, +8.0 % among the eight,
which is not; 15 questions only `OR` finds, one only the cascade. The
all-terms stage fills slots with entries that happen to contain every word.

Stem and word part look like they carry 12 to 14 questions (the second row,
one-sided: none are found only without them). But `OR` plus that stage gives
exactly the numbers of `OR` alone — `OR` fills the eight slots itself, and
morphology only ever fills free ones. What it contributes in the shipped
cascade is what all-terms left empty.

A rebuild was then measured as real source against real source: word
sequence first, then `OR`, the all-terms stage removed.

| | R@1 | R@8 |
|---|---|---|
| 260 questions, with `marke=` | 35.8 → 36.2 % | 80.8 → 81.2 % |
| 260 questions, without | 24.6 → 25.0 % | 67.3 → 70.0 % |
| 81 reformulation chains, with `marke=` | 32.1 → 32.1 % | 66.7 → 66.7 % |
| 81 reformulation chains, without | 9.9 → 9.9 % | 54.3 → 56.8 % |

Every row is a tie. The lead of plain `OR` at rank 1 is gone, because the
word sequence that goes first pushes the best `OR` hit down; removing that
precedence would bring back the "Deck 5" failure it was built for. The
rebuild was not adopted: one stage less code is not a result. (The baseline
without `marke=` reads 67.3 here and 66.9 above — the copy was drawn again
with one more entry in it.)

**What this does not show:** that morphology is dispensable. The gold comes
from the cascade's own operation — what was fetched is what it had shown —
so questions in an inflected form that never hit are not on the bench. And
R@8 does not see the case the word-sequence stage exists for. The scripts
are, like the others, not part of this repository.

### Tool Definitions Are Not Always a Fixed Cost

The fixed-cost figures in `messung/` count the tool definitions as paid in
every session before the first question. On 2026-10-04 a fresh Claude Code
session reported 635 tokens for the tools of **all** connected MCP servers
together (190 tools, marked "loaded on-demand"), and 1.4k after `recall`,
`themen` and `zeige` had been used: the client lists names and fetches a
definition when the tool is first needed. The eight definitions, 9,019
characters, are then a cost per tool used, not per session.

In that session the five calls returned 40,569 characters, 26,815 of them
one `themen` title index of a project with 351 entries. A shortened set of
definitions (4,998 characters, every caller-facing rule kept) would have
saved 1,534 characters there, under 4 % of what the results cost. It was
measured and not adopted. Whether a client loads up front or on demand is
the client's choice, so the per-session figures remain right for those that
load everything; the token counts above are the client's own estimate.

### Capping `themen` and `zeige`

2026-10-04, against 1,907 live entries, read-only. The occasion was the
session above: "everything about project P01" (351 entries) returned a
title index of 26,506 characters and then sixteen full texts. `recall`
had been capped at eight previews for weeks; these two returned whatever
was asked for.

Criterion, fixed beforehand: characters returned by the real tool
functions; under 10 % difference is a tie. The one free parameter is
*which* sixteen entries `zeige` fetches — so not one selection but 200
random draws with a fixed seed, plus the sixteen newest.

| call | before | after | |
|---|---|---|---|
| `themen("P01")` | 26,506 | 4,599 | −83 % |
| `zeige`, 16 ids, random, median (range) | 24,595 (17,391–33,617) | 8,106 (5,025–9,083) | −67 % |
| `zeige`, the 16 newest | 18,865 | 8,521 | −55 % |

**Those percentages are the caps themselves, not a finding** — 30 titles
instead of up to 280, 6,000 characters instead of 24,000. The counter-test
is the caller who fetches the rest anyway: all sixteen full texts then cost
30,580 characters over five calls instead of 24,595 in one (+24 %). The
cap only pays if title lines are enough to choose from. So the real
question is whether an answer still arrives in the *first* call.

**Does it?** Gold entries drawn at random per project (22 projects, fixed
seed), one question each, then the usual path with the real functions:
`recall(question, marke=project)` → `zeige(all eight hits in rank order)`
— the worst case for the cap. "Answered" means the gold entry is in the
full-text part of the first `zeige`; the comparison is the same call with
`voll=True`.

| | run 1: keyword questions | run 2: project-work questions |
|---|---|---|
| questions (gold outside the chronicle) | 158 | 110 |
| words per question | 3.2 | 7.6 |
| question words found verbatim in the gold's title line | 60 % | 4 % |
| found by `recall` | 153 (97 %) | 106 (96 %) |
| gold at rank 1 | 135 | 96 |
| in the first `zeige`, uncapped | 153 | 106 |
| in the first `zeige`, capped | 150 | 106 |
| lost to the cap | 3 (ranks 5, 7, 8) | 0 |
| `zeige` over 8 hits, characters | 6,843 → 4,897 (−28 %) | 8,274 → 5,461 (−34 %) |
| `zeige` over the best 3, characters | 3,001 → 2,948 (−2 %) | 3,307 → 3,216 (−3 %) |

Run 1 was too easy — its questions were close to the title lines — and
was repeated as run 2 with questions written from the point of view of
someone who has the problem, not the solution. The result did not move.
The cap is harmless on this path because `recall` puts the entry among
the first three hits almost every time and the first block holds a median
of four full texts.

Replaying the 411 real `zeige` calls from 151 earlier sessions against
today's dataset says the same from the other side: 332 (81 %) pass
uncapped — the median call asks for three ids — and the total shrinks by
16 %.

**What the cap on `themen` costs.** Whether the gold's title line is in
the output at all, old code (from the previous commit, loaded as a second
module) against page 1 of the new:

| projects | gold | old: in the index | old: characters | page 1: in the index | page 1: characters |
|---|---|---|---|---|---|
| the 12 largest (44–351 entries) | 60 | 57 | 10,211 | 18 | 3,999 (−61 %) |
| the 10 smallest (8–31 entries) | 50 | 50 | 1,730 | 50 | 1,952 (+13 %) |

Page 1 is sorted by date and the gold was drawn uniformly over age, so in
a large project it is rarely there. That is not a defect to tune away but
a change of purpose: page 1 answers "what happened lately", and older
knowledge is reached through `recall`. The 13 % that small projects now
cost *more* — each line carries its kind — is a known regression, left
open.

Limits: questions were written by a language model that had seen the
entry; run 2's are longer than real ones (median of 591 real `recall`
queries: 5 words), and more words give a term search more to hold on to.
Five to eight questions per project carry no comparison between projects.
The values 30 and 6,000 are set, not measured. The scripts, questions and
gold sets are not part of this repository.

### A Project Tag Hides Everything Outside It

Same day, same setup. The question was whether the tool is a project
memory or a general one. First the dataset: 1,664 of 1,907 live entries
carry one of the 22 tags of a project with a folder, 113 belong to other
projects, 130 (7 %) are general — the machine, tools, hosting, ways of
working. That last sorting was done by hand over tag prefixes.

Then one dial: the same questions with and without `marke=`. And a third
set, 40 gold entries drawn from the general 130, questions paraphrased as
strictly as in run 2.

| | project, with `marke=` | same questions, without | general knowledge, without |
|---|---|---|---|
| questions | 110 | 110 | 40 |
| found | 106 (96 %) | 103 (94 %) | 37 (92 %) |
| gold at rank 1 | 96 (87 %) | 93 (85 %) | 34 (85 %) |

All three are a tie. **The search does not treat general entries worse
than project entries.** The filter does matter for short questions: with
the 3.2-word questions of run 1, 97 % are found with `marke=` and 85 %
without — twelve points, above the threshold.

The weak point is elsewhere. A session working in a project asks with
that project's tag, and the tag is joined with `AND` to every stage of
the cascade. The 40 general questions, asked once under each of the 22
project tags:

| | without `marke=` | under a project tag |
|---|---|---|
| gold found | 37 of 40 (92 %) | **0 of 880** |
| empty answer — `recall` itself suggests dropping the tag | — | 107 (12 %) |
| project hits, marked as `OR` fallback | — | 729 (83 %) |
| project hits, no mark at all | — | 44 (5 %) |

Zero is by construction, not a sampling result. What the measurement adds
is the second half: in 88 % of the cases the session gets a full list
that looks like an answer.

Three ways of saying so were compared with one switch in the real code.
The hint should appear when the answer lies outside the tag (880 cases)
and stay away when it lies inside (the project questions, asked under
their own tag):

| trigger | appears when it should | names the gold itself | false alarm, long questions (110) | false alarm, short questions (158) |
|---|---|---|---|---|
| plain text on every `OR` fallback | 729 (83 %) | 0 | 102 (93 %) | 52 (33 %) |
| on `OR` fallback, only if the best hit *without* the tag lies outside; that hit is named | 726 (82 %) | 614 (70 %) | 8 (7 %) | 25 (16 %) |
| the same probe on every search with a tag | 770 (88 %) | 653 (74 %) | 9 (8 %) | 30 (19 %) |

The first was the obvious fix and had already been agreed on. It
discriminates nothing: long questions fall back to `OR` almost always, so
the hint appeared on project questions *more* often than where it
belonged. The second is what was built. Together with the empty answers
it covers 833 of the 880 (95 %), and in 70 % the named line already is
the entry sought — a `zeige` instead of a second `recall`. It costs one
more query on that path (14 → 23 ms) and 18 % more characters there; a
project question under its own tag is unchanged (+1 %). The third buys
six points for a second query in every tagged search and was left out.

Limits: the 880 cases are 40 questions times 22 tags, not 880 independent
questions. With shorter real questions the share of unmarked project hits
— the 5 % no trigger reaches — is probably larger. A false alarm here is
one line pointing at another project's entry, not a wrong answer. And how
often a project session actually asks for general knowledge was not
measured at all.

## Limitations

- **`grep` beats it at compounds** (57/60 vs. 31/60). That's not a defect,
  it's the flip side of ranking: substring search only hits that number
  by returning *everything*. A trigram table was built and discarded
  again — it only reaches 60/60 at 200 hits and a 29.6 KB return, is
  worse than the dictionary approach at 10 hits, and triples the index.
- **Language mixing** — not solvable in the tool, but solvable by the
  caller. Term search never finds an English-written memo via a German
  question. That needs meaning instead of word overlap, and FTS5 doesn't
  have that. The rule therefore lives with the caller — in the context
  file or the shipped [skill](../skills/frugal-memory/SKILL.md) — instead of
  the code: **if the German phrasing turns up nothing, ask the same question
  with English terms — and vice versa.** In both directions, the gap is
  mirror-symmetric.

  This isn't a stopgap for a missing vector store, it's the last stage of
  the search cascade `recall` already runs internally (word sequence →
  exact → OR → stem/word part) — it just sits where a language model that
  can translate already happens to be. Rebuilding it would mean
  replicating, inside the tool, what the caller can already do. The gain
  over embeddings isn't just the saved index: afterward, the history
  shows **which** terms were tried. A vector search only shows that
  something matched, never why — and that removes exactly the
  traceability the rest of the project worked hard to earn.
- **A project tag hides everything outside it.** `marke=` is a hard
  filter, so a session working in a project does not see general
  knowledge unless it asks without the tag. `recall` now points at the
  better match outside in most such cases, but not in all (95 % of those
  measured), and the caller still has to follow the pointer. The tool is
  project-bound in how it is used, not in what the search can find.
- **Has to be invoked.** An always-loaded context file sits there
  passively; this tool doesn't, and a search that is never called finds
  nothing. Hence the pointer in the context file ("you reach your memory
  via `recall`") and the [skill](../skills/frugal-memory/SKILL.md) with the
  working rules. The skill is itself loaded on demand; whether an agent
  picks it up without being told has not been measured.
- ~~`remember` loads the split dictionary from the index on every call; at
  ~900 entries that's around 30 ms. Grows with the dataset.~~ **Fixed on
  2026-09-15**: `zerlege` now only asks for substrings of the word being
  split, so only those get fetched (`kandidaten` says which). Measured at
  1315 entries: 18.5 -> 0.04 ms, and flat instead of linear: at
  200/800/3200 entries, 0.46/0.45/0.45 ms, where the old path needed
  0.20/0.72/2.77 ms. `remember` overall: 23.3 -> 3.8 ms.
- **The preview exposes what the full text used to hide:** fragments from
  the paragraph-by-paragraph import ("easily revisable.", "- no server
  component."). As a title line they're obviously worthless; in full
  text they looked substantial. That's not a new bug, just one made
  visible. Cleared out on 2026-09-14: 32 pieces hidden via `vergessen()`,
  of the single-line entries under 150 characters, 40 -> 8 remained. Each
  was checked individually — where it's a heading, the body sits next to
  it as its own entry; where it's a sentence fragment, the head sits with
  the predecessor; so nothing gets lost. A length threshold alone
  couldn't have decided this: the densest entries are also among the
  short ones.
- **The chronicle probe undercounts.** It only counts using the first
  search stage (all terms), not stem and word part. Better to under-report
  than raise a false alarm — whoever wants the exact number uses
  `art="alle"`.

