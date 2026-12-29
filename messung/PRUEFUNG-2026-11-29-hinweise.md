# Prüfung frugal-memory, zweiter Teil: die 89 Hinweise (2026-11-29)

Die erste Prüfung (PRUEFUNG-2026-11-28.md) hatte 89 weitere Hinweise nur als Titel notiert. Hier sind sie am Stand 0.5.1 nachgestellt und eingeordnet.

## Ergebnis

- 58 bestätigt (6 mittel, 52 niedrig), 23 durch 0.5.1 schon behoben, 6 reine Kosmetik, 2 widerlegt.
- Von den 58: 41 behoben, 5 als Doku-Korrektur erledigt, 1 war am aktuellen Stand schon erledigt (H78), 11 brauchen eine Entscheidung.
- Zwei Gutachter fanden in den neuen Commits 7 Mängel (1 mittel, 6 niedrig); alle sind erledigt.
- Tests danach: 210, 27 und 38 bestanden. Werkzeugbeschreibungen: 11.641 Zeichen (Deckel 11.800).
- Stand: Commit 37a46a2 auf dem Zweig release-0.5.1 (Arbeitsbaum ~/projekte/mcp-memory-0.5.1), Einzelschritte auf release-0.5.1-einzeln. Nicht veröffentlicht.

## Braucht eine Entscheidung

H32 hat sich erledigt: show, forget und classify nehmen seit H42 auch eine nackte Zahl (kostet 102 Zeichen). H52 ist vorerst als Doku-Hinweis gelöst (H71).

### H20 (mittel): Wörter mit mehr als 12 Buchstaben kommen nie ins Wörterbuch für die Kompositazerlegung. Deshalb findet die Suche nach "Schnittstelle", "Konfiguration" oder "Geschwindigkeit" keine zusammengesetzten Wörter, in denen sie stecken.

- Stelle: `morphologie.py:40 (MAX_TEIL = 12), wirksam in morphologie.py:296 (wortschatz) und :323 (kandidaten)`
- Szenario: Deutscher Betrieb mit "Die Schnittstelle ist dokumentiert." und "Die Schnittstellenbeschreibung fehlt." im Bestand, "Beschreibung" ist ebenfalls bekannt. recall("Schnittstelle") findet nur den ersten Eintrag. Genauso geht es bei Netzwerkkonfiguration und Messungsgeschwindigkeit. Gerade lange Fachwörter sind typische Bestandteile von Komposita.
- Beleg: s20.py am Stand 0.5.1 mit MEMORY_LANG=de: Die Spalte teile bleibt '' für Schnittstellenbeschreibung, Netzwerkkonfiguration und Messungsgeschwindigkeit. Zur Gegenprobe wird Datenbankabfrage zu 'datenbank abfrage' zerlegt, und recall("Datenbank") findet beide Einträge. Die Grenze ist nirgends als gewollt festgehalten; der Kommentar "laengeres steht nie im Wortschatz" beschreibt nur die Folge.
- Frage: Sollen auch Bestandteile über 12 Buchstaben (Schnittstelle, Konfiguration, Geschwindigkeit) in Komposita gefunden werden? Weg A: MAX_TEIL anheben. Dann ändert sich die Spalte teile im Bestand, jede Datei braucht ein nachziehen, und Wörterbuch und Anfrage-Kandidaten wachsen; vorher müsste man nachmessen. Weg B: Die Grenze bleibt, und sie wird in DESIGN.md als bekannte Lücke festgehalten.

### H21 (mittel): Ein Kompositum, dessen letzter Teil gebeugt ist, wird nicht zerlegt: "Katalysator" findet "Reaktorkatalysatoren" nicht.

- Stelle: `morphologie.py:232-270 (zerlege, rek: Schwanz muss woertlich im Wortschatz stehen; MAX_TEIL=12 in Zeile 39)`
- Szenario: Im Bestand stehen "Der Reaktorkatalysatoren-Tausch dauerte zwei Stunden" und "Ein Katalysator ist teuer". recall("Katalysator") liefert nur den zweiten Eintrag. Der Schwanz "katalysatoren" (13 Buchstaben) steht nie im Wortschatz, und eine Beugung des letzten Teils wird nicht gegen den Stamm geprueft.
- Beleg: MEMORY_LANG=de, remember beider Texte, recall("Katalysator") ergibt "1 Treffer", nur "Ein Katalysator ist teuer". zerlege('reaktorkatalysatoren', {'reaktor','katalysator'}) ergibt [] in 0.5.0 und in 0.5.1.
- Frage: Soll zerlege beim letzten Teil eine Beugungsendung abschneiden duerfen (dann findet "Katalysator" auch "Reaktorkatalysatoren", aber die Spalte teile aendert sich und alle Datenbanken brauchen nachziehen.py, und es entstehen wohl ein paar falsche Zerlegungen), oder soll es bei der woertlichen Pruefung bleiben und die Luecke dokumentiert werden?

### H22 (mittel): Umlaute in zerlegter Unicode-Form (NFD) zerreissen die Staemme: aus "Blätter" wird "bla tter", und "Blättern" oder "Blatt" findet den Eintrag nicht mehr.

- Stelle: `morphologie.py:80-117 (staemme) und 63-66 (_ersetze/_KURZ): nirgends unicodedata.normalize, _WORT trennt am kombinierenden Zeichen`
- Szenario: Text aus einem PDF oder einem macOS-Dateinamen kommt in NFD-Form an, etwa "Die Blätter fielen vom Ahorn". Die Ersetzung ä->a greift nicht, weil das ä aus a und einem Trema-Zeichen besteht. Die Wortsuche trennt dort, und die Stammspalte enthaelt "bla tter". Die exakte Frage "Blätter" trifft noch, weil FTS5 die Akzente entfernt. "Blättern" und "Blatt" finden dagegen nichts.
- Beleg: stamm_spalte(NFD) ergibt 'die bla tter fiel vom ahorn', NFC ergibt 'die blatt fiel vom ahorn'. End-to-end: recall('Blätter') ergibt 1 Treffer, recall('Blatt') und recall('Blättern') ergeben 'Keine Treffer'. 0.5.0 verhaelt sich gleich.
- Frage: Die Behebung aendert nur die Staemme von Texten, die in NFD-Form gespeichert wurden, aber sie greift in die Stammbildung ein. Soll NFC-Normalisierung in 0.5.1 kommen (dann nachziehen.py fuer Altbestand), oder erst in einem spaeteren Stand mit dokumentierter Luecke?

### H23 (mittel): Deutsche Ableitungen fallen nicht zusammen (abhängig/Abhängigkeit, häufig/Häufigkeit, gültig/Gültigkeit), und "sicher" wird zum Stamm "sich" und trifft damit jedes "sich".

- Stelle: `morphologie.py:120-141 (_stem_de: die Schleife ueber keit/heit/lich/ig bricht nach der ersten Endung ab, und die Endung -er wird auch bei Adjektiven abgeschnitten)`
- Szenario: Gespeichert ist "Die Abhängigkeit vom Netz ist gross". recall("abhängig") ergibt keine Treffer, weil der Stamm von abhängig 'abhang' ist und der von Abhängigkeit 'abhangig'. Umgekehrt liefert recall("sicher") den Eintrag "Er meldete sich krank" als Treffer.
- Beleg: staemme: abhängig ergibt ['abhang'], Abhängigkeit ['abhangig'], häufig ['hauf'], Häufigkeit ['haufig'], gültig ['gult'], Gültigkeit ['gultig'], sicher ['sich']. End-to-end: recall('abhängig') ergibt 'Keine Treffer'. recall('sicher') ergibt 1 Treffer, naemlich 'Er meldete sich krank'. 0.5.0 verhaelt sich gleich.
- Frage: Soll der deutsche Stemmer gestapelte Endungen abbauen (Abhängigkeit -> abhang) und 'sicher' von 'sich' trennen? Das aendert die Stammbildung, alle deutschen Datenbanken brauchen nachziehen.py, und es braucht eine Gegenprobe am Wortschatz wie bei Nr. 3. Oder soll der Stemmer bleiben, wie er ist, und die Luecke dokumentiert werden?

### H30 (niedrig): edit gibt dem Nachfolger das heutige Datum. docs/TOOLS.md sagt das, die Werkzeugbeschreibung, die das Modell sieht, sagt es nicht. Ein alter Messwert sieht deshalb nach einer bloßen Markenkorrektur wie von heute aus.

- Stelle: `werkzeuge_en.py:200 (edit-Docstring) und memory_server.py:2818 (bearbeiten-Docstring); Datum entsteht in _merken, memory_server.py:2108`
- Szenario: Ein Messwert vom 2025-03-01 bekommt per edit(id=1, tags="projekt2") eine neue Marke. Der Nachfolger #3 trägt das Datum 2026-11-29, und topics("projekt2") zeigt ihn unter „Newest first“ mit diesem Datum ganz oben. Das Modell konnte das vorher nicht wissen, weil die Beschreibung nur „gets a new id“ sagt. Das Datum der Sache steht nur noch beim veralteten #1.
- Beleg: s1.py: ts von #1 auf 2025-03-01 gesetzt, dann call_tool("edit",{"id":1,"tags":"projekt2"}). Ergebnis: ts #3 = '2026-11-29 06:59:42', topics zeigt '#3 2026-11-29 [measurement] Messwert alt'. Das Verhalten selbst steht in docs/TOOLS.md:225 („The new entry carries today's date (UTC)“), in der Werkzeugbeschreibung fehlt es.
- Frage: Soll edit beim heutigen Datum bleiben und das nur in der Werkzeugbeschreibung sagen (rund 30 Zeichen vom Deckel), oder soll der Nachfolger das Datum des alten Eintrags erben? Dann bliebe ein korrigierter Messwert zeitlich richtig eingeordnet, aber „Newest first“ zeigte nicht mehr, was zuletzt angefasst wurde.

### H32 (niedrig): show(ids=1) und forget(ids=2) mit einer Zahl statt Text werden von der Parameterprüfung abgewiesen, während edit beides annimmt.

- Stelle: `werkzeuge_en.py:77 (show) und :162 (forget), ids: str; dagegen edit werkzeuge_en.py:200 mit id: int | str`
- Szenario: Ein Modell ruft für einen einzelnen Eintrag show(ids=1) auf, was naheliegt, weil edit eine Zahl nimmt. Es bekommt isError mit einer pydantic-Meldung „Input should be a valid string“ und muss den Aufruf wiederholen. Falsche Daten entstehen nicht, es kostet nur einen Fehlversuch.
- Beleg: s4.py über stdio: tools/call show {"ids":1} ergibt isError=true, „1 validation error for showArguments ... input_type=int“. forget {"ids":2} läuft genauso. edit {"id":"1"} wird angenommen.
- Frage: Sollen show, forget und classify auch eine nackte Zahl annehmen (int | str)? Das macht das Schema länger und kostet Zeichen vom freien Rest von 229. Der andere Weg: bei str bleiben und den Fehlversuch hinnehmen, die Meldung ist ja eindeutig.

### H52 (niedrig): MEMORY_FC_OFF=0 (oder =false) schaltet den Faktencheck aus statt ein, weil nur geprüft wird, ob die Variable leer ist.

- Stelle: `faktencheck.py:112`
- Szenario: Jemand trägt MEMORY_FC_OFF=0 oder =false in die Server-Konfiguration ein und meint damit 'nicht abgeschaltet'. Der Faktencheck bleibt trotzdem stumm. zustand meldet das zwar ehrlich ('switched off (MEMORY_FC_OFF)'), aber remember zeigt schlicht keine Vermerke. Die Doku (FACTCHECK.md:233) sagt nur 'set to 1 to turn off'.
- Beleg: Gestartet ohne fmpy, weil fmpy MEMORY_FC_AUS=1 erzwingt, mit MEMORY_FC_URL=http://127.0.0.1:9 und MEMORY_FC_MODEL=x. Bei OFF=0, =false und =1 lautet zustand jeweils 'switched off (MEMORY_FC_OFF)'. Ohne die Variable: 'ready at http://127.0.0.1:9'. Code: AUS = bool(_umgebung("MEMORY_FC_OFF", "MEMORY_FC_AUS")) or ...
- Frage: Wer heute MEMORY_FC_OFF=0 gesetzt hat, hat einen stummen Faktencheck. Nach der Codeänderung würde der Server plötzlich bis zu 200 Zeichen je Notiz an die eingetragene Adresse schicken. Weg A: 0/false/no/off als 'an' lesen. Das ist die übliche Erwartung, schaltet aber für diese Nutzer den Versand ohne Vorwarnung ein (im Changelog ankündigen). Weg B: das Verhalten lassen und in der Doku ausdrücklich schreiben, dass jeder nicht leere Wert abschaltet, auch 0. Das ist sicher für die Daten, bleibt aber eine Falle.

### H64 (niedrig): Chronik-Texte (z. B. 'Status planned -> running (by hand)', 'created') werden in der Sprache des schreibenden Servers in die Messbuch-Datei geschrieben, und ein Server mit der anderen Sprache zeigt dann gemischte Sprachen.

- Stelle: `messbuch.py:266-275 (_chronik/_status_setzen schreiben _t(...)-Text), dazu alle _chronik-Aufrufe mit _t, z. B. 459, 470, 505, 511`
- Szenario: Das Messbuch teilen sich mehrere Rechner (README: 'Both follow MEMORY_LANG'). Ein englischer Server legt an und setzt den Status, danach liest ein deutscher Server dieselbe Datei. Die Chronik zeigt dann 'created', 'Status planned -> running (by hand)' und darunter 'Status laeuft -> ruht (von Hand)'. Das widerspricht dem Kommentar in Zeile 80-83, nach dem Status und Urteile in der Datei immer deutsch stehen.
- Beleg: 0.5.1: Lauf mit MEMORY_LANG=en (anlegen, status=laeuft), dann mit MEMORY_LANG=de auf derselben MESSBUCH_DB status=ruht. reihen(voll) gibt aus: 'Chronik: ... created / Status planned -> running (by hand) / Status laeuft -> ruht (von Hand)'
- Frage: Sollen Chronikvermerke künftig sprachneutral gespeichert werden? Weg A: Speicherformat ändern (immer deutsch bzw. als Schlüssel ablegen und beim Lesen übersetzen). Alte englische Vermerke bleiben gemischt, es sei denn, man rechnet sie um. Weg B: so lassen und in README/DESIGN festhalten, dass die Chronik in der Sprache des Schreibenden steht und gemischtsprachige Rechner an einem Messbuch gemischte Chroniken sehen.

### H69 (niedrig): Das Paket legt allgemein benannte Module (memory_server, morphologie, messbuch, faktencheck, nachziehen und andere) direkt oben in site-packages ab, wo sie mit anderen Paketen zusammenstoßen können.

- Stelle: `pyproject.toml:39 ([tool.setuptools] py-modules)`
- Szenario: Jemand macht 'pip install frugal-memory' in eine gemeinsame Umgebung, in der schon ein anderes Paket ein memory_server.py oder messbuch.py mitbringt. Der Name ist bei MCP-Servern naheliegend. Dann überschreibt das eine Paket die Datei des anderen, und eines der beiden startet mit fremdem Code oder gar nicht. Bei pipx, uv tool und uvx, die das README empfiehlt (README.md:103, 112), ist jede Umgebung getrennt, und es passiert nichts.
- Beleg: pyproject.toml:39 listet zehn Module ohne gemeinsamen Paketnamen: py-modules = ["memory_server", "morphologie", "texte_en", "werkzeuge_en", "faktencheck", "nachziehen", "import_memos", "skill_installieren", "messbuch", "messbuch_en"]. Einen echten Zusammenstoß habe ich nicht nachgestellt, weil pip install und Netz verboten sind. Die Gefahr ist also nur aus dem Aufbau abgeleitet.
- Frage: Sollen die Module in ein eigenes Paket frugal_memory wandern? Das beseitigt die Gefahr, ändert aber Importpfade, den Startweg 'python memory_server.py' aus dem Quellordner, die Tests und bestehende Einträge in Claude-Konfigurationen. Oder bleibt der flache Aufbau, und das README sagt nur deutlich: bitte mit pipx oder uv installieren, nicht mit pip in eine gemeinsame Umgebung?

### H81 (niedrig): Die Rückkopplung in zeige prüft das gemeinsame Inhaltswort nur als Teilzeichenkette. Darum entsteht auch dann ein gemerktes Paar, wenn das Fragewort nur in einem fremden Wort steckt (aus 'rate' wird 'separate').

- Stelle: `memory_server.py:3144-3146 (_rueckkopplung_merken: any(w in heu for w in woerter))`
- Szenario: Erst recall('rate limit'), danach zeige('1,2,3'). Eintrag 2 ('Keep a separate config file per host') hat mit der Frage nichts zu tun und wird trotzdem als Antwort gemerkt. Ab dann steht er bei jeder wortgleichen Wiederholung mit dem Vermerk '(+ schon einmal so gesucht)' vorn, obwohl die Suche selbst ihn nie gefunden hätte. Gewollt und in docs/TOOLS.md:51-90 festgehalten ist, dass jedes recall->zeige-Paar gemerkt wird, auch bei mehreren Ids. Falsch ist nur die Relevanzprobe: die Doku verlangt dafür 'a word of at least four letters from the question'.
- Beleg: t81.py: Die Tabelle nachfrage enthält danach [('limit rate',1),('limit rate',2)]. Der zweite recall('rate limit') liefert '2 hits ... (+ searched like this before)' mit #2 'separate config'. Eintrag 3 ('testing') wurde richtig verworfen.
- Frage: Die Teilzeichenkette fängt zur Zeit auch deutsche Komposita ein, zum Beispiel 'server' in 'Hafenserver'. Gemessen wurde die Rückkopplung (#1917) mit genau dieser Probe. Willst du (a) auf Wortgrenzen oder Stämme umstellen? Dann gibt es weniger falsche Paare, aber womöglich gehen Komposita-Paare verloren, und die Messung müsste wiederholt werden. Oder (b) die Teilzeichenkette behalten und nur die Doku auf 'enthält die Zeichenfolge' korrigieren?

### H88 (niedrig): Jede Werkzeugantwort geht doppelt über die Leitung, einmal als content-Text und einmal als structuredContent.result, und tools/list schickt dazu bei jedem Werkzeug ein outputSchema mit.

- Stelle: `memory_server.py:827, 840, 3822 und messbuch.py:935 (server.tool() ohne structured_output=False)`
- Szenario: Ein Client, der beide Felder an das Modell weitergibt, bezahlt jeden Ergebnistext zweimal. Dazu kommen 792 Zeichen outputSchema im englischen Hausbetrieb, die der Fixkosten-Deckel bewusst nicht mitzählt. Ob Claude Code beide Felder weitergibt, lässt sich von hier aus nicht messen. Die zusätzlichen Kosten für das Modell sind also eine Vermutung, die Verdopplung auf der Leitung nicht.
- Beleg: Echte stdio-Sitzung mit memory_server.py (mcp 2.2.0), Skript ~/.cache/fm051/sicht-21/t88.py: alle neun Werkzeuge melden ein outputSchema. Die Antwort auf recall hat die Schlüssel ['content','isError','structuredContent'], und structuredContent ist {"result": "1 hit for 'trigram' - preview, ..."}, also derselbe Text wie content (153 Zeichen). Das Schema selbst ist gewollt und per Test festgehalten (test_memory.py:2321-2327 und 2368-2376), die doppelte Antwort ist nirgends dokumentiert.
- Frage: Sollen die Werkzeuge künftig nur noch Text liefern (structured_output=False)? Das spart die doppelte Antwort und 792 Zeichen Schema in tools/list, ändert aber das Antwortformat, auf das sich ein Client mit structuredContent schon verlassen könnte. Oder bleibt es wie jetzt und wird nur in DESIGN.md als bekannte Doppelung vermerkt?

## Behoben oder als Doku erledigt

### H0 (niedrig, behoben): Fehlt ein Trigger des Suchindex (etwa nach einem Handeingriff), baut die Einrichtung ihn nicht nach: remember meldet Erfolg, der neue Eintrag ist nicht zu finden, und jeder Aufruf nimmt die Schreibsperre. Auch nachziehen.py repariert das nicht.

- Stelle: `memory_server.py:976 (_schema_einrichten) zusammen mit memory_server.py:910-918 (_schema_fertig)` · Gruppe: datenbank
- Änderung: In memory_server.py baut _schema_einrichten den Index jetzt auch dann neu, wenn einer der drei Trigger oder suche_vocab fehlt. Dazu gehört ein 'rebuild', das verpasste Einträge zurückholt. Weil nachziehen.py über _connect läuft, repariert es den Fall jetzt mit.
- Test: test_memory.py: test_fehlender_trigger_oder_vokabelsicht_wird_neu_gebaut. Der Test löscht einmal eintrag_ai und einmal suche_vocab. Danach muss der neue Eintrag zu finden sein und _schema_fertig True melden. Vor der Änderung scheiterte er, jetzt ist er grün.
- Entscheidung: Ich habe den Vorschlag wörtlich übernommen. Die Prüfung läuft nur im Einrichtungszweig, im Normalfall kommt also keine Abfrage dazu.

### H1 (niedrig, behoben): Wird eine Archivdatei ohne --archive geöffnet (z. B. MEMORY_DB zeigt auf archive.db), merkt der Server das nicht: themen() stürzt mit KeyError('befund') ab, recall zeigt die ausgeblendeten Arten 'verworfen' und 'spur', und die Arten des Gedächtnisses landen still im Vokabular des Archivs.

- Stelle: `memory_server.py:1163-1166 (_nebentabellen trägt ARTEN nach, ohne zu prüfen) und memory_server.py:3402 (themen)` · Gruppe: datenbank
- Änderung: Neu ist _betriebsart_pruefen. Es erkennt die Betriebsart am art_vokabular und lehnt ab, wenn nur die Arten der anderen Betriebsart darin stehen. Das passiert, bevor _nebentabellen etwas schreibt, und auch im Gastbetrieb. Die Meldung nennt den Pfad und rät zu --archive bzw. zum Prüfen von ARCHIVE_DB/MEMORY_DB, in beiden Sprachen. Für den Vergleich gibt es die neue Konstante ARTEN_GEDAECHTNIS. themen() nimmt unbekannte Arten jetzt als zusätzliche Spalten auf, statt mit KeyError abzustürzen.
- Test: test_memory.py: test_archivdatei_ohne_archivschalter_wird_abgelehnt (recall, themen und remember lehnen ab, das Vokabular bleibt unverändert) und test_themen_verkraftet_eine_fremde_art. test_archiv.py: test_gedaechtnisdatei_als_archiv_wird_abgelehnt. Alle drei scheiterten vorher und sind jetzt grün.
- Entscheidung: Ich habe den vorsichtigeren Weg genommen. Abgelehnt wird nur, wenn die eigenen Arten ganz fehlen. Eine Datei, die vor 0.5.1 schon in beiden Betriebsarten offen war, trägt beide Vokabulare. Sie bleibt benutzbar wie bisher, weil sie sich nicht sicher zuordnen lässt.

### H2 (niedrig, behoben): Eine fremde SQLite-Datei als MEMORY_DB wird schon beim ersten recall ohne jede Prüfung auf WAL umgestellt und mit allen Tabellen des Gedächtnisses gefüllt.

- Stelle: `memory_server.py:564-569 (_connect: _wal_einschalten vor jeder Prüfung) und memory_server.py:957-978 (_schema_einrichten legt in jeder Datei ohne 'eintrag' den Speicher an)` · Gruppe: datenbank
- Änderung: Neu ist _fremde_datei_pruefen. Es läuft in _connect vor _wal_einschalten: Hat die Datei Tabellen, aber weder schema noch eintrag noch mem, wird abgelehnt. Die Meldung nennt Pfad, Tabellen und die Umgebungsvariable (MEMORY_DB bzw. ARCHIVE_DB). WAL wird erst nach der Prüfung eingeschaltet.
- Test: test_memory.py: test_fremde_sqlite_datei_bleibt_unberuehrt. Eine Datei mit der Tabelle 'kunden' wird abgelehnt und bleibt im Modus 'delete', ohne neue Tabellen. Vorher scheiterte der Test, jetzt ist er grün.
- Entscheidung: Leere Dateien und alte Bestände mit 'mem' gelten weiter als eigene. Die Prüfung kostet eine Leseabfrage auf sqlite_master je Aufruf. Der Paralleltest mit 20 Runden auf frischen Dateien ist weiter grün.

### H4 (niedrig, behoben): Eine SQLite-Mindestversion wird weder genannt noch geprüft. Generierte Spalten brauchen 3.31. Der Index-Neubau mit ALTER TABLE DROP COLUMN braucht 3.35 und läuft bei jedem Wechsel von 0.5.0 auf 0.5.1.

- Stelle: `memory_server.py:1204-1205 (GENERATED in _speicher_anlegen) und memory_server.py:1264 (DROP COLUMN in _index_umbauen); pyproject.toml:10 nennt nur requires-python >=3.11` · Gruppe: datenbank
- Änderung: Neu ist SQLITE_MINDESTENS = (3, 35). _schema_sicherstellen lehnt vor BEGIN IMMEDIATE mit einer klaren Meldung ab (Version, Mindestversion, Rat: uvx oder ein Python mit neuerer SQLite). Die Mindestversion steht jetzt in README (Requirements) und docs/DESIGN.md.
- Test: test_memory.py: test_zu_alte_sqlite_wird_klar_abgelehnt. Der Test setzt sqlite3.sqlite_version_info vorübergehend auf (3, 34, 1). Vorher scheiterte er, jetzt ist er grün.
- Entscheidung: Geprüft wird bei der Einrichtung und nicht beim Start. Nur dort braucht es DROP COLUMN bzw. GENERATED, und die Ablehnung eines Werkzeugs kommt samt Rat beim Modell an. Den Tabellenumbau für 3.31 habe ich nicht gebaut, weil er aufwendiger und eingreifender wäre.

### H7 (niedrig, behoben): Marken ohne Buchstaben oder Ziffern ('++', '*') lassen sich speichern, sind über marke= aber nie zu finden, und die Warnung 'Neue Marke' kommt bei jedem Speichern wieder.

- Stelle: `memory_server.py:498 (_marken_klausel) und memory_server.py:2351 (_markenzahl)` · Gruppe: datenbank
- Änderung: Neu sind _unsuchbar (keine Buchstaben oder Ziffern, geprüft mit isalnum, weil FTS5 auch am Unterstrich trennt) und _unsuchbare_marke. remember warnt bei so einer Marke 'gespeichert, aber per marke= nie zu finden' statt jedes Mal 'Neue Marke'. recall und verdichten antworten bei so einer marke= mit dem Hinweis auf themen("++"), das zeichengenau vergleicht. Beide Sprachen sind drin, docs/TOOLS.md ist nachgezogen.
- Test: test_memory.py: test_marke_ohne_wortzeichen_wird_gemeldet. Der Test speichert viermal mit '++' (nie 'Neue Marke'), ruft recall mit marke='++' und mit '*' auf (kein 'Keine Treffer'), prüft, dass themen('++') den Eintrag findet und 'c++' normal behandelt wird. Vorher scheiterte er, jetzt ist er grün.
- Entscheidung: Ich warne statt abzulehnen, das ist der vorsichtigere Weg: Bestehende Einträge und Gewohnheiten brechen nicht. Einen zeichengenauen Ersatzfilter in recall habe ich nicht gebaut, weil ein Zeilenfilter laut #1126 die Abfrage treibt. verdichten ist mitgenommen, weil es dieselbe leere Phrase hat.

### H10 (mittel, behoben): Wenn ein Kettenglied entdoppelt wird, besetzt ein reiner Stammtreffer den frei gewordenen Platz, obwohl noch ein exakter Treffer wartet. Außerdem fehlt in der Kopfzeile dann der Vermerk "(+ Stamm-/Wortteiltreffer)".

- Stelle: `memory_server.py:3360-3377 (_kaskade_roh: Reihenfolge rows[:deckel], morph, rows[deckel:]) und memory_server.py:3197-3230 (_ketten_entdoppeln füllt aus dieser Reihenfolge auf)` · Gruppe: suche
- Änderung: In _kaskade_roh (memory_server.py) werden die exakten Treffer jetzt vor dem Deckel von limit Plätzen entdoppelt, und danach wird die zusammengesetzte Liste noch einmal entdoppelt. Der Vermerk zu Stamm- und Teiltreffern entsteht erst danach, über die Zeilen, die wirklich gezeigt werden. Dazu ein Satz in docs/TOOLS.md.
- Test: test_entdoppelte_kette_macht_platz_fuer_exakte_treffer: Eine Kette aus drei Gliedern, zwei lange exakte Treffer und ein Eintrag mit 'Laternen'. Bei limit=3 erscheinen ein Kettenglied, #1 und #2, kein Stammtreffer und kein Vermerk. Bei limit=4 kommen der Stammtreffer und der Vermerk dazu. Der Test scheiterte vorher, weil #1, #3, #4 gezeigt wurden.
- Entscheidung: Ich habe die vorhandene Funktion _ketten_entdoppeln wiederverwendet, statt eine zweite Logik zu bauen. Die bestehenden Tests zu Ketten und Kopfzeile bleiben grün.

### H11 (niedrig, behoben): Steht "tags:" oder "content:" innerhalb einer Phrase in Anführungszeichen, schreibt der Code es zu "ntags:" bzw. "ncontent:" um, und die Phrase findet den Text nicht mehr.

- Stelle: `memory_server.py:1694 (_einheitlich_syntax: re.sub(r"\b(content|tags)(\s*:)", ...) auch innerhalb von Anführungszeichen)` · Gruppe: suche
- Änderung: _einheitlich_syntax benennt 'content:' und 'tags:' (und die Spaltenliste in {...}) nur noch außerhalb von Anführungszeichen um. Außerdem prüft _auf_inhalt den Doppelpunkt nur noch außerhalb von Phrasen. Sonst hätte '"tags: x"' als 'nennt eine Spalte' gegolten und alle Spalten durchsucht, auch die Stammspalten. Dazu ein Satz in docs/TOOLS.md.
- Test: test_spaltenname_in_einer_phrase_bleibt_text: '"tags: leuchtturm"' und '"content: hafenmauer"' finden ihre Einträge. Gegenprobe: 'tags:doku AND leuchtturm' bleibt ein Spaltenfilter, und 'tags:leuchtturm' findet nichts.
- Entscheidung: Die zweite Stelle (_NENNT_SPALTE in _auf_inhalt) habe ich mitgenommen. Sie gehört zum selben Fehler, denn ohne sie würde die Phrase an der Sperre für die Stammspalten vorbeilaufen.

### H12 (niedrig, behoben): Eine Anfrage, die nur aus Einzelbuchstaben besteht ("R", "C"), wird gar nicht gesucht und meldet trotzdem "Keine Treffer". Mit Anführungszeichen wird der Eintrag gefunden.

- Stelle: `memory_server.py:1725-1740 (_terme verwirft Einzelbuchstaben), memory_server.py:3313-3315 (keine Terme, also leere Liste ohne Hinweis), memory_server.py:2974 (Meldung "Keine Treffer")` · Gruppe: suche
- Änderung: Bleibt bei einer gewöhnlichen Anfrage (keine Syntax) kein Suchbegriff übrig, obwohl sie Wortzeichen enthält, hängt recall diesen Satz an 'Keine Treffer' an: ' - Einzelbuchstaben werden nicht gesucht, in Anfuehrungszeichen setzen: "R"'. Die englische Fassung lautet 'single letters are not searched, put them in quotes'. Dazu ein Satz in docs/TOOLS.md.
- Test: test_einzelbuchstabe_sagt_dass_er_nicht_gesucht_wurde: recall('R') nennt Einzelbuchstaben und '"R"', recall('"R"') findet den Eintrag, und ein unbekanntes Wort bekommt den Rat nicht.
- Entscheidung: Von den zwei Wegen habe ich den vorsichtigeren genommen: nur die Meldung, keine automatische Suche als Phrase. Die Schwelle in _terme bleibt unverändert.

### H14 (niedrig, behoben): recall kappt limit still auf 50: bei 60 passenden Einträgen und limit=200 meldet es "50 Treffer", ohne zu sagen, dass ein Deckel gegriffen hat.

- Stelle: `memory_server.py:2924 (limit = max(1, min(int(limit), 50))); Kopfzeile 2999-3004` · Gruppe: suche
- Änderung: Wird ein limit über 50 verlangt und kommen 50 Treffer, steht im Kopf ' (limit auf 50 gekappt)', englisch ' (limit capped at 50)'. docs/TOOLS.md nennt jetzt den Höchstwert. Die Werkzeugbeschreibung habe ich nicht angefasst.
- Test: test_gekapptes_limit_steht_im_kopf: Bei 52 Einträgen meldet limit=200 den Vermerk, limit=50 nicht. Bei einem Wort mit nur einem Treffer steht bei limit=200 auch kein Vermerk.
- Entscheidung: Der Vermerk steht nur da, wenn der Deckel wirklich gegriffen hat, also bei mehr als 50 verlangten und genau 50 gezeigten Treffern. So kostet er keine Zeichen in der Werkzeugbeschreibung.

### H15 (niedrig, behoben): Bei "Keine Treffer" fehlt der Vermerk, dass ungültige FTS5-Syntax als gewöhnliche Frage gelesen wurde.

- Stelle: `memory_server.py:2973-2984 (der Leer-Zweig nutzt hinweis nicht); der Vermerk entsteht in 3309-3311` · Gruppe: suche
- Änderung: Bei leerem Ergebnis hängt recall den Hinweis aus _kaskade an 'Keine Treffer fuer: ...' an, zum Beispiel '(Sonderzeichen ignoriert - keine gueltige FTS5-Syntax)'. Das ist derselbe Text wie im Kopf bei Treffern. Dazu ein Satz in docs/TOOLS.md.
- Test: test_verworfene_syntax_steht_auch_bei_keinem_treffer: recall('Ueberblick: wombatquux?') enthält 'Keine Treffer' und 'keine gueltige FTS5-Syntax'. Englisch geprüft: 'No hits for: Overview: wombatquux? (punctuation ignored - not valid FTS5 syntax)'.
- Entscheidung: Es ist kein neuer Text nötig, der vorhandene Hinweis samt englischer Fassung wird wiederverwendet.

### H17 (niedrig, behoben): nachziehen legt bei einem falsch getippten MEMORY_DB-Pfad stillschweigend Ordner und eine leere Datenbank an. Mit --dry-run meldet es trotzdem "nothing written", der echte Lauf meldet "Geschrieben." auf die leere neue Datei.

- Stelle: `nachziehen.py:76 (_connect) bzw. memory_server.py:558/590-593 (_privat_anlegen)` · Gruppe: suche
- Änderung: nachziehen.py prüft vor jedem Öffnen, ob die Datei unter DB_PATH existiert. Fehlt sie, schreibt es 'Keine Datenbank unter <pfad> - nichts getan.' (englisch 'No database at <pfad> - nothing done.') nach stderr und endet mit Exit 2, auch bei --dry-run und --archive. Dazu ein Satz in docs/DESIGN.md. Der alte Test test_nachziehen_spricht_die_sprache_des_servers_und_nennt_den_schalter ließ nachziehen auf einer noch nicht vorhandenen Datei laufen. Er legt die Datei jetzt vorher per _connect() an, denn er prüft nur die Sprache.
- Test: test_nachziehen_legt_bei_falschem_pfad_nichts_an: Mit und ohne --dry-run endet der Lauf mit Exit 2, die Meldung nennt den Pfad, und weder der Ordner noch die Datei entstehen. Englisch von Hand geprüft.
- Entscheidung: Ich breche ab, statt nachzufragen oder nur zu warnen, wie im Befund vorgeschlagen. Die Folge: nachziehen kann keine neue, leere Datenbank mehr anlegen. Das war aber nie sein Zweck.

### H27 (niedrig, behoben): Der Datumshinweis 'die Chronik als kind=history abtrennen' kommt auch bei Eintraegen, die schon als history gespeichert werden.

- Stelle: `memory_server.py:2276-2292 (_zuschnitt bekommt die Art gar nicht), Aufruf in Zeile 2217` · Gruppe: schreiben
- Änderung: _zuschnitt bekommt die gewählte Art (meine_art) und lässt den Datumshinweis weg, wenn sie verlauf ist (memory_server.py).
- Test: test_datumshinweis_nicht_bei_chronik in test_memory.py. Er scheiterte am alten Stand und besteht jetzt. Die Gegenprobe zeigt: Ein Fallstrick mit Datumskopf bekommt den Hinweis weiterhin. Auf Deutsch und Englisch von Hand geprüft.
- Entscheidung: Der Hinweis fällt nur bei art=verlauf weg. Bei allen anderen Arten bleibt er wie bisher.

### H28 (niedrig, behoben): Der Laengenhinweis nennt fest 'Mittel im Bestand: ~600', auch im Archiv, wo erst ab 3000 Zeichen gewarnt wird, und auch in einer leeren Datei.

- Stelle: `memory_server.py:2284-2287 (Text in texte_en.py:39-40), Schwellen in Zeile 288/289` · Gruppe: schreiben
- Änderung: Die Meldung nennt jetzt die geltende Schwelle statt der festen Zahl. Deutsch: 'Eintrag ist {n} Zeichen lang, mehr als {grenze}.' Englisch: 'Entry is {n} characters long, more than {grenze}.' {grenze} ist LAENGE_HINWEIS, im Archiv also 3000. Die Übersetzung in texte_en.py ist nachgezogen.
- Test: Zwei neue Tests: test_laengenhinweis_nennt_die_schwelle_statt_eines_festen_mittels in test_memory.py und test_laengenhinweis_im_archiv_nennt_die_archivschwelle in test_archiv.py. Beide scheiterten am alten Stand und bestehen jetzt. Beide Sprachen von Hand geprüft.
- Entscheidung: Ich habe den vorsichtigeren Weg genommen: Die Schwelle wird genannt, statt einen eigenen Archivtext einzuführen. Das ist ein Text für beide Betriebsarten und behauptet keinen Bestand, der nicht gemessen wurde.

### H29 (niedrig, behoben): Doppelt genannte Nummern werden doppelt verarbeitet: vergessen('5,5') und ersetzt='2,2' schreiben zwei Vermerke und melden die Nummer zweimal, ebenso das Rueckgaengigmachen.

- Stelle: `memory_server.py:698-762 (_ids entdoppelt nicht), Folgen in _veralten Zeile 2295 und vergessen Zeile 2757` · Gruppe: schreiben
- Änderung: _ids gibt list(dict.fromkeys(aus)) zurück. Damit sind doppelte Nummern entfernt und die Reihenfolge bleibt erhalten. Das wirkt auf vergessen, rueckgaengig, ersetzt= und auf die Prüfung 'genau eine Nummer' in edit.
- Test: test_doppelt_genannte_nummer_gibt_einen_vermerk in test_memory.py. Geprüft werden vergessen('1,1'), rueckgaengig mit '1, #1', ersetzt='2,2' und je genau ein Vermerk in der Datenbank. Dazu kommt _ids('3-5, 4, 3') == [3, 4, 5]. Der Test scheiterte am alten Stand und besteht jetzt.
- Entscheidung: Doppelt genannte Nummern zählen als ein Vorgang. Die erste Nennung bestimmt die Reihenfolge.

### H34 (niedrig, doku_korrigiert): Ohne MEMORY_NAME heißt das Gedächtnis wie der Rechner. Ändert sich der Rechnername (macOS je nach Netz), werden früher notierte benannte Nummern als fremd abgewiesen.

- Stelle: `memory_server.py:126 (NAME = MEMORY_NAME oder socket.gethostname()); README.md:221` · Gruppe: schreiben
- Änderung: Im README steht beim Gastbetrieb jetzt ein Rat: MEMORY_NAME fest setzen, sobald benannte Nummern den Rechner verlassen. Als Beispiel dient der Mac, der je nach Netz macbook-pro.local oder macbook-pro.fritz.box heißt, dazu Namen per DHCP.
- Test: Kein Code geändert, daher kein Test. Der volle Testlauf ist grün.
- Entscheidung: Die Vorgabe für den Namen bleibt gleich, wie im Befund empfohlen. Nur den Teil vor dem ersten Punkt zu nehmen, wäre ein Bruch für bestehende Namen mit Punkt.

### H35 (niedrig, behoben): Die Vorschau zeigt bei einem Eintrag, der mit einem fetten Satz von 20 bis 120 Zeichen beginnt, nur diesen fetten Teil, und zwar ohne Auslassungszeichen. Geht der Satz danach weiter und schränkt ihn ein, kehrt die Vorschau den Sinn um.

- Stelle: `memory_server.py:1867-1869 (_titel)` · Gruppe: darstellung-1
- Änderung: memory_server.py _titel: Steht hinter der fetten Überschrift noch Text, hängt die Vorschau ein "…" an. In docs/TOOLS.md nachgetragen.
- Test: test_titel_zeigt_an_wenn_nach_der_fetten_ueberschrift_etwas_folgt (scheiterte vorher, jetzt grün)
- Entscheidung: Die Überschrift behält den Vorrang. Das Zeichen kommt nur dazu, wenn wirklich etwas folgt.

### H36 (niedrig, behoben): Ein Gedächtnisname mit Leerzeichen (über MEMORY_NAME oder ARCHIVE_NAME gesetzt) macht die benannten Nummern aus der eigenen Ausgabe unlesbar. Namen, die mit einer Ziffer oder einem Umlaut beginnen, gehen inzwischen.

- Stelle: `memory_server.py:126 (NAME) und 686 (_NUMMER)` · Gruppe: darstellung-1
- Änderung: Neue Funktion memory_server._name_aus: Sie macht aus MEMORY_NAME und ARCHIVE_NAME Kleinbuchstaben und ersetzt alles außer Buchstaben, Ziffern, Punkt und Bindestrich durch '-'. Punkt und Bindestrich am Anfang fallen weg. Ein leerer Name fällt auf den Rechnernamen bzw. archiv/archive zurück. README.md nachgezogen.
- Test: test_name_mit_leerzeichen_gibt_lesbare_nummern; zusätzlich von Hand mit MEMORY_NAME="mein laptop": Der Name wird zu mein-laptop, zeige("mein-laptop#1") findet den Eintrag.
- Entscheidung: Ich wandle den Namen um, statt ihn abzuweisen. Das ist der vorsichtigere Weg, denn ein Server, der wegen eines Leerzeichens nicht mehr startet, wäre der größere Schaden. Eine Warnung beim Start gibt es nicht.

### H37 (niedrig, behoben): Die Markentafel von themen() zeigt höchstens 200 Marken. Danach rät der Hinweis weiter zu "raise limit=", obwohl das nichts mehr bringt, und seite= sowie alle= wirken auf die Tafel nicht.

- Stelle: `memory_server.py:3420, 3437-3467 (themen, Zweig ohne Marke)` · Gruppe: darstellung-1
- Änderung: themen ohne Marke: seite= blättert jetzt auch die Markentafel. Eine Seite, die es nicht gibt, wird benannt. Auf Seite 1 unter dem Deckel von 200 bleibt der Rat zu limit=, sonst nennt der Hinweis themen(limit=N, seite=N+1). Im Docstring heißt es jetzt kürzer 'seite/page: Page (default 1).'. Neue Meldungen gibt es in texte_en.py auch auf Englisch, docs/TOOLS.md ist nachgezogen.
- Test: test_themen_blaettert_die_markentafel_ueber_den_deckel (230 Marken auf 23 Einträgen, damit der Test schnell bleibt)
- Entscheidung: Ich habe nur seite= ergänzt. alle=True gilt weiter nur für den Titelindex, denn das verlangte der Befund nicht.

### H38 (mittel, behoben): Der Import bindet zwei unabhängige Absätze derselben Datei zu einer "split memo"-Kette, wenn der erste ohne Satzzeichen endet und der zweite klein beginnt (zum Beispiel mit "npm ..."). Dabei weiß der Import selbst, dass er nichts zerschnitten hat.

- Stelle: `import_memos.py:283-286 und memory_server.py:1404-1416 (_ketten_nachtragen)` · Gruppe: darstellung-1
- Änderung: import_memos.py sammelt je Absatz die Ids der Stücke, die zerteile wirklich geschnitten hat, und ruft _ketten_nachtragen für jede solche Gruppe einzeln auf. Getrennte Absätze werden dadurch nie mehr zur Kette. Am Schema, an memory_server und an alten Ketten ändert sich nichts. docs/IMPORT.md ist nachgezogen.
- Test: Neu: test_import_bindet_keine_getrennten_absaetze. Angepasst: test_import_rechnet_wie_remember und test_import_bindet_nur_eigene_stuecke_und_laesst_alte_ketten_stehen. Beide erwarteten bisher genau das bemängelte Verhalten (zwei Absätze, durch eine Leerzeile getrennt, als Kette). Sie nutzen jetzt einen echten Absatz über MAX_ZEICHEN, den der Import an einer Zeile schneidet.
- Entscheidung: Das ändert ein bisher getestetes Verhalten. Ein Satz, den der Autor durch eine Leerzeile unterbrochen hat, wird nicht mehr als Kette vermerkt. Ich halte das für richtig, denn der Vermerk sagt 'vom Import zerschnitten', und das stimmte dort nicht.

### H39 (niedrig, behoben): show/zeige mit einem großen Bereich überschreitet den Deckel von 6000 Zeichen um ein Mehrfaches, weil die Liste der zurückgestellten Einträge ohne Grenze als Titelzeilen angehängt wird und sich in jedem Folgeaufruf wiederholt.

- Stelle: `memory_server.py:3640-3648 (Ende von zeige: kopf + rest über alle offenen Ids)` · Gruppe: darstellung-1
- Änderung: zeige zeigt höchstens 10 zurückgestellte Titelzeilen, danach '... und N weitere.'. Die neue Hilfsfunktion _ids_als_text schreibt aufsteigende Läufe ab drei Ids als Bereich (16-100) und teilt sie nach 100 Ids. Eine englische Meldung ist dazugekommen, docs/TOOLS.md ist nachgezogen.
- Test: test_zeige_haelt_den_deckel_auch_bei_einem_grossen_bereich: zeige("1-100") hat jetzt rund 8.200 statt 20.670 Zeichen, die Folgeaufrufe holen alle 100 ohne Verlust. Englisch von Hand geprüft: 8.281 Zeichen bei 1-100, 8.398 bei 12-100.
- Entscheidung: Die Grenze ist 10, wie vorgeschlagen. Der Deckel von 6.000 Zeichen zählt weiter nur die Volltexte, Kopfzeilen und Titelzeilen kommen dazu. Deshalb erlaubt der Test bis zu 8.500 Zeichen.

### H40 (niedrig, behoben): Einträge ohne Marke tauchen in topics()/themen() gar nicht auf: Die Tafel zählt sie bei den lebenden Einträgen mit, zeigt sie aber in keiner Zeile, und man kann sie auf keinem Weg durchblättern.

- Stelle: `memory_server.py:3437-3467 (Tafel in themen, nur über _marken(tags))` · Gruppe: darstellung-1
- Änderung: Unter der Markentafel steht jetzt die Zeile '{n} Eintraege ohne Marke, nur per recall(query) zu finden.', wenn es solche Einträge gibt. Englisch ist in texte_en.py, docs/TOOLS.md ist nachgezogen.
- Test: test_themen_nennt_eintraege_ohne_marke
- Entscheidung: Ich habe den vorsichtigeren Weg gewählt: nur die Hinweiszeile, keine Pseudomarke themen("-") zum Blättern.

### H41 (niedrig, behoben): Der Titelindex von topics/themen zeigt Glieder eines zerschnittenen Memos ohne den Kettenvermerk „Stück n von m“, den recall und zeige anhängen.

- Stelle: `memory_server.py:3488-3493 (titelzeile in themen ruft _ketten_von nicht)` · Gruppe: darstellung-1
- Änderung: Der Titelindex von themen holt über _ketten_von denselben Vermerk wie recall und zeige, bei einer Seite für die Seite, bei alle=True für alle Einträge. Es gibt keine neue Meldung. docs/TOOLS.md ist nachgezogen.
- Test: test_themen_titelindex_traegt_den_kettenvermerk (Seite und alle=True)
- Entscheidung: Ich nutze den vollen Vermerk statt einer Kurzform. So gibt es keinen neuen Text, und ab Stück 2 steht der Betreff des Kopfes dabei.

### H42 (niedrig, behoben): show/zeige weist eine Id als Zahl (ids=376) über das MCP-Werkzeug mit einem rohen Pydantic-Validierungsfehler ab. bearbeiten/edit nimmt seit 0.5.1 dagegen auch Zahlen an.

- Stelle: `werkzeuge_en.py:77 und memory_server.py:3546 (ids: str); ebenso forget/vergessen und classify/einordnen` · Gruppe: darstellung-1
- Änderung: zeige, vergessen und einordnen sowie show, forget und classify sind jetzt als ids: int | str typisiert. _ids macht aus einer Zahl vorher Text.
- Test: test_zeige_vergessen_einordnen_nehmen_eine_zahl, über server.call_tool mit {"ids": 1}
- Entscheidung: Das kostet 102 Zeichen im Schema, 34 je Werkzeug. pruefe/check habe ich nicht angefasst, weil der Befund es nicht nennt.

### H43 (niedrig, behoben): Steht in zeige/show eine unbekannte Id vor einem langen Eintrag, wird der lange Eintrag auf den nächsten Aufruf verschoben, obwohl bis dahin kein Text gezeigt wurde.

- Stelle: `memory_server.py:3626-3636 (zeige, Bedingung `if not voll and aus and verbraucht + gross > DECKEL_ZEIGE`)` · Gruppe: darstellung-2
- Änderung: memory_server.py, zeige(): Die Deckelbedingung prueft jetzt `verbraucht` (schon gezeigte Zeichen) statt `aus` (Ausgabeliste). Eine Meldung wie '#99 - kein solcher Eintrag.' zaehlt damit nicht mehr als gezeigter Text, und der lange Eintrag danach kommt sofort, gekappt mit Ansage. Dazu ein Kommentar mit dem Grund.
- Test: test_memory.py, test_zeige_kuerzt_einen_ueberlangen_eintrag_nur_mit_ansage um den Fall zeige("99,1") erweitert: die Meldung zu #99 muss dastehen, Text von #1 auch, und es darf nichts aufgeschoben sein. Der Test scheiterte vor der Aenderung und besteht danach. Beide Sprachen von Hand geprueft (de: '[... gekuerzt: 5993 von 10179 Zeichen gezeigt ...]', en: '[... cut: 5993 of 10179 characters shown ...]').
- Entscheidung: Ich habe den kleineren der beiden vorgeschlagenen Wege genommen (Bedingung auf verbraucht > 0). Unbekannte Ids getrennt zu sammeln haette die Reihenfolge der Ausgabe veraendert. Es gibt keine neue Meldung, keine Docstring-Aenderung und keine Doku-Aenderung: die Doku beschreibt das alte Verhalten nirgends.

### H46 (niedrig, behoben): pruefstand_fc.py --zeichen N: der Berichtskopf nennt die Vorgabe (200 Zeichen), obwohl mit N Zeichen gemessen wurde, weil messen() MAXZ vor bericht() zuruecksetzt.

- Stelle: `pruefstand_fc.py:285 (zusammen mit messen() Z. 259-267)` · Gruppe: faktencheck
- Änderung: pruefstand_fc.bericht() bekommt die benutzte Notizlänge als Argument (zeichen or faktencheck.MAXZ) und schreibt sie in den Kopf. main() gibt args.zeichen in beiden Berichten weiter, auch bei --vergleich.
- Test: test_pruefstand_bericht_nennt_die_gemessene_notizlaenge: Lauf mit Attrappe und --zeichen 60. Es kommt wirklich 60 an, und im Kopf steht 'Notizlaenge 60 Zeichen'. Vorher scheiterte der Test.
- Entscheidung: So umgesetzt, wie der Befund es vorschlägt.

### H47 (niedrig, behoben): pruefstand_fc.py wendet die Handetiketten aus pruefpaare_gebaut.json (1044/1101, 1168/1169, 1181/1332, 1272/1298) blind auf jeden Bestand an, der diese Nummern hat; fremde Eintraege werden so zum 'echten Widerspruch' oder 'Fortschritt'.

- Stelle: `pruefstand_fc.py:230-238 (auch _von_hand_benannt Z. 124-137)` · Gruppe: faktencheck
- Änderung: Die Handfunde in pruefpaare_gebaut.json tragen jetzt einen Fingerabdruck (a_enthaelt/b_enthaelt, ein Stück aus dem Text). satz() vergleicht ihn ohne Rücksicht auf Groß- und Kleinschreibung, Leerraum und Umlaute (ü wird zu ue). Passt er nicht oder fehlt er ganz, wird das Paar übersprungen und gemeldet ('#a/#b traegt hier einen anderen Text ...'). Nachgetragen sind: 1044/1101 b '2026-09-10', 1168/1169 b 'Framing war falsch', 1181/1332 b 'widerlegt', 1272/1298 b 'revidiert'. Außerdem eine Zeile in docs/FACTCHECK.md.
- Test: test_pruefstand_nimmt_handetiketten_nur_bei_passendem_text: Fünf Fälle (fremder Text, kein Abdruck, ein Teil passt nicht, passt, Umschrift). Dazu eine Wache, dass jedes Id-Paar der echten Handliste einen Abdruck trägt. Vorher scheiterte der Test.
- Entscheidung: Ich habe einen Textausschnitt statt eines Hashes gewählt, weil ich die echten Texte nicht lesen durfte (memory.db ist tabu). Die Ausschnitte stammen aus Zitaten in den 'warum'-Feldern und im Modulkopf. Ich habe den vorsichtigeren Weg genommen: ein Paar ohne Abdruck gilt als nicht zuzuordnen, nicht als passend. Je Paar steht nur ein Abdruck da, damit ein ungenaues Zitat nicht unnötig ein echtes Paar ausschließt.

### H48 (niedrig, behoben): pruefstand_fc.py rechnet den Seltenheitsdeckel noch nach der alten Formel n/20 statt mit DECKEL_SELTEN=25 wie verdichten seit 0.5.1; dadurch waechst --trocken mit dem Bestand ungefaehr quadratisch.

- Stelle: `pruefstand_fc.py:170 (vgl. memory_server.py:235 und 2548)` · Gruppe: faktencheck
- Änderung: Der Prüfstand liest beim Aufruf selten = memory_server.DECKEL_SELTEN statt max(2, n//20).
- Test: test_pruefstand_folgt_dem_seltenheitsdeckel_von_verdichten: Drei Einträge teilen sich seltene Stämme. Mit DECKEL_SELTEN=3 ergeben sie drei schwere Paare, mit 2 keines. Vorher kam in beiden Fällen keines.
- Entscheidung: Den optionalen Teil, die Gewichte einmal vorab zu holen, habe ich weggelassen: Er gehört nicht zum Befund.

### H49 (niedrig, behoben): pruefstand_fc.py nimmt als Vorgabe memory.db neben dem Skript und ignoriert MEMORY_DB. Eine fehlende Datei legt es leer an und bricht dann mit rohem 'no such table: eintrag' ab; bei weniger als zwei Eintraegen kommt ein roher ValueError aus random.sample.

- Stelle: `pruefstand_fc.py:65, 346, 357 und 216` · Gruppe: faktencheck
- Änderung: Die Vorgabe für --db kommt jetzt aus memory_server._db_pfad(HIER), also aus MEMORY_DB oder sonst wie bisher neben dem Skript. Die Datei wird nur lesend geöffnet (file:...?mode=ro). Eine fehlende Datei und eine fehlende Tabelle eintrag enden mit klarer Meldung und Rückgabe 1. Bei weniger als zwei Einträgen werden die leichten Paare mit einem Hinweis übersprungen, statt dass ein ValueError kommt. Auch in docs/FACTCHECK.md nachgetragen.
- Test: test_pruefstand_findet_die_datei_ueber_memory_db_und_legt_keine_an: MEMORY_DB ohne --db mit einem Eintrag läuft durch ('Bestand 1', Hinweis 'weniger als zwei'). Eine fehlende Datei gibt 1 zurück und wird nicht angelegt. Eine leere Datei gibt 1 mit Meldung zurück. Vorher kam 'no such table'.
- Entscheidung: Die neuen Meldungen sind deutsch und laufen nicht über _t. Der Prüfstand ist ein rein deutsches Entwicklerwerkzeug außerhalb des Pakets, und alle seine übrigen Ausgaben sind deutsch. Englische Einzelzeilen wären dort ein Fremdkörper.

### H50 (niedrig, doku_korrigiert): pruefstand_fc.py und pruefpaare_gebaut.json fehlen im PyPI-Paket, docs/FACTCHECK.md schickt aber jeden, der das Modell wechselt, dorthin, ohne zu sagen, dass es die Dateien nur im Git-Checkout gibt.

- Stelle: `pyproject.toml:[tool.setuptools] py-modules; docs/FACTCHECK.md:61 und 266-271` · Gruppe: faktencheck
- Änderung: docs/FACTCHECK.md, Abschnitt 'Re-measuring': Der Prüfstand und pruefpaare_gebaut.json liegen nur im Repository (git clone) und sind nicht im pip/uvx-Paket. Bei installiertem Server muss --db auf die eigene Datei zeigen oder MEMORY_DB gesetzt sein. Die Beschreibung der --db-Vorgabe ist angepasst.
- Test: Nur Doku, kein Test.
- Entscheidung: Das Paket bleibt unverändert, wie vorgeschlagen.

### H51 (niedrig, behoben): verdichten bildet die Gruppen per Union-Find ohne Pfadverkürzung; bei Massendubletten entsteht eine lineare Kette, und die Laufzeit wächst quadratisch.

- Stelle: `memory_server.py:2594-2605 (wurzel und Vereinigung in verdichten)` · Gruppe: faktencheck
- Änderung: wurzel() in verdichten halbiert jetzt den Pfad (eltern[x] = eltern.get(eltern[x], eltern[x])). Ausgabe und Formate bleiben gleich.
- Test: test_verdichten_waechst_bei_massendubletten_nicht_quadratisch: 800 und 2.400 Kopien, gemessen wird das Verhältnis der Laufzeiten mit einer Grenze unter 5,5. Vorher lag es bei 7,3 (0,28 s gegen 2,03 s), jetzt bei etwa 3,0 (0,076 s gegen 0,23 s). Beide Arme finden die ganze Gruppe.
- Entscheidung: Nur die Pfadhalbierung, ohne Vereinigung nach Größe: Das ist die kleinste Änderung, die den Fehler behebt.

### H53 (niedrig, behoben): Ein Tippfehler in einer Zahlvariable wie MEMORY_FC_BUDGET=25s schaltet den Faktencheck still ganz ab. Nur pruefe meldet 'faktencheck.py is missing or broken' und nennt dabei den Wert, aber nicht die Variable.

- Stelle: `faktencheck.py:118-133 (float/int(os.environ.get(...))), memory_server.py:32-37 und 1981` · Gruppe: faktencheck
- Änderung: faktencheck._zahl(name, vorgabe, art) liest die Zahlvariablen PROBE, FRIST, BUDGET, SPERRE, SPERRE_KURZ und ZEICHEN. Bei einem ungültigen Wert nimmt es die Vorgabe und merkt den Fehler vor. zustand() hängt dann an: '; MEMORY_FC_BUDGET='25s' ist keine Zahl, 25 genommen' bzw. 'is not a number, using 25'. Der Faktencheck bleibt an. Dazu ein Satz unter der Variablentabelle in docs/FACTCHECK.md.
- Test: test_faktencheck_tippfehler_in_einer_zahl_schaltet_ihn_nicht_ab: Unterprozess mit MEMORY_FC_BUDGET=25s und MEMORY_FC_ZEICHEN=viel, in de und en. Das Modul ist geladen, BUDGET ist 25 und MAXZ 200, und zustand nennt beide Variablen. Vorher war faktencheck None.
- Entscheidung: Die Texte folgen der vorhandenen Bauart von faktencheck.zustand() (en/de inline über morphologie.SPRACHE) statt _t/texte_en. Das Modul soll ohne memory_server laufen, und alle seine übrigen Zustandsmeldungen sind schon so gebaut.

### H55 (niedrig, behoben): consolidate/verdichten nimmt eine Schwelle außerhalb von 0 bis 1 ohne Fehlermeldung an: über 1 meldet es 'nothing above 200% similarity', unter 0 gruppiert es alles.

- Stelle: `memory_server.py:2492 (Parameter schwelle, keine Prüfung bis zum Vergleich in Zeile 2584)` · Gruppe: sprache-archiv
- Änderung: verdichten (memory_server.py) prüft gleich am Anfang, ob schwelle zwischen 0 und 1 liegt, und gibt sonst über _t die Meldung 'Fehler: schwelle muss zwischen 0 und 1 liegen, nicht {schwelle} - nichts verglichen.' zurück. Die englische Fassung steht in texte_en.py und sagt 'threshold', weil der Parameter im englischen Werkzeug consolidate so heißt. docs/TOOLS.md hat dazu einen kurzen Absatz bekommen.
- Test: test_memory.py: test_verdichten_lehnt_schwelle_ausserhalb_von_0_bis_1_ab (80, 2.0 und -1.0 werden abgelehnt, 1.0 findet weiter die Gruppe). Vorher rot mit 'nichts ueber 8000% Uebereinstimmung', jetzt grün. Beide Sprachen von Hand geprüft.
- Entscheidung: Die Grenzen 0 und 1 sind selbst erlaubt. Der Docstring ist unverändert, er sagt schon '0 to 1'.

### H58 (niedrig, behoben): Die Prüfung auf eine Belegstärke (_BELEG = beleg|evidence, ohne Wortgrenze) zählt jedes Wort, das 'beleg' enthält, etwa 'Speicherbelegung', als Angabe, und dann bleibt der Hinweis auf die fehlende Belegstärke aus.

- Stelle: `memory_server.py:2023 (Muster), benutzt in memory_server.py:2074` · Gruppe: sprache-archiv
- Änderung: Das Muster _BELEG erkennt jetzt nur noch ganze Wörter (Belegstärke/Belegstaerke, Volltext, Abstract, unbestätigt/unbestaetigt, full text, unconfirmed, evidence level) oder einen Feldnamen mit Doppelpunkt ('Beleg:', 'Evidence:'). README.md nennt das.
- Test: test_archiv.py: test_belegstaerke_zaehlt_nur_als_angabe_nicht_als_wortteil. 'Speicherbelegung' und 'no evidence for' bekommen jetzt den Hinweis, gültige Angaben weiter nicht. Vorher rot, jetzt grün.
- Entscheidung: Ich habe den vorsichtigeren Weg gewählt: Anders als im Vorschlag zählt 'Beleg: ...' mit Doppelpunkt weiter als Angabe, so wie es die vorhandenen Tests und Einträge schreiben. Sonst bekämen bestehende Schreibweisen wie 'Beleg: geprueft am Code' plötzlich einen Hinweis. Es geht nur um den Hinweis, gespeichert wird dasselbe wie vorher.

### H60 (niedrig, behoben): Ein Link in Markdown-Fettschrift (**https://x.org/a/b**) kommt mit '**' am Ende in den Quellenschlüssel, und dann übersieht das Archiv, dass dieselbe Quelle schon dasteht.

- Stelle: `memory_server.py:2034 (_quellen: link.rstrip('.,;:/')), Muster _LINK in memory_server.py:2021` · Gruppe: sprache-archiv
- Änderung: In _quellen wird jetzt auch '*' vom Ende des Links abgeschnitten (rstrip('.,;:/*')), mit einem Kommentar dazu. README.md nennt es.
- Test: test_archiv.py: test_fetter_link_ist_dieselbe_quelle. _quellen liefert für **https://x.org/a/b** den Schlüssel 'x.org/a/b', und der zweite Eintrag meldet archiv#1 als dieselbe Quelle. Vorher rot, jetzt grün.
- Entscheidung: Ich habe das Abschneiden am Ende gewählt und '*' nicht aus _LINK ausgeschlossen. So bleibt ein Sternchen mitten in einer Adresse erhalten. Das wird zur Laufzeit gerechnet, an den gespeicherten Daten ändert sich nichts.

### H62 (niedrig, behoben): reihen(status=...) mit einem unbekannten Statuswort meldet 'Keine Reihe gefunden' statt eines Fehlers mit den erlaubten Werten.

- Stelle: `messbuch.py:868-870 (Filter) und 886 (Meldung)` · Gruppe: messbuch
- Änderung: messbuch.py, reihen: steht ein status= da, wird er nach _ein() gegen STATUS geprüft. Ein unbekannter Wert ergibt jetzt 'Fehler: Status 'lauft' gibt es nicht. Erlaubt: geplant, laeuft, ruht, ausgewertet, abgebrochen, abgeloest.' (englisch: 'There is no status ...'). Die Meldung gab es schon, eine neue Übersetzung war nicht nötig. Im README steht jetzt ein Satz dazu.
- Test: test_messbuch.py: test_reihen_weist_unbekannten_status_ab. Er scheiterte vorher mit 'Keine Reihe gefunden.' und ist jetzt grün. In beiden Sprachen per Skript geprüft, auch status='xyz' und die englischen Namen 'running' und 'planned'.
- Entscheidung: Erlaubt sind hier alle Werte aus STATUS, also auch 'ausgewertet'. Nach diesem Status zu filtern ist sinnvoll, nur setzen darf man ihn nicht von Hand (STATUS_HAND gilt nur für reihe_aendern).

### H63 (niedrig, behoben): begonnen= in reihe_anlegen und reihe_aendern nimmt unmögliche Kalenderdaten an, weil nur das Muster JJJJ-MM-TT geprüft wird.

- Stelle: `messbuch.py:356 und messbuch.py:422` · Gruppe: messbuch
- Änderung: messbuch.py: neue Hilfsfunktion _datum_pruefen. Sie prüft das Muster JJJJ-MM-TT und zusätzlich datetime.date.fromisoformat. reihe_anlegen und reihe_aendern nutzen sie beide statt der doppelten Musterprüfung. Dazu 'import datetime'. Im README steht jetzt, dass begonnen= (englisch started=) ein echtes Kalenderdatum sein muss.
- Test: test_messbuch.py: test_begonnen_braucht_ein_echtes_kalenderdatum. Er scheiterte vorher, weil 2026-13-45 angenommen wurde, und ist jetzt grün. Geprüft wird auch reihe_aendern mit 2026-02-31. In de und en per Skript geprüft.
- Entscheidung: Wie im Vorschlag bleibt die alte Fehlermeldung ('hat nicht die Form JJJJ-MM-TT'). Das kostet keinen neuen Text und keine Übersetzung. Bei 2026-02-31 ist sie etwas ungenau, aber noch verständlich.

### H65 (niedrig, behoben): reihe_aendern mit einem Feld, das nur Leerzeichen enthält (kriterium='   ', auch notiz='   '), und sonst nichts gibt die leere Antwort 'ton/d: .' statt 'Nichts zu aendern angegeben'.

- Stelle: `messbuch.py:424 (any() prüft ungestrippte Werte) und 517 (Ausgabe mit leerer getan-Liste)` · Gruppe: messbuch
- Änderung: messbuch.py, reihe_aendern: die any()-Prüfung schaut jetzt auf alle Felder gestrippt. Ein Feld nur aus Leerzeichen ergibt 'Fehler: Nichts zu aendern angegeben.' (englisch: 'Nothing to change given.') statt 'ton/d: .'.
- Test: test_messbuch.py: test_reihe_aendern_mit_nur_leerzeichen_aendert_nichts_und_sagt_es. Er prüft kriterium, notiz, plan, abgeloest_durch, status, begonnen und baut_auf mit je drei Leerzeichen. Vorher scheiterte er mit 'bild/LK: .', jetzt ist er grün. In de und en geprüft.
- Entscheidung: Den zweiten Vorschlag, eine Prüfung auf ein leeres 'getan' kurz vor dem Commit, habe ich weggelassen. Ich habe nachgesehen: jeder Zweig, der nach der Eingangsprüfung durchläuft, schreibt etwas in 'getan' oder bricht mit einem Fehler ab. Eine zweite Prüfung würde also nichts mehr abfangen.

### H66 (niedrig, behoben): frugal-memory-import nimmt nur das erste Ordnerargument und übergeht jedes weitere ohne Warnung.

- Stelle: `import_memos.py:158-162` · Gruppe: rand
- Änderung: import_memos.py main(): bei mehr als einem Ordnerargument Abbruch mit Rückgabe 2 und der Meldung über _t (englisch in texte_en.py: 'only one folder at a time, not {n} ({ordner}) - nothing imported.'). docs/IMPORT.md sagt jetzt, dass ein zweiter Ordner abgewiesen wird.
- Test: test_import_lehnt_einen_zweiten_ordner_ab (test_memory.py) prüft beide Sprachen, Rückgabe 2, dass nichts importiert wird und dass keine Datei entsteht. Vorher gescheitert (rc 0, 'Wuerde uebernehmen: 1 Absaetze'), jetzt grün.
- Entscheidung: Ich habe den vorsichtigeren Weg genommen: abweisen statt die Ordner nacheinander zu importieren. Ein halber Import mit einem Fehler im zweiten Ordner wäre schwerer zu durchschauen als gar keiner.

### H70 (niedrig, behoben): frugal-memory-nachziehen --dry-run meldet 'nichts geschrieben', stellt eine vorhandene Datei aber dauerhaft auf WAL um und legt eine fehlende als leere Datei an.

- Stelle: `nachziehen.py:69-71 (Aufruf von _connect vor dem Probelauf), memory_server.py:610-611` · Gruppe: rand
- Änderung: Neuer Schalter memory_server.WAL_UMSTELLEN (Vorgabe True). _connect() ruft _wal_einschalten nur auf, wenn er gesetzt ist. nachziehen.py setzt ihn im Probelauf auf False und im finally wieder zurück. Der Fall mit fehlender Datei war schon durch H17 behoben, da kommt Rückgabe 2 und es wird nichts angelegt. Vermerk in docs/DESIGN.md.
- Test: test_nachziehen_probelauf_stellt_die_datei_nicht_auf_wal_um: legt eine Datei im Modus DELETE an und lässt --dry-run laufen. Danach muss der Modus noch 'delete' sein, eine normale Verbindung muss weiter auf WAL umstellen. Vorher gescheitert ('wal'), jetzt grün.
- Entscheidung: Eine nur lesende Verbindung wie beim Import geht hier nicht, weil der Probelauf in einer Transaktion schreibt und dann zurückrollt. Deshalb unterbleibt nur die WAL-Umstellung, die an der Datei hängen bliebe. Die Transaktion funktioniert auch ohne WAL.

### H71 (niedrig, doku_korrigiert): MEMORY_FC_OFF (oder MEMORY_FC_AUS) schaltet den Faktencheck bei jedem nicht leeren Wert ab, also auch bei 0, false oder no. Die Doku sagt nur 'set to 1'.

- Stelle: `faktencheck.py:112 (AUS = bool(_umgebung(...))); docs/FACTCHECK.md:233` · Gruppe: rand
- Änderung: docs/FACTCHECK.md: jeder nicht leere Wert schaltet ab, auch 0 und false. Wer einschalten will, lässt die Variable leer oder ungesetzt. Dazu ein Kommentar im Modulkopf von faktencheck.py.
- Test: Kein neuer Test, das Verhalten bleibt gleich.
- Entscheidung: Ich habe den vorsichtigeren Weg gewählt und nur die Doku geändert. Würde man 0/false/no als 'an' lesen, könnte der Faktencheck für jemanden anspringen, der die Variable bisher anders gesetzt hat, und dann gingen Notizen ins Netz. Bei einem Irrtum ist 'aus' die sichere Seite.

### H76 (niedrig, behoben): Beim Import (frugal-memory-import) sucht zeitstempel() 'modified:' im ganzen Text statt nur im Frontmatter. Eine Zeile 'modified: 2020-01-01' irgendwo im Rumpf wird so zum Datum des Eintrags.

- Stelle: `import_memos.py:92-99 (Regex mit re.M in Zeile 94, Aufruf in Zeile 232)` · Gruppe: rand
- Änderung: import_memos.zeitstempel() sucht 'modified' nur in dem Block, den FRONTMATTER findet und den _ist_frontmatter() als echten Kopf anerkennt. Sonst nimmt es die Dateizeit. docs/IMPORT.md sagt jetzt 'never from the body'.
- Test: test_import_nimmt_modified_nur_aus_dem_frontmatter prüft drei Fälle: eingerücktes modified im Rumpf, einen Prosablock zwischen zwei Linien und einen echten Kopf mit modified, das zusätzlich im Rumpf vorkommt. Vorher gescheitert ('Rumpf als Datum'), jetzt grün.
- Entscheidung: Ich verwende dieselbe Kopf-Erkennung wie rumpf(). So gilt als Datum genau das, was auch als Kopf abgeschnitten wird.

### H77 (niedrig, doku_korrigiert): Das README nennt für Claude Desktop nur den Linux-Pfad ~/.config/Claude/claude_desktop_config.json. Claude Desktop gibt es offiziell aber nur für macOS und Windows, wo die Datei woanders liegt.

- Stelle: `README.md:152` · Gruppe: rand
- Änderung: README.md: für Claude Desktop stehen jetzt ~/Library/Application Support/Claude/ (macOS) und %APPDATA%\Claude\ (Windows). ~/.config/Claude/ ist nur noch für inoffizielle Linux-Builds genannt.
- Test: Keiner, reine Doku.
- Entscheidung: Die Pfade stammen aus der Doku von Claude Desktop, wie im Befund. Ich habe sie hier nicht nachgeprüft, es gibt kein Netz und kein macOS oder Windows.

### H78 (niedrig, nicht_behoben): Das Schema braucht SQLite 3.31 (GENERATED-Spalten) und der Sprachwechsel sogar 3.35 (ALTER TABLE DROP COLUMN). Das README nennt nur 'SQLite with FTS5 — included in standard CPython builds' und keine Mindestversion.

- Stelle: `README.md:91; memory_server.py:1204-1205 und 1264-1266` · Gruppe: rand
- Änderung: Keine.
- Test: Keiner. Die Prüfung gibt es schon: SQLITE_MINDESTENS = (3, 35) in memory_server.py mit der Meldung 'SQLite {version} ist zu alt ...' (0.5.1 H4).
- Entscheidung: Der Fehler zeigt sich am aktuellen Stand nicht mehr. Das README nennt schon 'SQLite 3.35 or newer with FTS5' samt der Ablehnung mit Meldung, und der Code prüft die Version, bevor das Schema angelegt wird. Der Befund beschreibt einen älteren Stand.

### H80 (niedrig, behoben): Im Gast- und Archivbetrieb bekommen Nummern ab 100000 keinen Namen, weil _NUMMER_AUS höchstens fünf Ziffern zulässt.

- Stelle: `memory_server.py:694 (_NUMMER_AUS), ebenso 817-818 (Rücknahme des eigenen Namens, \d{1,5})` · Gruppe: datenbank
- Änderung: _NUMMER_AUS, _VERWEIS_AUS und die Rücknahme in _ohne_eigenen_namen lassen jetzt \d{1,19} zu. _benannt fragt nur Nummern bis _GROESSTE_ID nach, sonst käme ein OverflowError. Vor Farben wie #202020 schützt weiter der bekannt-Filter.
- Test: test_memory.py: test_sechsstellige_nummer_bekommt_den_namen. Der Test prüft #100000 und [[100000]] mit Namen, #202020 ohne, die Rücknahme im Archiv und eine 19-stellige Nummer ohne Absturz. Vorher scheiterte er, jetzt ist er grün. Angepasst habe ich test_namen_kommen_nur_vor_nummern: Der Farbfall ruft _mit_namen jetzt mit bekannt={72} auf, so wie _benannt es tut.
- Entscheidung: Ich habe den Vorschlag übernommen. messbuch.py (_NACKTE_NUMMER, _BEREICH mit \d{1,5}) habe ich nicht angefasst, weil es nicht zur Befundstelle gehört.

### H84 (niedrig, behoben): Ein relatives MEMORY_DB (ebenso ARCHIVE_DB oder MESSBUCH_DB) wird gegen den Arbeitsordner aufgelöst, den der Client beim Start setzt. Dadurch öffnet jedes Projekt still eine eigene Datei.

- Stelle: `memory_server.py:64-65 (_db_pfad: Path(os.environ[umgebung]).expanduser() ohne Auflösung oder Warnung)` · Gruppe: datenbank
- Änderung: main() ruft nach dem Einrichten _relativen_pfad_melden für die zuständige Variable auf (MEMORY_DB, ARCHIVE_DB oder MESSBUCH_DB). Ein relativer Wert wird auf stderr gemeldet, zusammen mit dem aufgelösten absoluten Pfad. README und docs/DESIGN.md raten jetzt ausdrücklich zum absoluten Pfad.
- Test: test_memory.py: test_relativer_datenbankpfad_wird_gemeldet. Der Test läuft im Unterprozess in einem Wegwerfordner, für alle drei Betriebsarten. Er prüft, dass ein absoluter Pfad keine Warnung bringt und keine Datei angelegt wird. Vorher scheiterte er, jetzt ist er grün.
- Entscheidung: Es bleibt bei der Warnung, die Auflösung ändert sich nicht. Ein Auflösen gegen den Skriptordner wäre ein Bruch, wie der Befund selbst sagt.

### H86 (niedrig, doku_korrigiert): MEMORY_TOOLS_OFF wirkt im --messbuch-Betrieb nicht, und das README sagt das nicht.

- Stelle: `README.md:141-145 (Code: memory_server.py:4017-4032)` · Gruppe: rand
- Änderung: README.md beim Absatz zu MEMORY_TOOLS_OFF: gilt nur für Gedächtnis und Archiv, das Messbuch (--messbuch) übergeht die Variable und sagt das auf stderr.
- Test: Keiner, reine Doku. Das gewollte Verhalten deckt schon ein vorhandener Test ab.
- Entscheidung: Ich habe nur die Doku geändert, weil das Verhalten so gewollt ist. Die Werkzeugbeschreibungen bleiben unverändert und kosten keine zusätzlichen Zeichen.

### H87 (niedrig, behoben): test_en_server_startet_als_skript prüft nur, dass kein 'Traceback' auf stderr steht, nicht den Rückgabewert.

- Stelle: `test_memory.py:3014-3025` · Gruppe: rand
- Änderung: test_en_server_startet_als_skript prüft zusätzlich 'assert lauf.returncode == 0, lauf.stderr[-600:]'.
- Test: Der Test selbst ist grün. Ein Abbruch per SystemExit ohne Traceback würde ihn jetzt scheitern lassen; nachgestellt hat das der Prüfer in t87.py.
- Entscheidung: Ich habe keine Störung in den Code eingebaut, nur damit der Test einmal rot wird. Die Lücke ist durch den Beleg des Prüfers nachgewiesen.

## Durch 0.5.1 schon behoben

- H3: Altbestand ohne Sprachmarke, geöffnet mit MEMORY_LANG=en: Der Umbau wurde festgeschrieben, bevor die Sprache geprüft war. Die Datei stand danach als 'de' da, trug aber englisch gerechnete Stämme, und die Meldung sagte 'nothing done'. (Mit 0.5.0 (alt): Ablehnung 'nothing done', aber in der Datei steht danach sprache='de', einheit='umschrift1', und die Stämme sind englisch neu gerechnet ('die hauser stehen an den strassen prob'). Mit 0.5.1: dieselbe Ablehnung, die Datei bleibt unverändert (einheit='xx', keine Sprachmarke, stems='AL)
- H5: Ein unbekannter Wert für MEMORY_LANG (de_DE, german) wird ohne jede Meldung übergangen, und es entsteht eine englische Datei. (Skript h5.py: Am neuen Stand steht auf stderr "MEMORY_LANG='de_DE' is unknown (valid: en, de) - treated as unset, language now 'en'", am alten Stand fehlt diese Meldung. Dass der Wert nicht in de umgedeutet wird, ist gewollt (Kommentar memory_server.py:336-340, Test test_unbekannte_sprache_wird_gewa)
- H6: Ein Gast auf einer nicht vorhandenen Datei bekommt den rohen Fehler 'unable to open database file' ohne den Pfad. (Skript h6.py: Am neuen Stand kommt "Memory 'chrometop' cannot be opened: .../gibtsnicht/x.db (unable to open database file) - nothing done. Is the path right...", am alten Stand nur "UnexpectedToolError: Error executing tool recall".)
- H8: nachziehen und der Import geben ihre Meldungen nur auf Deutsch aus, auch bei englischer Datei ('Woerterbuch: 11 Woerter', 'Geschrieben.'). (Am neuen Stand kommt 'Imported: 1 paragraphs...', 'Language: en', 'Word directory: 4 words', 'Written.'. Am alten Stand kommt 'Uebernommen...', 'Woerterbuch: 4 Woerter', 'Geschrieben.'. Rest am neuen Stand: Nur die Fehlerzeilen des Imports bleiben deutsch, etwa 'Kein Ordner: ...' und 'Keine *.md in )
- H13: Nach bearbeiten/edit übernimmt der Nachfolger die gemerkten Frage-Paare der Rückkopplung nicht. Die Korrektur eines Tippfehlers löscht so still den Vorrang. (sicht-3/t2.py. 0.5.1: paare [('messung pegelstand', 7), ('messung pegelstand', 9)], recall ergibt zeige("9,8") mit Vermerk. 0.5.0: paare [('messung pegelstand', 7)], recall ergibt zeige("8,9") ohne Vermerk.)
- H16: Im Archiv- und Gastbetrieb setzte die Namenshülle vor jede Nummer im Treffertext den eigenen Namen, also auch vor "issue #12" und "PR #17". (sicht-4/t2.py (ARCHIV=True, nur Eintrag #1): Stand 0.5.0 zeigt "issue archiv#812 und PR archiv#917 ... siehe auch archiv#1", Stand 0.5.1 zeigt "issue #812 und PR #917 ... siehe auch archiv#1". Dass vorhandene Nummern weiter benannt werden, verlangt test_archiv.py:198 (assert "Rang archiv#1"). Der Do)
- H18: Die Abweisung nach einem Sprachwechsel bei laufendem Server nannte ein nicht gesetztes MEMORY_LANG und riet zum Zurückstellen per nachziehen statt zum Neustart. (Der Stand 0.5.0 meldet: "...der Server laeuft mit MEMORY_LANG='de'... oder mit MEMORY_LANG=de einmal nachziehen.py laufen lassen". Der Stand 0.5.1 meldet: "Dieses Gedaechtnis ist inzwischen auf Sprache 'en' umgestellt, der Server folgt der Datei nur beim Start und laeuft noch mit 'de' - nichts getan)
- H19: nachziehen gab auch im englischen Betrieb nur deutsche Meldungen aus. (Der Stand 0.5.0 schreibt unter MEMORY_LANG=en am Ende "Geschrieben.". Der Stand 0.5.1 schreibt "Language: en ... --dry-run: nothing written." bzw. "Written.". Im Code steht dazu der Kommentar "0.5.1 Nr. 51".)
- H25: edit nahm bis 0.5.0 nur eine nackte Zahl an und hatte deshalb keinen Schutz vor Nummern eines fremden Gedaechtnisses. (0.5.1: bearbeiten(id="#1") ergibt 'Stored #3 ... Marked as superseded: #1'; bearbeiten(id="fremd#2") ergibt 'Error: fremd#2 belongs to memory fremd ... nothing done'. 0.5.0: '"#1" Error: ##1 does not exist'. Kommentar im Code: 0.5.1 Nr. 60.)
- H26: edit(kind="all") und remember(kind="all") speicherten bis 0.5.0 still ohne Art, statt den Wert abzulehnen. (0.5.1: bearbeiten(id=2, art='all') und remember(..., 'all') ergeben 'Error: Unknown kind: all ... nothing stored', ebenso mit 'alle'. 0.5.0: 'Stored #2 ... as unsorted'. Docstring nennt 0.5.1 Nr. 59.)
- H31: Rohe Ausnahmen statt einer Fehlermeldung bei edit(id=2**64) und bei remember mit einem einzelnen Surrogatzeichen im Text. (In 0.5.1 liefert call_tool("edit",{"id":2**64}) „Error: #18446744073709551616 is not a valid number.“, im alten Stand (s5.py) „EXC UnexpectedToolError“. Surrogat in s4.py über einen echten stdio-Server: keine Antwort in 8 s, die nächste Anfrage geht normal, die Zahl der Einträge ist unverändert.)
- H44: Die Beschreibung von verdichten behauptete, themen lese die Marke wie recall samt Untermarken, obwohl themen exakt vergleicht. (In 0.5.0 (alt/memory_server.py:2038) steht "reading as recall and themen". In 0.5.1 steht nur noch "Same reading as recall: ... sub-tags are included". Die englische Fassung (werkzeuge_en.py:128) sagt "as in recall". themen nennt keinen Untermarken-Abgleich mehr.)
- H59: Ein Gast auf eine fehlende Datei bekam einen rohen 'OperationalError: unable to open database file' statt einer Meldung mit Name und Pfad. (0.5.0: 'EXC OperationalError unable to open database file'. 0.5.1: Abgelehnt "Memory 'chrometop' cannot be opened: …/fehlt/nix.db (unable to open database file) - nothing done. Is the path right…" (über _nicht_zu_oeffnen).)
- H61: Fremde Namen, die mit '_' oder einer Ziffer anfangen und auf den eigenen Namen enden (z. B. '1-host#5' bei NAME=host), wurden als eigene Nummern angenommen. (0.5.0: '1-host#5' -> [1,2,3,4,5], '_host#5' -> [5], '1host#5' -> [1,5]. 0.5.1: alle drei werden abgewiesen mit "… belongs to memory '1-host' …", und nur 'host#5' ergibt [5]. Auch _ohne_eigenen_namen lässt '1-host#5' und '_host#5' unverändert.)
- H67: Ein unbekannter Wert in MEMORY_LANG (etwa 'german') galt still als nicht gesetzt. (0.5.1: 'MEMORY_LANG=german fmpy -c import memory_server' schreibt auf stderr: "frugal-memory: MEMORY_LANG='german' is unknown (valid: en, de) - treated as unset, language now 'en'." 0.5.0 bleibt beim selben Aufruf stumm. Test test_memory.py:3543 (0.5.1 Nr. 38).)
- H68: Die Meldung zum Sprachkonflikt nannte pip- und uvx-Nutzern nur 'nachziehen.py' und nicht frugal-memory-nachziehen. (0.5.0 alt/memory_server.py:740-746 nennt nur nachziehen.py. 0.5.1 sagt '... nachziehen.py{schalter} laufen lassen, als Paket installiert frugal-memory-nachziehen{schalter}', die englische Fassung ebenso, und im Archiv steht --archiv dabei. Nebenbefund: die Gast-Meldung zum Schemastand (memory_server)
- H72: MEMORY_TOOLS_OFF wirkt im Messbuchbetrieb nicht, und das geschah bis 0.5.0 ohne jede Meldung. (0.5.1: memory_server.py --messbuch mit MEMORY_TOOLS_OFF=edit gibt auf stderr aus: 'frugal-memory: MEMORY_TOOLS_OFF does not apply to the lab notebook - all tools stay.' 0.5.0 hat diese Prüfung nicht (grep findet dort nur _AUS_ROH, keine Warnung).)
- H73: Auf dem dokumentierten Rückweg von edit (erst die neue Id vergessen, dann forget(alt, undo=True)) meldete der Server 'both count now', obwohl der Nachfolger gerade vergessen worden war. (0.5.0: '#1 was superseded by #2 - both count now.' 0.5.1: '#1 was superseded by #2; #2 is itself superseded.' Der Fall ist im Code mit Kommentar (0.5.1 Nr. 42) und in docs/TOOLS.md:207-211 festgehalten.)
- H74: Ohne Ordnerangabe riet der Import den Claude-Code-Ordner, indem er nur '/' durch '-' ersetzte. Claude Code ersetzt aber jedes Zeichen außer Buchstaben und Ziffern, deshalb lag das Raten bei '.' oder '_' daneben. (Im selben Verzeichnis liefert 0.5.1 '~/.claude/projects/-home-user--cache-fm051-sicht-18/memory', 0.5.0 dagegen '-home-user-.cache-fm051-sicht-18'. 0.5.1 nutzt re.sub(r'[^A-Za-z0-9]', '-', cwd). Das entspricht der Form der echten Ordner unter ~/.claude/projects (Punkt wird zu '--'). Doku)
- H75: import_memos.py las die Notizen mit read_text() ohne Angabe der Kodierung. Unter Windows (cp1252) wurden UTF-8-Umlaute dadurch verstümmelt, oder der Import brach ab. (0.5.0, import_memos.py:167: 'text = pfad.read_text()'. 0.5.1, Zeile 225: read_text(encoding='utf-8-sig'). Eine Datei, die kein UTF-8 ist, wird mit Meldung übersprungen (Kommentar 0.5.1 Nr. 20). docs/IMPORT.md:24-25 beschreibt das so. Einen Windows-Lauf habe ich nicht nachgestellt, das Urteil stützt )
- H79: remember/edit mit kind="all" speicherte still als unsorted, statt den Wert abzulehnen. (s79.py mit MEMORY_LANG=en: Der alte Stand antwortet 'Stored #1 ... as unsorted', der Stand 0.5.1 'Error: Unknown kind: all. Possible: interface, pitfall, ... - nothing stored.' Dasselbe gilt für 'alle'. edit('1', art='all') wird in 0.5.1 ebenfalls abgelehnt. Der Kommentar nennt den Fix 0.5.1 Nr. 59.)
- H83: recall mit NUL in marke meldete 'Invalid query: unterminated string' und nannte die Marke nicht als Ursache. (t83.py. 0.5.0: "'x\x00proj' -> Invalid query: unterminated string / Tip: put special characters in double quotes". 0.5.1: "Error: a NUL character in the tag - nothing done." (auch für 'xproj\x00' und '\x00').)
- H85: Die Testläufe ließen ihre Wegwerfordner im TMPDIR liegen. (Am alten Stand hinterließ ein einziger Lauf von test_messbuch.py 27 neue mbtest-*-Ordner (die habe ich danach gelöscht). Am Stand 0.5.1 liefen alle drei Testdateien (35/35, 23/23 und 171/171 bestanden), und die Liste von ~/.cache/fm051/tmp war vorher und nachher gleich. Jede Datei legt jet)

## Reine Kosmetik, nichts getan

- H24: Die Zerlegung eines einzelnen sehr langen Wortes aus lauter Buchstaben waechst quadratisch mit der Laenge. (zerlege('a'*n): bei 10k 0,23 s, bei 20k 0,96 s, bei 40k 3,95 s, also quadratisch. remember('x '+'a'*60000) dauert 1,51 s.)
- H33: Steht dieselbe Marke mehrfach im Feld, kommt die Warnung zur neuen Marke oder zum Art-Wort genauso oft. (s1.py, Antwort auf remember mit drei gleichen Marken: dieselbe Warnzeile dreimal. Beim Art-Wort ebenso.)
- H45: Hat ein Projekt genau einen Eintrag, steht im Titelindex von themen „1 entries under …“ bzw. „1 Eintraege unter …“, ohne Einzahl. (s43.py: "1 entries under probe - full text via show(\"<id>\"), search via recall(query, tag=\"probe\")." Das gilt für 0.5.0 und 0.5.1 gleich.)
- H54: Die Tafel von topics()/themen() kürzt die Artnamen in der Kopfzeile auf 6 Zeichen ('interf', 'pitfal', 'decisi', 'workfl', 'unsort'), im Archiv entsprechend 'findin', 'resour' usw. (f"{_art_aus(k)[:6]:>6}". Mein Lauf am Stand 0.5.1 zeigt dieselbe Kopfzeile wie am Stand 0.5.0. Die Spaltenbreite 6 ist absichtlich knapp gehalten. Die Kürzel lassen sich eindeutig auflösen, und die Art steht ausgeschrieben an jedem Treffer von recall/zeige. Eine Folge für die Nutzung hat das nicht.)
- H56: Die Ausgabe von frugal-memory --help nennt MEMORY_TOOLS_OFF nicht, das steht nur im README. (_HILFE endet mit 'The file: MEMORY_DB (ARCHIVE_DB, MESSBUCH_DB), language: MEMORY_LANG=en|de.' MEMORY_TOOLS_OFF ist im README in Zeile 141 und in docs/TOOLS.md in Zeile 27 beschrieben. Wer sie falsch schreibt, bekommt seit 0.5.1 beim Start eine Warnung (_werkzeuge_aus_pruefen). Falsch ist an der Hil)
- H82: Doppelte Ids in ersetzt= oder vergessen (etwa '1-1' oder '1,1') legen doppelte Veraltet-Vermerke an und melden die Nummer zweimal. (t82.py: _ids('1-1') -> [1, 1]. veraltet danach [(1,1,2),(2,1,2)], nach vergessen('2,2') zusätzlich zwei Zeilen für #2. zeige('1') zeigt korrekt '[VERALTET, ersetzt durch #2]'.)

## Widerlegt

- H9: recall meldet jede andere Datenbankstörung als 'Ungueltige Suchanfrage' mit dem Tipp zu Anführungszeichen, weil _suche jeden OperationalError so behandelt. (Skript h9.py: Die Sperre schlägt schon beim Öffnen und bei der Schemaprüfung in _connect zu, und recall endet mit 'Error executing tool recall'. Die Suche selbst wird gar nicht erreicht, die Meldung 'Ungueltige Suchanfrage' kommt also nicht. Eine beschädigte Datei wirft DatabaseError, nicht Operatio)
- H57: recall(limit=0) soll 'No hits for: ...' melden, obwohl es Treffer gibt. (In Zeile 2924 steht limit = max(1, min(int(limit), 50)), limit=0 wird also auf 1 angehoben. Mein Lauf zeigt das am Stand 0.5.1 und am Stand 0.5.0 gleich: '1 hit for 'sqlite' - preview, full text via show("1"): #1 [pitfall] ...'.)

## Mängel aus der Durchsicht der neuen Commits

- [mittel] Eine ungültige Marke in einer Markenliste macht die ganze Suche zunichte (Rückschritt durch H7): recall und verdichten lehnen jetzt die ganze Anfrage ab, sobald irgendeine der genannten Marken keine Buchstaben oder Ziffern hat. Mit 0.5.0 fand recall(query, marke="hafen,++") die Treffer unter hafen, weil die leere Phrase für '++' nur nichts beitrug. Jetzt kommt bloß der Hinweis auf themen("++") zurück, auch für die gültige Marke hafen. Laut Befundbericht war nur der Fall gemeint, in dem allein
- [niedrig] SQLite-Prüfung (H4) lehnt auch die Neuanlage ab, die mit 3.31 bis 3.34 lief: Die Prüfung auf SQLITE_MINDESTENS=(3,35) läuft bei jeder Einrichtung, also auch bei einer frischen Datei. Eine frische Datei braucht aber nur generierte Spalten (ab 3.31). _speicher_anlegen setzt 'einheit' gleich mit, deshalb erreicht die Neuanlage _index_umbauen und dessen DROP COLUMN gar nicht. Mit SQLite 3.31 bis 3.34 lehnt 0.5.1 deshalb schon die Neuanlage ab, die mit 0.5.0 ging. Eine fertige 
- [niedrig] Prüfstand misst nach H48 einen anderen Prüfsatz, ohne Hinweis in der Doku: Der Deckel für seltene Stämme beim Bilden der schweren harmlosen Paare war bisher max(2, n//20) und ist jetzt fest 25 (DECKEL_SELTEN). Auf dem echten Bestand mit über 1.000 Einträgen lag der alte Deckel bei 50 oder mehr. Bei gleicher Datenbank und gleichem Seed kommt jetzt also ein anderer Satz schwerer Paare heraus. Die Kennzahlen in docs/FACTCHECK.md und in der CLAUDE.md (67 % richtig, 9 % Fehla
- [niedrig] Neue Ablehnungen (H1, H2) enden in nachziehen mit rohem Traceback: _fremde_datei_pruefen und _betriebsart_pruefen werfen Abgelehnt in _connect. nachziehen.py fängt Abgelehnt nirgends ab. Ein vertippter MEMORY_DB auf eine fremde Datei oder auf ein Archiv, also genau die Fälle aus H1 und H2, ergibt deshalb einen Python-Traceback mit Rückgabe 1 statt einer Zeile auf stderr. H17 hat für den fehlenden Pfad dagegen eine saubere Meldung mit Exit 2 gebaut. Die Datei blei
- [niedrig] nachziehen.py bricht bei den neuen Ablehnungen mit einem Traceback ab statt mit einer klaren Meldung: Die neuen Prüfungen aus H1 und H2 lösen in _connect() ein Abgelehnt aus. Gemeint sind eine fremde SQLite-Datei und ein Archiv ohne --archive. nachziehen.py fängt Abgelehnt nirgends ab. Der Nutzer sieht deshalb einen Python-Traceback von 14 Zeilen mit Rückgabe 1, und die eigentliche Meldung steht erst in der letzten Zeile. Für eine fehlende Datei hat H17 eine saubere Meldung mit Rückgabe 2 gebaut, 
- [niedrig] Gast im falschen Modus auf einer 0.5.0-Datei bekommt einen Rat, der nicht hilft: In _connect_lesend kommt die Prüfung des Schemastands vor _betriebsart_pruefen. Ein Gast ohne --archive auf einer 0.5.0-Archivdatei liest deshalb: 'steht auf Schemastand 6 ... dort einmal ein Werkzeug aufrufen (etwa recall)'. Ruft der Besitzer auf derselben Datei ohne --archive recall auf, lehnt der Server ab ('ist ein Literaturarchiv'). Mit --archive klappt die Migration, aber der Gast bekommt da
- [niedrig] Die gemeldeten Werkzeugkosten 11.571 Zeichen und 229 frei sind veraltet: Der Freigabetext an den Nutzer und die Berichte der Gruppen datenbank, schreiben und sprache-archiv nennen 11.571 Zeichen und 229 frei. Über einen echten stdio-Client gemessen, so wie der Deckel-Test zählt, kostet HEAD 11.641 Zeichen im deutschen Hausbetrieb. Bis zum Deckel von 11.800 sind also noch 159 frei. Der Zuwachs von 70 Zeichen kommt aus H42 (ids: int | str, plus 102) und dem kürzeren seit

Erledigt laut Abschluss:

- Marke ohne Buchstaben in einer Liste (H7-Rückschritt): recall und verdichten lehnen jetzt nur noch ab, wenn ALLE genannten Marken unsuchbar sind. Steht daneben eine gültige Marke, etwa bei marke="hafen,++", wird nur '++' übergangen, und am Kopf der Antwort steht der Hinweis auf themen("++"). Neuer Text mit englischer Fassung, in beiden Sprachen geprüft. docs/TOOLS.md ist nachgezogen.
- SQLite-Prüfung (H4): Für eine neue Datei reicht jetzt SQLite 3.31, denn sie braucht nur generierte Spalten. Die Grenze 3.35 gilt nur noch in _index_umbauen, und auch nur dann, wenn die Spalten ncontent/ntags schon da sind, also DROP COLUMN wirklich ansteht. Die Prüfung steht vor dem ersten DROP, und die Ablehnung rollt die Transaktion zurück. Gewählt habe ich den vorsichtigeren Weg: Unter 3.31 wird weiterhin jede Einrichtung abgelehnt. Der alte H4-Test baut jetzt einen echten Umbau nach (0.5.0-Stand, alte einheit), statt eine frische Datei zu nehmen. README und DESIGN.md sagen jetzt: neue Datei ab 3.31, Umbau ab 3.35. Einschränkung: Getestet ist das nur mit vorgetäuschter Versionsnummer. Mit einer echten SQLite 3.31 bis 3.34 lief es nicht.
- Prüfstand mit festem Deckel (H48): Den vorsichtigeren Weg genommen, also nur die Doku, kein neuer Schalter. docs/FACTCHECK.md vermerkt jetzt im Abschnitt zum Satz, dass die schweren Paare seit 0.5.1 mit dem festen Deckel 25 gezogen werden statt mit n/20. Die Zahlen 70 Paare, 67 % richtig und 9 % Fehlalarme sind deshalb mit einem Nachlauf nicht direkt vergleichbar.
- nachziehen.py und Import bei fremder Datei oder Archiv ohne --archive (beide Meldungen zusammen behoben): Statt eines Tracebacks mit Rückgabe 1 kommt jetzt eine Zeile auf stderr mit Rückgabe 2, wie beim fehlenden Pfad (H17). Das gilt für nachziehen mit und ohne --dry-run und für den echten Import, bei dem auch die Sprachablehnung so gemeldet wird. Die Datei bleibt dabei unverändert, und der Test prüft das mit.
- Gast im falschen Modus auf einer 0.5.0-Datei: In _connect_lesend kommt _betriebsart_pruefen jetzt vor der Prüfung des Schemastands. Ein Gast ohne --archive auf einem Archiv mit Stand 6 hört deshalb sofort, dass der Schalter fehlt.
- Werkzeugkosten nachgemessen (nur die Zahl, im Code war nichts zu tun): Gezählt wie im Deckel-Test, also name, description und inputSchema aus list_tools. Ergebnis: deutsch Haus 11.641, englisch 10.300, Archiv 11.387 (de) und 10.385 (en), Gast 4.224 (de) und 3.456 (en). Bis zum Deckel von 11.800 sind noch 159 Zeichen frei, nicht 229. Dieser Nachtrag ändert keine Werkzeugbeschreibung. Die Zahl des Gutachters stimmt bis auf 1 Zeichen beim englischen Archiv (10.384).

Anmerkungen des Abschlusses:

- Kein Befund ist offen geblieben. Eine Beobachtung habe ich bewusst nicht angefasst, weil sie nicht beauftragt war: Der Probelauf des Imports (--dry-run) auf einer fremden Datei wie kunden.db lehnt nicht ab. Er meldet stattdessen 'Stand 0, der echte Import hebt auf 7'. Der echte Import lehnt danach sauber ab, die Datei bleibt unberührt.
- Noch ein Hinweis: Wer auf SQLite 3.31 bis 3.34 eine ältere Datei umbaut, liest weiterhin 'braucht mindestens 3.35', obwohl eine neue Datei mit derselben SQLite geht. Ich habe denselben Text behalten, damit keine neue Meldung dazukommt. Der Rat (uvx nehmen) stimmt trotzdem.
