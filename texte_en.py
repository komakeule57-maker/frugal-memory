"""English messages - the default since 0.3.0 (MEMORY_LANG=en, or unset).

Key = the German template as it stands in memory_server.py (gettext style),
value = the English template with the same {placeholders}. A missing key
falls back to German; test_memory.py checks that none is missing and that
the placeholders match.

Tool and parameter names in the messages are the ENGLISH ones (show, topics,
kind=, tag=, supersedes=) - see werkzeuge_en.py.
"""

TEXTE_EN = {
    # --- remember
    "Fehler: 'text' ist leer - nichts gespeichert.":
        "Error: 'text' is empty - nothing stored.",
    "Fehler: {exc} - nichts gespeichert.":
        "Error: {exc} - nothing stored.",
    "Fehler: genau eine Art, nicht {n} ({arten}) - nichts gespeichert. Gehoert der Text zu mehreren, sind es mehrere Eintraege.":
        "Error: exactly one kind, not {n} ({arten}) - nothing stored. If the text belongs to several, make it several entries.",
    "Fehler beim Speichern: {exc} - nichts gespeichert.":
        "Error while storing: {exc} - nothing stored.",
    "Gespeichert #{id} [{ts}] als {art}":
        "Stored #{id} [{ts}] as {art}",
    "Ohne Art gespeichert. Bitte art= setzen, sonst ist der Eintrag nur ueber die Volltextsuche zu finden: {arten}.":
        "Stored without a kind. Please set kind=, otherwise the entry is only reachable via full-text search: {arten}.",
    "Als veraltet markiert: {ids}":
        "Marked as superseded: {ids}",
    "Aehnliche Eintraege - pruefen, ob einer davon ersetzt gehoert:":
        "Similar entries - check whether one of them should be superseded:",
    "Ueberschneidung":
        "overlap",
    ", Zahlen {alt} -> {neu}":
        ", numbers {alt} -> {neu}",
    ", Widerspruch?": ", contradiction?",
    ", Fortschritt?": ", progress?",
    ", unabhaengig?": ", independent?",
    "  (die Vermerke mit ? sind die Einschaetzung eines kleinen Sprachmodells, kein Befund - selbst nachsehen)":
        "  (the notes marked ? are a small language model's guess, not a finding - check yourself)",
    "Eintrag ist {n} Zeichen lang, mehr als {grenze}. recall gibt ganze Eintraege zurueck - lieber zwei daraus machen.":
        "Entry is {n} characters long, more than {grenze}. recall returns whole entries - better make two of it.",
    "Faengt mit einem Datum an: das ist meist Chronik plus Wissen in einem Absatz. Die Chronik als art=verlauf trennen haelt die Suche sauber.":
        "Starts with a date: that is usually history plus knowledge in one paragraph. Splitting the history off as kind=history keeps search clean.",
    "Marke '{m}' ist ein Art-Wort. Die Marke sagt WO, die Art WELCHE SORTE - dafuer ist art= da.":
        "Tag '{m}' is a kind word. The tag says WHERE, the kind says WHAT SORT - that is what kind= is for.",
    "Marke '{m}' traegt erst {n} {wort} - dem Bestand bekannt ist: {nah}. Dieselbe Sache?":
        "Tag '{m}' has only {n} {wort} so far - known tags: {nah}. Same thing?",
    "Neue Marke '{m}' - dem Bestand schon bekannt ist: {nah}. Dieselbe Sache?":
        "New tag '{m}' - already known: {nah}. Same thing?",
    "Neue Marke '{m}' - bisher traegt sie kein Eintrag.":
        "New tag '{m}' - no entry carries it yet.",
    "Eintrag": "entry",
    "Eintraege": "entries",
    # --- kinds, ids, chains
    "Unbekannte Art: {unbekannt}. Moeglich: {moeglich}, {unsortiert}, alle.":
        "Unknown kind: {unbekannt}. Possible: {moeglich}, {unsortiert}, all.",
    "Unbekannte Art: {unbekannt}. Moeglich: {moeglich}.":
        "Unknown kind: {unbekannt}. Possible: {moeglich}.",
    "'{stueck}' ist keine Nummer - erwartet z.B. \"12, 34\", \"#12\", \"{name}#12\" oder \"3-7\" - nichts getan.":
        "'{stueck}' is not an id - expected e.g. \"12, 34\", \"#12\", \"{name}#12\" or \"3-7\" - nothing done.",
    "'{stueck}' ist kein Bereich (erst die kleinere Nummer, nur zwei Enden; ein Datum?) - nichts getan.":
        "'{stueck}' is not a range (smaller id first, two ends only; a date?) - nothing done.",
    "Fehler: genau eine Nummer, nicht {n} - nichts geaendert.":
        "Error: exactly one id, not {n} - nothing changed.",
    "{fremd}#{zahl} gehoert zum Gedaechtnis '{fremd}', dieses hier heisst '{name}'. Dieselbe Nummer bezeichnet hier einen anderen Eintrag - nichts getan.":
        "{fremd}#{zahl} belongs to memory '{fremd}', this one is '{name}'. The same number means a different entry here - nothing done.",
    " [Stueck {nr} von {anzahl}, zerschnittenes Memo {glieder}]":
        " [part {nr} of {anzahl}, split memo {glieder}]",
    ' [Stueck {nr} von {anzahl} von "{betreff}", zerschnittenes Memo {glieder}]':
        ' [part {nr} of {anzahl} of "{betreff}", split memo {glieder}]',
    " [VERALTET: {grund}": " [SUPERSEDED: {grund}",
    " [VERALTET, ersetzt durch #{durch}]": " [SUPERSEDED, replaced by #{durch}]",
    " [VERALTET]": " [SUPERSEDED]",
    ", ersetzt durch #{durch}": ", replaced by #{durch}",
    "veraltet": "superseded",
    # --- schema
    "{was} steht auf Schemastand {stand}, dieser Server erwartet {soll}. Ein Gast migriert nicht. {wo} muss der Server auf {version} aktualisiert sein und dort einmal ein Werkzeug aufrufen (etwa recall), oder dort nachziehen.py{schalter} laufen (als Paket installiert frugal-memory-nachziehen{schalter}) - der Start einer Sitzung allein genuegt nicht. Dann wieder hier.":
        "{was} is at schema version {stand}, this server expects {soll}. A guest does not migrate. {wo}, the server must be updated to {version} and call a tool there once (recall, say), or run nachziehen.py{schalter} there (installed as a package: frugal-memory-nachziehen{schalter}) - starting a session alone is not enough. Then come back.",
    "{was} ist in der Rechnung {alt} gebaut, dieser Gast erwartet {soll}. Ein Gast baut nicht um. {wo} einmal ein Werkzeug aufrufen (etwa recall) oder nachziehen.py{schalter} laufen lassen (als Paket installiert frugal-memory-nachziehen{schalter}). Dann wieder hier.":
        "{was} is built in the {alt} rules, this guest expects {soll}. A guest does not rebuild. {wo}, call a tool once (recall, say) or run nachziehen.py{schalter} (installed as a package: frugal-memory-nachziehen{schalter}). Then come back.",
    "Gedaechtnis '{name}'": "Memory '{name}'",
    "Auf {name}": "On {name}",
    "Auf dem Rechner des Archivs": "On the archive's machine",
    "Gedaechtnis '{name}' steht auf Schemastand {stand}, dieser Gast kennt nur bis {soll}: die Datei wurde mit neuerem Code benutzt. Den Code, mit dem der Gast startet, aktualisieren, dann wieder hier.":
        "Memory '{name}' is at schema version {stand}, this guest only knows up to {soll}: the file was used with newer code. Update the code the guest starts with, then come back.",
    "Gedaechtnis '{name}' laesst sich nicht oeffnen: {pfad} ({fehler}) - nichts getan. Stimmt der Pfad, und ist die Datei bzw. ihr Ordner lesbar und beschreibbar?":
        "Memory '{name}' cannot be opened: {pfad} ({fehler}) - nothing done. Is the path right, and are the file and its folder readable and writable?",
    "Gedaechtnis '{name}' laesst sich nicht lesen: {fehler} - nichts getan.{hinweis}":
        "Memory '{name}' cannot be read: {fehler} - nothing done.{hinweis}",
    " Auch ein Gast braucht Schreibrecht im Ordner der Datei, SQLite legt dort -shm und -wal an.":
        " A guest, too, needs write access to the file's folder; SQLite creates -shm and -wal there.",
    "Diese Datenbank steht auf Schemastand {stand}. Die Stufen davor sind mit Stand 5 entfallen - es gab keine Datenbank mehr, die sie braucht. Mit einem Checkout vor dem Umbau auf Stand 4 bringen, dann hier weiter.":
        "This database is at schema version {stand}. Migrations below 5 were removed. Bring it to version 4 with an older checkout first, then continue here.",
    "Dieses Gedaechtnis": "This memory",
    "Dieses Archiv": "This archive",
    " --archiv": " --archive",
    "{was} ist in Sprache '{alt}' angelegt, der Server laeuft mit MEMORY_LANG='{neu}'. Die Stammsuche wuerde lautlos driften - nichts getan. Entweder MEMORY_LANG={alt} setzen, oder mit MEMORY_LANG={neu} einmal nachziehen.py{schalter} laufen lassen, als Paket installiert frugal-memory-nachziehen{schalter} (Sicherungskopie vorher).":
        "{was} was built in language '{alt}', the server runs with MEMORY_LANG='{neu}'. Stem search would silently drift - nothing done. Either set MEMORY_LANG={alt}, or run nachziehen.py{schalter} once with MEMORY_LANG={neu}, installed as a package frugal-memory-nachziehen{schalter} (make a backup first).",
    "{was} ist inzwischen auf Sprache '{alt}' umgestellt, der Server folgt der Datei nur beim Start und laeuft noch mit '{neu}' - nichts getan. Den Server (die Sitzung) neu starten.":
        "{was} has since been switched to language '{alt}'; the server follows the file only at startup and still runs with '{neu}' - nothing done. Restart the server (the session).",
    "{was} ist in Sprache '{alt}' angelegt, der Gast laeuft mit MEMORY_LANG='{neu}' - nichts getan. Ein Gast stellt die Datei nicht um: MEMORY_LANG={alt} setzen oder weglassen.":
        "{was} was built in language '{alt}', the guest runs with MEMORY_LANG='{neu}' - nothing done. A guest does not convert the file: set MEMORY_LANG={alt} or leave it unset.",
    # --- Start
    "frugal-memory: MEMORY_LANG='{wert}' ist unbekannt (gilt: en, de) - behandelt wie nicht gesetzt, Sprache jetzt '{sprache}'.\n":
        "frugal-memory: MEMORY_LANG='{wert}' is unknown (valid: en, de) - treated as unset, language now '{sprache}'.\n",
    "frugal-memory: MEMORY_TOOLS_OFF gilt im Messbuch nicht - alle Werkzeuge bleiben.\n":
        "frugal-memory: MEMORY_TOOLS_OFF does not apply to the lab notebook - all tools stay.\n",
    "frugal-memory: MEMORY_TOOLS_OFF nennt unbekannte Werkzeuge ({unbekannt}) - uebergangen. Namen durch Komma trennen: {namen}.\n":
        "frugal-memory: MEMORY_TOOLS_OFF names unknown tools ({unbekannt}) - ignored. Separate names with commas: {namen}.\n",
    "frugal-memory: MEMORY_TOOLS_OFF laesst keine Werkzeuge uebrig - der Server bietet nichts an.\n":
        "frugal-memory: MEMORY_TOOLS_OFF leaves no tools - the server offers nothing.\n",
    # --- nachziehen.py
    "Sprache: {sprache}": "Language: {sprache}",
    "Unicode: {n} Eintraege von zerlegter in zusammengesetzte Schreibweise gebracht (derselbe Text)":
        "Unicode: {n} entries rewritten from decomposed to composed form (the same text)",
    "Stammindex in der Rechnung {alt} statt {neu}: er wird fuer alle {n} Eintraege neu gerechnet.":
        "Stem index computed as {alt} instead of {neu}: it is recomputed for all {n} entries.",
    "Woerterbuch: {n} Woerter": "Word directory: {n} words",
    "Abgeleitete Spalten: beim Umbau fuer alle {n} Eintraege neu gerechnet":
        "Derived columns: recomputed for all {n} entries in the rebuild",
    "Abgeleitete Spalten: {n} Eintraege weichen ab": "Derived columns: {n} entries differ",
    "Marken im Verzeichnis: {n}": "Tags in the directory: {n}",
    ", neu: {marken}": ", new: {marken}",
    ", entfallen: {marken}": ", dropped: {marken}",
    "Zerschnittene Memos: {n} Kettenglieder (unveraendert)":
        "Split memos: {n} chain links (unchanged)",
    "{schalter}: nichts geschrieben.": "{schalter}: nothing written.",
    "Geschrieben.": "Written.",
    "Keine Datenbank unter {pfad} - nichts getan.": "No database at {pfad} - nothing done.",
    "frugal-memory-import: nur ein Ordner auf einmal, nicht {n} ({ordner}) - nichts importiert.":
        "frugal-memory-import: only one folder at a time, not {n} ({ordner}) - nothing imported.",
    # --- consolidate
    "Fehler: {exc}": "Error: {exc}",
    "Fehler: schwelle muss zwischen 0 und 1 liegen, nicht {schwelle} - nichts verglichen.":
        "Error: threshold must be between 0 and 1, not {schwelle} - nothing compared.",
    "Fehler: ein NUL-Zeichen in der Marke - nichts getan.":
        "Error: a NUL character in the tag - nothing done.",
    "Zu wenige Eintraege fuer einen Vergleich.":
        "Too few entries to compare.",
    "{n} Eintraege geprueft ({paare} Paare verglichen) - nichts ueber {schwelle:.0%} Uebereinstimmung.":
        "{n} entries checked ({paare} pairs compared) - nothing above {schwelle:.0%} similarity.",
    "{n} Eintraege, {paare} Paare verglichen, {gruppen} Gruppe(n) ab {schwelle:.0%} Uebereinstimmung:":
        "{n} entries, {paare} pairs compared, {gruppen} group(s) at {schwelle:.0%} similarity or more:",
    "\nGruppe ({n} Eintraege, bis {beste:.0%} deckungsgleich):":
        "\nGroup ({n} entries, up to {beste:.0%} identical):",
    "  ... und {m} weitere dieser Gruppe": "  ... and {m} more in this group",
    '\nZum Verdichten: neuen Eintrag schreiben und die alten per remember(..., ersetzt="...") abloesen.':
        '\nTo consolidate: write a new entry and supersede the old ones via remember(..., supersedes="...").',
    # --- check
    "Kein Faktencheck-Modul vorhanden (faktencheck.py fehlt oder ist fehlerhaft: {fehler}).":
        "No fact-check module available (faktencheck.py is missing or broken: {fehler}).",
    'Fehler: mindestens zwei Ids noetig, z.B. pruefe("249,255").':
        'Error: at least two ids needed, e.g. check("249,255").',
    "Zu wenige vorhandene Eintraege: {ids} gibt es nicht.":
        "Too few existing entries: {ids} do not exist.",
    "Faktencheck nicht moeglich: {exc}":
        "Fact check not possible: {exc}",
    "Kein Urteil - der Faktencheck ist {zustand}. Am Memory selbst aendert das nichts; einrichten: docs/FACTCHECK.md.":
        "No verdict - the fact check is {zustand}. The memory itself is unaffected; setup: docs/FACTCHECK.md.",
    "Kein Urteil - keine verwertbare Antwort ({zustand}). Am Memory selbst aendert das nichts.":
        "No verdict - no usable answer ({zustand}). The memory itself is unaffected.",
    "#{a} <-> #{b}: als Notiz zeichengleich, nicht beurteilbar - entweder Dublette (dann verdichten), oder der Unterschied steckt jenseits der ersten {maxz} Zeichen und das Modell sieht ihn nicht":
        "#{a} <-> #{b}: identical as a note, cannot be judged - either a duplicate (then consolidate), or the difference lies beyond the first {maxz} characters and the model does not see it",
    "... und {k} weitere zeichengleiche Paare": "... and {k} more identical pairs",
    "{k} Paar(e) nicht gefragt (Deckel bei {deckel} Paaren je Aufruf), als naechstes #{a} <-> #{b}":
        "{k} pair(s) not asked (cap of {deckel} pairs per call), next up #{a} <-> #{b}",
    "#{a} <-> #{b}: uneinig - {hin} in der einen, {her} in der anderen Richtung":
        "#{a} <-> #{b}: disputed - {hin} in one direction, {her} in the other",
    "#{a} <-> #{b}: {urteil}, aber nur eine Richtung geprueft - unbestaetigt":
        "#{a} <-> #{b}: {urteil}, but only one direction checked - unconfirmed",
    "#{a} <-> #{b}: kein Urteil": "#{a} <-> #{b}: no verdict",
    "Nicht vorhanden: {ids}": "Not found: {ids}",
    "Einschaetzung eines kleinen Sprachmodells, kein Befund - selbst nachsehen.":
        "A small language model's guess, not a finding - check yourself.",
    # --- forget / classify
    "Keine passenden Ids gefunden - nichts geaendert.":
        "No matching ids found - nothing changed.",
    "Wieder sichtbar: {ids}": "Visible again: {ids}",
    "#{id} war durch #{durch} abgeloest - beide gelten jetzt. "
    "Soll nur #{id} gelten: vergessen(\"{durch}\").":
        "#{id} was superseded by #{durch} - both count now. "
        "If only #{id} should: forget(\"{durch}\").",
    "#{id} war durch #{durch} abgeloest; #{durch} ist dafuer jetzt ausgeblendet.":
        "#{id} was superseded by #{durch}; #{durch} is now hidden in exchange.",
    "#{id} war durch #{durch} abgeloest; #{durch} ist selbst veraltet.":
        "#{id} was superseded by #{durch}; #{durch} is itself superseded.",
    "Nicht veraltet: {ids}": "Not superseded: {ids}",
    "Fehler: genau eine Art angeben. Moeglich: {arten}, {unsortiert} (nimmt die Einordnung zurueck).":
        "Error: give exactly one kind. Possible: {arten}, {unsortiert} (undoes the classification).",
    "Fehler: keine Id angegeben.": "Error: no id given.",
    " (nicht gefunden: {ids})": " (not found: {ids})",
    "Fehler: ersetzt= nennt {ids}, die es nicht gibt - nichts gespeichert. Nummer pruefen oder ersetzt= weglassen.":
        "Error: supersedes= names {ids}, which do not exist - nothing stored. Check the id or leave supersedes= out.",
    "{n} lebende Eintraege, keiner traegt eine Marke. Suchen per recall(query); kuenftig beim Speichern tags= setzen.":
        "{n} live entries, none of them has a tag. Search with recall(query); set tags= when storing from now on.",
    "Der Bereich #{von}-#{bis} umfasst mehr als {n} Nummern - nichts getan. Kleiner fassen oder einzeln nennen.":
        "The range #{von}-#{bis} spans more than {n} ids - nothing done. Narrow it or list the ids.",
    "\nNoch {n} Eintraege ohne Art.": "\n{n} entries still without a kind.",
    # --- recall
    "Fehler: 'query' ist leer.": "Error: 'query' is empty.",
    'Ungueltige Suchanfrage: {fehler}\nTipp: Sonderzeichen in doppelte Anfuehrungszeichen setzen, z.B. recall(query=\'"C++"\'). Operatoren: AND, OR, NOT, praefix*, "phrase".':
        'Invalid query: {fehler}\nTip: put special characters in double quotes, e.g. recall(query=\'"C++"\'). Operators: AND, OR, NOT, prefix*, "phrase".',
    "Keine Treffer fuer: {query}{in_marke}": "No hits for: {query}{in_marke}",
    ' - Einzelbuchstaben werden nicht gesucht, in Anfuehrungszeichen setzen: "{b}"':
        ' - single letters are not searched, put them in quotes: "{b}"',
    " (limit auf 50 gekappt)": " (limit capped at 50)",
    " - ohne marke= noch einmal probieren, die Marke koennte anders heissen (themen()).":
        " - try again without tag=, the tag may be spelled differently (topics()).",
    ' - aber {n} in der ausgeblendeten Chronik. art="verlauf" holt sie.':
        ' - but {n} in the hidden history. kind="history" shows them.',
    "{n} Treffer fuer '{query}'{in_marke}{hinweis}":
        "{n} hits for '{query}'{in_marke}{hinweis}",
    "1 Treffer fuer '{query}'{in_marke}{hinweis}":
        "1 hit for '{query}'{in_marke}{hinweis}",
    ', {n} in der Chronik ausgeblendet (art="verlauf")':
        ', {n} hidden in history (kind="history")',
    ' - Vorschau, Volltext per voll=True':
        ' - preview, full text via full=True',
    ' - Volltext bis {deckel} Zeichen, die letzten {n} als Vorschau':
        ' - full text up to {deckel} characters, the last {n} as preview',
    ' - Vorschau, Volltext per zeige("{ids}")':
        ' - preview, full text via show("{ids}")',
    ' - Volltext bis {deckel} Zeichen, die letzten {n} als Vorschau: zeige("{ids}")':
        ' - full text up to {deckel} characters, the last {n} as preview: show("{ids}")',
    "#{zahl} ist keine gueltige Nummer.": "#{zahl} is not a valid number.",
    "Das installierte mcp-SDK {v} ist intern umgebaut ({exc}). frugal-memory {eigen} "
    "laeuft mit mcp 2.2 bis 2.x - bitte diese Version installieren oder frugal-memory "
    "aktualisieren.":
        "The installed mcp SDK {v} has changed internally ({exc}). frugal-memory {eigen} "
        "runs with mcp 2.2 to 2.x - please install that version or update frugal-memory.",
    "Diese Datenbank steht auf Schemastand {stand}, dieser Server kennt nur bis {soll}. Sie wurde mit neuerem Code benutzt - den Server aktualisieren, dann wieder hier.":
        "This database is at schema version {stand}, this server only knows up to {soll}. It was used with newer code - update the server, then come back.",
    " (+ schon einmal so gesucht)": " (+ searched like this before)",
    " (ODER - kein Eintrag enthaelt alle Begriffe)":
        " (OR - no entry contains all terms)",
    " (+ Stamm-/Wortteiltreffer)": " (+ stem matches)",
    " (+ Treffer, die nicht alle Begriffe enthalten)": " (+ hits without all of the terms)",
    # --- topics
    "Das Gedaechtnis ist leer.": "The memory is empty.",
    '{marken} Marken ueber {n} lebende Eintraege. Titelindex eines Projekts per themen("<marke>"), darin suchen per recall(query, marke="<marke>").':
        '{marken} tags over {n} live entries. Title index of a project via topics("<tag>"), search in it via recall(query, tag="<tag>").',
    "Marke": "Tag",
    "ges.": "total",
    "... und {rest} weitere Marken mit weniger Eintraegen (limit= erhoeht).":
        "... and {rest} more tags with fewer entries (raise limit=).",
    "... und {rest} weitere Marken mit weniger Eintraegen - themen({mit_limit}seite={naechste}).":
        "... and {rest} more tags with fewer entries - topics({mit_limit}page={naechste}).",
    "Seite {seite} gibt es nicht - {marken} Marken sind {seiten} Seite(n).":
        "There is no page {seite} - {marken} tags make {seiten} page(s).",
    "{n} Eintraege ohne Marke, nur per recall(query) zu finden.":
        "{n} entries without a tag, reachable only via recall(query).",
    " Gemeint vielleicht: {nah}?": " Did you mean: {nah}?",
    "Keine Eintraege unter der Marke {marke}.{hinweis} Alle Marken: themen().":
        "No entries under the tag {marke}.{hinweis} All tags: topics().",
    '{n} Eintraege unter {marken} - suchen per recall(query, marke="{erste}").':
        '{n} entries under {marken} - search via recall(query, tag="{erste}").',
    '{n} Eintraege unter {marken} - Volltext per zeige("<id>"), suchen per recall(query, marke="{erste}").':
        '{n} entries under {marken} - full text via show("<id>"), search via recall(query, tag="{erste}").',
    # --- show
    "\nAusserhalb von {marke} passt besser: {zeile} - ohne marke= noch einmal probieren.":
        "\nOutside {marke} fits better: {zeile} - try again without tag=.",
    '\n[... gekuerzt: {schnitt} von {ganz} Zeichen gezeigt]':
        '\n[... cut: {schnitt} of {ganz} characters shown]',
    '\n[... gekuerzt: {schnitt} von {ganz} Zeichen gezeigt - ganz per zeige("{rid}", voll=True)]':
        '\n[... cut: {schnitt} of {ganz} characters shown - all of it via show("{rid}", full=True)]',
    " (Sonderzeichen ignoriert - keine gueltige FTS5-Syntax)":
        " (punctuation ignored - not valid FTS5 syntax)",
    " (Sonderzeichen und Operatoren ignoriert - keine gueltige FTS5-Syntax)":
        " (punctuation and operators ignored - not valid FTS5 syntax)",
    "Juengste zuerst:": "Newest first:",
    "Nach Art: {verteilung}.": "By kind: {verteilung}.",
    "Seite {seite} gibt es nicht - {n} Eintraege unter {marken} sind {seiten} Seite(n).":
        "There is no page {seite} - {n} entries under {marken} make {seiten} page(s).",
    "Seite {seite} von {seiten}, juengste zuerst (Eintrag {von}-{bis}):":
        "Page {seite} of {seiten}, newest first (entry {von}-{bis}):",
    '{n} weitere verlangt, nicht gezeigt (Deckel {deckel} Zeichen je Aufruf) - weiter mit zeige("{ids}"), alles auf einmal mit voll=True:':
        '{n} more asked for, not shown (cap {deckel} characters per call) - continue with show("{ids}"), everything at once with full=True:',
    "... und {n} weitere.":
        "... and {n} more.",
    '{rest} aeltere nicht gezeigt - themen("{marke}"{mit_limit}, seite={naechste}) blaettert weiter, alle=True holt den ganzen Index.':
        '{rest} older ones not shown - topics("{marke}"{mit_limit}, page={naechste}) turns the page, all=True fetches the whole index.',
    'Fehler: keine Id angegeben, z.B. zeige("376,481").':
        'Error: no id given, e.g. show("376,481").',
    "#{i} - kein solcher Eintrag.": "#{i} - no such entry.",
    # Archiv (--archiv): Quellenabgleich und Ausgeblendetes
    "Dieselbe Quelle steht schon im Archiv - ergaenzen oder abloesen (ersetzt=) statt danebenlegen?":
        "The same source is already in the archive - extend or supersede (supersedes=) instead of adding alongside?",
    "Keine Fundstelle erkannt (Link, arXiv-Nummer oder DOI) - ohne sie ist der Eintrag nicht nachpruefbar.":
        "No source recognized (link, arXiv number or DOI) - without one the entry cannot be checked.",
    "Belegstaerke fehlt: Volltext, Abstract oder unbestaetigt? Ungepruefte Hinweise gehoeren als art=spur ins Archiv.":
        "Evidence level missing: full text, abstract or unconfirmed? Unchecked hints belong in the archive as kind=lead.",
    ' - aber {n} Spuren/Verworfene ausgeblendet. art="spur,verworfen" holt sie.':
        ' - but {n} leads/rejected hidden. kind="lead,rejected" shows them.',
    ', {n} Spuren/Verworfene ausgeblendet (art="spur,verworfen")':
        ', {n} leads/rejected hidden (kind="lead,rejected")',
    # --- bearbeiten (edit)
    "Fehler: #{id} gibt es nicht - nichts geaendert.":
        "Error: #{id} does not exist - nothing changed.",
    "Fehler: #{id} ist schon abgeloest durch #{durch} - diesen bearbeiten.":
        "Error: #{id} is already superseded by #{durch} - edit that one.",
    "Fehler: #{id} ist veraltet - erst vergessen(rueckgaengig=True), dann bearbeiten.":
        "Error: #{id} is superseded - forget(undo=True) first, then edit.",
    "Nichts geaendert: Text, Tags und Art sind wie bei #{id}.":
        "Nothing changed: text, tags and kind are the same as in #{id}.",
    "bearbeitet": "edited",
    "zurueckgenommen": "reverted",
    # --- import_memos.py
    "Uebersprungen, kein UTF-8: {pfad} (Byte {pos}). Als UTF-8 speichern und erneut importieren.":
        "Skipped, not UTF-8: {pfad} (byte {pos}). Save it as UTF-8 and import again.",
    "Weggelassen, weil kuerzer als {min} Zeichen: {n} Absaetze.":
        "Left out as shorter than {min} characters: {n} paragraphs.",
    "Nicht gelesen, kein UTF-8: {n} Dateien (siehe oben).":
        "Not read, not UTF-8: {n} files (see above).",
    "Wuerde uebernehmen: {neu} Absaetze aus {dateien} Dateien ({vorhanden} schon vorhanden). Bestand jetzt: {gesamt}":
        "Would import: {neu} paragraphs from {dateien} files ({vorhanden} already present). Total now: {gesamt}",
    "Uebernommen: {neu} Absaetze aus {dateien} Dateien ({vorhanden} schon vorhanden). Bestand jetzt: {gesamt}":
        "Imported: {neu} paragraphs from {dateien} files ({vorhanden} already present). Total now: {gesamt}",
    "Datenbank steht auf Schemastand {stand}. Der echte Import hebt sie auf {soll} - danach lehnen Server mit aelterem Code (0.5.0: bis 6) sie ab.":
        "Database is at schema version {stand}. The real import raises it to {soll} - servers on older code (0.5.0: up to 6) refuse it afterwards.",
    "Schemastand {stand} -> {soll}: der Stammindex aller {n} Eintraege wird neu gerechnet, danach lehnen Server mit aelterem Code (0.5.0: bis 6) die Datei ab.":
        "Schema version {stand} -> {soll}: the stem index of all {n} entries is recomputed, after which servers on older code (0.5.0: up to 6) refuse the file.",
    "Die Datei {pfad} ist ein Gedaechtnis, kein Archiv - nichts getan. ARCHIVE_DB pruefen.":
        "The file {pfad} is a memory, not an archive - nothing done. Check ARCHIVE_DB.",
    "Die Datei {pfad} ist ein Literaturarchiv, kein Gedaechtnis - nichts getan. Das Archiv mit --archive starten, sonst MEMORY_DB pruefen.":
        "The file {pfad} is a literature archive, not a memory - nothing done. Start the archive with --archive, otherwise check MEMORY_DB.",
    "Die Datei {pfad} ist keine Datei von frugal-memory (Tabellen: {tabellen}) - nichts getan. {variable} pruefen.":
        "The file {pfad} is not a frugal-memory file (tables: {tabellen}) - nothing done. Check {variable}.",
    "SQLite {version} ist zu alt, frugal-memory braucht mindestens {mindestens} - nichts getan. Mit uvx starten oder ein Python mit neuerer SQLite nehmen.":
        "SQLite {version} is too old, frugal-memory needs at least {mindestens} - nothing done. Start it with uvx or use a Python with a newer SQLite.",
    "Marke {marken} hat keine Buchstaben oder Ziffern und laesst sich per marke= nicht durchsuchen - themen(\"{erste}\") zeigt ihre Eintraege.":
        "Tag {marken} has no letters or digits and cannot be searched with tag= - topics(\"{erste}\") shows its entries.",
    "Marke {marken} hat keine Buchstaben oder Ziffern, per marke= nicht suchbar und uebergangen - themen(\"{erste}\") zeigt ihre Eintraege.\n":
        "Tag {marken} has no letters or digits, cannot be searched with tag= and was skipped - topics(\"{erste}\") shows its entries.\n",
    "Marke '{m}' hat keine Buchstaben oder Ziffern: gespeichert, aber per marke= nie zu finden.":
        "Tag '{m}' has no letters or digits: stored, but never found with tag=.",
    "frugal-memory: {variable}='{wert}' ist ein relativer Pfad und gilt im Arbeitsordner des Clients, je Projekt also eine eigene Datei - jetzt {pfad}. Besser einen absoluten Pfad eintragen.\n":
        "frugal-memory: {variable}='{wert}' is a relative path and resolves against the client's working directory, so each project gets a file of its own - now {pfad}. Better use an absolute path.\n",
    "Datenbank: {pfad} (noch nicht angelegt)":
        "Database: {pfad} (not created yet)",
    "Datenbank: {pfad} ({kb} KB)":
        "Database: {pfad} ({kb} KB)",
}
