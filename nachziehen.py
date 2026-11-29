#!/usr/bin/env python3
"""Rechnet die abgeleiteten Spalten neu und bringt das Markenverzeichnis in Deckung.

Warum es das braucht: `mem.stems` und `mem.teile` sind Momentaufnahmen.
`teile` haengt am Vokabular des Augenblicks, `stems` an den Regeln in
morphologie.py - und beide werden nur beim Einfuegen gerechnet. Ein UPDATE auf
`tags` (so geschehen in migration_marken.py) oder eine geaenderte Stemmer-Regel
laesst sie lautlos driften; gemessen waren es 27 Eintraege, davon 20, deren
Projektmarke fuer die Stammsuche unsichtbar war (#1424).

Nach jedem Eingriff laufen lassen, der `content` oder `tags` ausserhalb von
`remember` anfasst, und nach jeder Aenderung an morphologie.py.

    python3 nachziehen.py [--dry-run] [--archive]

--dry-run (--probe) zeigt nur an, was sich aendern wuerde; --archive (--archiv) nimmt sich das
Literaturarchiv vor (archive.db bzw. ARCHIVE_DB) statt des Gedaechtnisses.

Ohne MEMORY_LANG bleibt die Datei in ihrer Sprache (memory_server._sprache_folgen).
Mit MEMORY_LANG in der anderen Sprache wird sie umgerechnet - so wechselt man.
"""

import sys

import memory_server
import morphologie
from memory_server import (
    _connect, _kanonisch_nachtragen, _marken_nachtragen, _nachziehen, _t,
    _vokabel_nachtragen,
)


HILFE = """usage: frugal-memory-nachziehen [--dry-run] [--archive]

Recomputes the derived search columns and the word and tag directories.
Run it after editing the database by hand or switching MEMORY_LANG.
  --dry-run   only show what would change (also --probe)
  --archive   work on the literature archive instead (also --archiv)"""

# Jeder Schalter in beiden Sprachen; Unbekanntes wird abgewiesen, bevor die
# Datei auch nur geoeffnet ist (bis 0.3.0 legte `--help` sie an und schrieb).
SCHALTER = {"--probe": "probe", "--dry-run": "probe",
            "--archiv": "archiv", "--archive": "archiv"}


def main() -> int:
    if "-h" in sys.argv[1:] or "--help" in sys.argv[1:]:
        print(HILFE)
        return 0
    unbekannt = [a for a in sys.argv[1:] if a not in SCHALTER]
    if unbekannt:
        print(f"frugal-memory-nachziehen: unknown option {', '.join(unbekannt)} - nothing done.\n\n{HILFE}",
              file=sys.stderr)
        return 2
    gewollt = {SCHALTER[a] for a in sys.argv[1:]}
    probe = "probe" in gewollt
    # Die Meldung nennt den Schalter, der getippt wurde (0.5.1 Nr. 51).
    probe_schalter = next((a for a in sys.argv[1:] if SCHALTER[a] == "probe"), "")
    if "archiv" in gewollt:
        memory_server._archiv_einrichten()
    # Rechnet ohnehin alles in der Sprache des Servers neu (MEMORY_LANG, sonst
    # die der Datei), darf
    # also auch die Sprachmarke der Datei umschreiben. Mit --probe wird sie
    # wie alles andere zurueckgerollt.
    # Zurueckgesetzt wird im finally: wer main() aus einem laufenden Prozess
    # ruft (die Tests), behielte sonst die Erlaubnis fuer jede spaetere Verbindung.
    # Vor _connect(): das hebt eine aeltere Datei schon beim Oeffnen an, und danach
    # meldeten beide Laeufe "0 Eintraege weichen ab" - kein Wort vom Umbau und vom
    # neuen Stand, an dem Server mit altem Code scheitern (zweite Durchsicht).
    # Nachziehen setzt einen Bestand voraus. Ein vertippter Pfad bekam sonst
    # Ordner und leere Datei, und "Geschrieben." klang nach dem echten
    # Gedaechtnis (0.5.1 H17). Auch --dry-run darf nichts anlegen.
    if not memory_server.DB_PATH.exists():
        print(_t("Keine Datenbank unter {pfad} - nichts getan.", pfad=memory_server.DB_PATH),
              file=sys.stderr)
        return 2
    vorher = memory_server._stand_der_datei(memory_server.DB_PATH)
    # Ebenso vorher und nur lesend: Einheit und zerlegter Text (Durchsicht).
    vorschau = memory_server._vorschau_der_datei(memory_server.DB_PATH) or (None, 0)
    memory_server.SPRACHE_UMSTELLEN = True
    memory_server.WAL_UMSTELLEN = not probe
    try:
        conn = _connect()
    except memory_server.Abgelehnt as fehler:
        # Fremde Datei, Archiv ohne --archive, falsche Sprache: die Meldung sagt
        # schon alles, ein Traceback versteckte sie in der letzten Zeile (Durchsicht
        # von H1/H2). Wie der fehlende Pfad mit 2.
        print(fehler, file=sys.stderr)
        return 2
    finally:
        memory_server.SPRACHE_UMSTELLEN = False
        memory_server.WAL_UMSTELLEN = True
    # Die Ausgaben in der Sprache des Servers: genau hierhin schickt die
    # englische Sprachmeldung, und deutsch war nicht abzulesen, ob geschrieben
    # wurde (0.5.1 Nr. 51).
    print(_t("Sprache: {sprache}", sprache=morphologie.SPRACHE))
    umgebaut = bool(vorher) and (vorher[0] < memory_server.SCHEMA_STAND or vorschau[0] not in (
        None, memory_server._einheit_name()))
    if vorher and vorher[0] < memory_server.SCHEMA_STAND:
        print(_t("Schemastand {stand} -> {soll}: der Stammindex aller {n} Eintraege wird neu "
                 "gerechnet, danach lehnen Server mit aelterem Code (0.5.0: bis 6) die Datei ab.",
                 stand=vorher[0], soll=memory_server.SCHEMA_STAND, n=vorher[1]))
    elif vorher and vorschau[0] not in (None, memory_server._einheit_name()):
        # Stand 7 von einem 0.5.1-Zwischenstand: derselbe Umbau, nur ohne neue Zahl.
        print(_t("Stammindex in der Rechnung {alt} statt {neu}: er wird fuer alle {n} "
                 "Eintraege neu gerechnet.", alt=vorschau[0],
                 neu=memory_server._einheit_name(), n=vorher[1]))
    try:
        # Davor der Text selbst: was per SQL zerlegt (NFD) in die Datei kam,
        # sucht in der exakten Stufe sonst anders als alles andere (0.5.1 H22).
        # Den Altbestand hat der Umbau in _connect() schon umgeschrieben, dann
        # findet der Aufruf hier nichts mehr - gemeldet wird die Zahl von vorher.
        zerlegt = max(_kanonisch_nachtragen(conn), vorschau[1])
        if zerlegt:
            print(_t("Unicode: {n} Eintraege von zerlegter in zusammengesetzte "
                     "Schreibweise gebracht (derselbe Text)", n=zerlegt))
        # ZUERST das Woerterbuch: `_nachziehen` zerlegt die Komposita dagegen,
        # ein veraltetes Verzeichnis wuerde also in die Spalten geschrieben.
        woerter = _vokabel_nachtragen(conn)
        print(_t("Woerterbuch: {n} Woerter", n=woerter))
        geaendert = _nachziehen(conn)
        # Nach einem Umbau hat _connect() die Spalten schon neu gerechnet, und
        # hier weicht nichts mehr ab. "0 Eintraege weichen ab" klang dann nach
        # "nichts geaendert", obwohl sich Staemme geaendert hatten (Schlusspruefung).
        if umgebaut and not geaendert:
            print(_t("Abgeleitete Spalten: beim Umbau fuer alle {n} Eintraege neu gerechnet",
                     n=vorher[1]))
        else:
            print(_t("Abgeleitete Spalten: {n} Eintraege weichen ab", n=len(geaendert))
                  + (f" ({', '.join('#'+str(i) for i in geaendert[:12])}"
                     + (", ..." if len(geaendert) > 12 else "") + ")" if geaendert else ""))
        vorher = {r[0] for r in conn.execute("SELECT marke FROM marken")}
        anzahl = _marken_nachtragen(conn)
        nachher = {r[0] for r in conn.execute("SELECT marke FROM marken")}
        print(_t("Marken im Verzeichnis: {n}", n=anzahl)
              + (_t(", neu: {marken}", marken=", ".join(sorted(nachher - vorher)))
                 if nachher - vorher else "")
              + (_t(", entfallen: {marken}", marken=", ".join(sorted(vorher - nachher)))
                 if vorher - nachher else ""))
        # Ketten werden hier NICHT mehr neu erkannt. Bis 0.3.0 tat
        # nachziehen das ueber den ganzen Bestand und band dabei auch neue,
        # unabhaengige Eintraege zu "zerschnittenen Memos" zusammen. Ketten
        # entstehen nur noch beim Import, unter dem, was er eingelesen hat.
        glieder = conn.execute(
            "SELECT count(*) FROM eintrag WHERE kopf IS NOT NULL").fetchone()[0]
        print(_t("Zerschnittene Memos: {n} Kettenglieder (unveraendert)", n=glieder))
        if probe:
            conn.rollback()
            print(_t("{schalter}: nichts geschrieben.", schalter=probe_schalter))
        else:
            conn.commit()
            print(_t("Geschrieben."))
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
