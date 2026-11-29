#!/usr/bin/env python3
"""Tests fuer das Messbuch (messbuch.py, `memory_server.py --messbuch`).

Laufen lassen: `.venv/bin/python test_messbuch.py`

Wie test_memory.py ohne pytest, und jeder Test bekommt eine frische
Wegwerfdatei. Das echte Messbuch wird nie geoeffnet.
"""

import atexit
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

# Alle Wegwerfordner eines Laufs liegen unter einer Wurzel, die mit dem Prozess
# verschwindet, auch nach gescheiterten Tests (0.5.1 T1): vorher blieben je
# vollem Lauf rund 90 Ordner liegen, und ein tmpfs unter /tmp lief voll. TMPDIR
# geht mit, damit auch die Unterprozesse unter der Wurzel anlegen.
_WURZEL = tempfile.mkdtemp(prefix="mbtest-lauf-")
atexit.register(shutil.rmtree, _WURZEL, True)
tempfile.tempdir = os.environ["TMPDIR"] = _WURZEL

os.environ["MEMORY_FC_AUS"] = "1"
os.environ["MEMORY_NAME"] = "werkbank"   # der Name, den die Meldung zur nackten Nummer vorschlaegt
# Die Unterprozesse oeffnen memory.db beim Start lesend; nie die des Nutzers (0.5.1 Nr. 22).
os.environ.pop("MEMORY_TOOLS_OFF", None)
os.environ["MEMORY_DB"] = str(Path(tempfile.mkdtemp(prefix="mbtest-import-")) / "memory.db")
# Die Tests pruefen die deutschen Meldungen; die Vorgabe ist seit 0.3.0 Englisch.
os.environ["MEMORY_LANG"] = "de"
import messbuch as mb  # noqa: E402

HIER = Path(__file__).resolve().parent
mb.DB_PATH = Path(tempfile.mkdtemp(prefix="mbtest-import-")) / "messbuch.db"


def _neu(kennung="bild/LK", kriterium="Kette >= 30/32 und T >= 2,0"):
    aus = mb.reihe_anlegen(kennung, "Haelt die Kette mit 16 Paaren?", kriterium)
    assert aus.startswith("Angelegt"), aus
    return aus


def _db():
    conn = mb._connect()
    conn.row_factory = mb.sqlite3.Row
    return conn


# --------------------------------------------------------------------------
def test_wegwerfordner_liegen_unter_der_laufwurzel():
    """0.5.1 T1: jeder volle Lauf liess rund 90 Wegwerfordner im Temp-Verzeichnis
    liegen, und ein tmpfs unter /tmp lief voll. Was hier und in den Unterprozessen
    angelegt wird, muss unter der einen Wurzel liegen, die am Ende verschwindet."""
    wurzel = Path(_WURZEL).resolve()
    assert wurzel.name.startswith("mbtest-lauf-"), wurzel
    assert Path(tempfile.gettempdir()).resolve() == wurzel
    assert Path(os.environ["TMPDIR"]).resolve() == wurzel
    assert wurzel in Path(tempfile.mkdtemp()).resolve().parents


def test_kennung_braucht_projekt_und_kuerzel():
    assert mb.reihe_anlegen("LK", "f", "k").startswith("Fehler"), "ohne Projekt angenommen"
    _neu()
    assert "gibt es schon" in mb.reihe_anlegen("BILD/lk", "f", "k"), "Gross/klein als zweite Reihe"


def test_kuerzel_reicht_wenn_eindeutig():
    _neu("bild/LK")
    assert mb.reihen(kennung="LK").startswith("bild/LK"), mb.reihen(kennung="LK")
    _neu("ton/LK")
    aus = mb.reihen(kennung="LK")
    assert "mehrdeutig" in aus and "ton/LK" in aus, aus
    assert "Gemeint: bild/LK" in mb.reihen(kennung="bild/LKK"), "kein Vorschlag bei Tippfehler"


def test_kriterium_nach_messwert_nur_mit_grund_und_sichtbar():
    _neu()
    assert mb.reihe_aendern("LK", kriterium="T >= 1,5").startswith("bild/LK"), "vor Messwerten frei"
    mb.messwerte("LK", "T | 1,65 | langplus=45 | 1234")
    aus = mb.reihe_aendern("LK", kriterium="T >= 1,6")
    assert aus.startswith("Fehler") and "Sieger" in aus, aus
    assert "T >= 1,5" in mb.reihen(kennung="LK"), "abgewiesene Aenderung trotzdem geschrieben"
    aus = mb.reihe_aendern("LK", kriterium="T >= 1,6", grund="Schwelle aus GA falsch abgeschrieben")
    assert "NACH Messwerten" in aus, aus
    zeige = mb.reihen(kennung="LK")
    assert "NACH den ersten Messwerten geaendert" in zeige and "Kriterium nach Messwerten geaendert" in zeige, zeige
    assert "vorher: T >= 1,5" in zeige, "altes Kriterium nicht in der Chronik"
    assert "Achtung" in mb.ergebnis("LK", "erfuellt", "Kette haelt."), "Ergebnis verschweigt die Aenderung"


def test_kriterium_vor_dem_ersten_messwert_wird_bestaetigt():
    _neu()
    mb.messwerte("LK", "Kette | 32/32")
    assert "vor dem ersten Messwert" in mb.reihen(kennung="LK")


def test_ohne_kriterium_kein_urteil():
    _neu(kriterium="")
    aus = mb.ergebnis("LK", "erfuellt", "sieht gut aus")
    assert aus.startswith("Fehler") and "beobachtung" in aus, aus
    assert mb.ergebnis("LK", "beobachtung", "Echo waechst mit.").startswith("e"), "beobachtung abgewiesen"


def test_nackte_gedaechtnisnummer_wird_abgewiesen():
    _neu()
    aus = mb.reihe_aendern("LK", notiz="siehe #452")
    assert aus.startswith("Fehler") and "werkbank#452" in aus, aus
    assert mb.reihe_aendern("LK", notiz="siehe werkbank#452").startswith("bild/LK")
    # Farben und HTML-Entitaeten sind keine Nummern
    assert mb.reihe_aendern("LK", notiz="Farbe #202020, &#72;").startswith("bild/LK")


def test_fehlerhafte_messwertzeile_speichert_nichts():
    _neu()
    aus = mb.messwerte("LK", "Kette | 32/32\nnur ein Feld\nT | 1,65")
    assert aus.startswith("Fehler") and "Zeile 2" in aus, aus
    conn = _db()
    assert conn.execute("SELECT COUNT(*) FROM messwert").fetchone()[0] == 0, "halbe Eingabe gespeichert"
    conn.close()


def test_abloesen_fremder_ids_speichert_nichts():
    _neu("bild/LK")
    _neu("bild/GA")
    mb.messwerte("GA", "Kette | 16/16")          # m1, gehoert zu GA
    aus = mb.messwerte("LK", "Kette | 32/32", ersetzt="m1")
    assert aus.startswith("Fehler") and "nicht zu dieser Reihe" in aus, aus
    conn = _db()
    assert conn.execute("SELECT COUNT(*) FROM messwert").fetchone()[0] == 1, "neue Zeile trotz Fehler gespeichert"
    assert conn.execute("SELECT veraltet FROM messwert WHERE id = 1").fetchone()[0] == "", "fremde Zeile abgeloest"
    conn.close()


def test_abloesen_blendet_aus_und_voll_holt_zurueck():
    _neu()
    mb.messwerte("LK", "T | 1,56")                  # m1
    aus = mb.messwerte("LK", "T | 1,65", ersetzt="m1")
    assert "loesen m1 ab" in aus, aus
    kurz, lang = mb.reihen(kennung="LK"), mb.reihen(kennung="LK", voll=True)
    assert "1,56" not in kurz and "1 messwert" in kurz, kurz
    assert "1,56" in lang and "abgeloest durch m2" in lang, lang


def test_ablauf_geplant_laeuft_ausgewertet_und_neues_ergebnis_loest_ab():
    _neu()
    assert "[geplant]" in mb.reihen()
    assert "laeuft" in mb.rezept("LK", "./lauf langplus=45", arm="langplus=45", rechner="labor")
    mb.messwerte("LK", "Kette | 32/32 | langplus=45 | 1234\nT | 1,65 | langplus=45 | 1234")
    assert "!!" not in mb.reihen(), "Zwischenstand einer laufenden Reihe als Mangel gemeldet"
    mb.reihe_aendern("LK", status="ruht", grund="GPU belegt")
    assert "Messwerte ohne Ergebnis" in mb.reihen()
    mb.ergebnis("LK", "teilweise", "Kette haelt, Abstand nicht.")
    aus = mb.ergebnis("LK", "teilweise", "Kette haelt, Abstand nicht, weil das Echo mitwaechst.")
    assert "loest e1 ab" in aus, aus
    ueb = mb.reihen()
    assert "[ausgewertet: teilweise]" in ueb and "!!" not in ueb, ueb
    zeige = mb.reihen(kennung="LK")
    assert "Echo mitwaechst" in zeige and "Abstand nicht.\n" not in zeige, zeige


def test_ausgewertet_setzt_nur_ergebnis():
    _neu()
    assert mb.reihe_aendern("LK", status="ausgewertet").startswith("Fehler")
    assert mb.reihe_aendern("LK", status="abgebrochen").startswith("Fehler"), "Abbruch ohne Grund"
    assert "abgebrochen" in mb.reihe_aendern("LK", status="abgebrochen", grund="GPU belegt")


def test_abloesen_einer_reihe_verweist_in_beide_richtungen():
    _neu("bild/GK")
    mb.reihe_anlegen("bild/LK", "Haelt die Kette mit langen Kanten?", "Kette >= 30/32", baut_auf="bild/GK, bild/M3")
    assert "Darauf baut: bild/LK" in mb.reihen(kennung="GK")
    assert "bild/M3 (nicht im Messbuch)" in mb.reihen(kennung="bild/LK")
    mb.reihe_aendern("GK", status="abgeloest", abgeloest_durch="LK")
    assert "[abgeloest -> bild/LK]" in mb.reihen(alle=True)


def test_stille_reihe_wird_gemeldet():
    _neu()
    mb.rezept("LK", "./lauf")
    conn = _db()
    conn.execute("UPDATE reihe SET bewegt = '2026-01-01 10:00'")
    conn.commit()
    conn.close()
    assert "kein Eintrag - laeuft der Prozess noch?" in mb.reihen()


def test_uebersicht_blendet_altes_aus_und_zaehlt_es():
    _neu("bild/LK")
    _neu("bild/GK")
    mb.ergebnis("GK", "verfehlt", "kippt bei 1200.")
    conn = _db()
    conn.execute("UPDATE reihe SET bewegt = '2026-01-01 10:00' WHERE kennung = 'bild/GK'")
    conn.commit()
    conn.close()
    aus = mb.reihen()
    assert "bild/GK" not in aus.split("Ausgeblendet")[0] and "1 ausgewertet" in aus, aus
    assert "bild/GK" in mb.reihen(alle=True)
    assert "bild/GK" not in mb.reihen(projekt="ton")


def test_suche_ueber_stammformen_und_fazit():
    _neu("bild/LK")
    _neu("ton/zwerg")
    mb.ergebnis("LK", "teilweise", "Die Trennabstaende bleiben unter der Schwelle.")
    aus = mb.reihen(suche="Trennabstand Schwelle")
    assert aus.splitlines()[1].startswith("bild/LK") and "ton/zwerg" not in aus, aus


def test_server_bietet_nur_die_messbuchwerkzeuge_und_oeffnet_kein_gedaechtnis():
    tmp = Path(tempfile.mkdtemp(prefix="mbtest-server-"))
    code = ("import sys; sys.argv += ['--messbuch']; import memory_server as ms; ms._messbuch_einrichten(); "
            "print(sorted(t.name for t in ms.server._tool_manager.list_tools())); "
            "print(repr(ms.server._lowlevel_server.instructions))")
    import messbuch_en
    for sprache, werkzeuge in (("de", mb.WERKZEUGE), ("en", messbuch_en.WERKZEUGE)):
        env = dict(os.environ, MEMORY_DB=str(tmp / "memory.db"), MESSBUCH_DB=str(tmp / "messbuch.db"),
                   MEMORY_LANG=sprache)
        aus = subprocess.run([sys.executable, "-c", code], cwd=HIER, env=env, capture_output=True, text=True)
        assert aus.returncode == 0, aus.stderr
        namen = eval(aus.stdout.strip().splitlines()[-2])
        assert namen == sorted(f.__name__ for f in werkzeuge), (sprache, namen)
        # Die Anweisung des Gedaechtnisses (recall, remember) hat hier nichts verloren.
        anweisung = eval(aus.stdout.strip().splitlines()[-1])
        assert "recall" not in anweisung and werkzeuge[0].__name__ + "()" in anweisung, anweisung
    assert not (tmp / "memory.db").exists(), "Gedaechtnis im Messbuchbetrieb angelegt"



def test_tabelle_sortiert_nach_beginn_und_kuerzt():
    mb.reihe_anlegen("ton/kopie-v1", "Kopiert der Zwerg?", "r(96) >= 0,5. Sonst nicht.", nachtrag="aus kriterien.txt", begonnen="2026-10-09")
    _neu("ton/kopie-v2")
    mb.rezept("kopie-v1", "./lauf.sh", arm="gleich|profil")
    mb.ergebnis("kopie-v1", "verfehlt", "Kopiert nicht. Weiter mit v2.")
    zeilen = mb.reihen(suche="kopie", tabelle=True).splitlines()
    assert zeilen[1].startswith("| Reihe"), zeilen
    assert zeilen[3].startswith("| ton/kopie-v1 | 2026-10-09 | verfehlt"), zeilen[3]
    assert "gleich/profil" in zeilen[3] and "Weiter mit v2" not in zeilen[3], "Pipe nicht ersetzt oder Fazit nicht gekuerzt"
    assert "Kopiert nicht. …" in zeilen[3], "gekuerzter Satz ohne Auslassungszeichen"
    assert zeilen[4].startswith("| ton/kopie-v2 |"), zeilen
    assert "begonnen 2026-10-09" in mb.reihen(kennung="kopie-v1")


def test_kopfzeile_der_tabelle_verspricht_keine_guete():
    """Mit Suche und Tabelle sagte die Kopfzeile "(beste zuerst), nach Beginn":
    sortiert wird dort nach Beginn, die beste Reihe stand auch ganz unten."""
    _neu("ton/kopie-v2")
    kopf = mb.reihen(suche="kopie", tabelle=True).splitlines()[0]
    assert "beste zuerst" not in kopf and "nach Beginn" in kopf, kopf
    kopf = mb.reihen(suche="kopie").splitlines()[0]
    assert "beste zuerst" in kopf and "nach Beginn" not in kopf, kopf


def test_begonnen_nur_mit_nachtrag():
    aus = mb.reihe_anlegen("ton/x", "f", "k", begonnen="2026-10-09")
    assert aus.startswith("Fehler") and "nachtrag" in aus, aus
    assert mb.reihe_anlegen("ton/x", "f", "k", nachtrag="n", begonnen="9.10.").startswith("Fehler")
    _neu("ton/y")
    assert mb.reihe_aendern("ton/y", begonnen="2026-10-01").startswith("Fehler"), "begonnen ohne Nachtrag geaendert"
    mb.reihe_anlegen("ton/z", "f", "k", nachtrag="aus Datei")
    assert "begonnen 2026-10-01" in mb.reihe_aendern("ton/z", begonnen="2026-10-01")
    assert "begonnen 2026-10-01" in mb.reihen(kennung="ton/z")


def test_alte_datei_bekommt_spalte_begonnen():
    conn = mb.sqlite3.connect(mb.DB_PATH)
    conn.executescript(mb._SCHEMA.replace(",\n    begonnen TEXT NOT NULL DEFAULT ''", ""))
    conn.execute("INSERT INTO reihe (kennung, projekt, frage, status, angelegt, bewegt) "
                 "VALUES ('a/b', 'a', 'f', 'geplant', '2026-10-21 09:00', '2026-10-21 09:00')")
    conn.commit()
    conn.close()
    assert "| a/b | 2026-10-21 | geplant" in mb.reihen(tabelle=True)

# --------------------------------------------------------------------------
def main() -> int:
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    fehler = 0
    for name, fn in tests:
        mb.DB_PATH = Path(tempfile.mkdtemp(prefix="mbtest-")) / "messbuch.db"
        try:
            fn()
            print(f"ok    {name}")
        except Exception:
            fehler += 1
            print(f"FEHLER {name}")
            traceback.print_exc()
    print(f"\n{len(tests) - fehler}/{len(tests)} bestanden")
    return 1 if fehler else 0




def test_tabelle_zeigt_rezept_auch_ohne_arm():
    _neu("ton/kopier-a")
    mb.rezept("kopier-a", "python lauf.py --seed 3")
    mb.ergebnis("kopier-a", "verfehlt", "Nein.")
    zeile = mb.reihen(kennung="ton/kopier-*", tabelle=True).splitlines()[3]
    assert "python lauf.py" in zeile and "| r" in zeile, zeile


def test_bereich_erbt_rechnernamen_und_meldung_zeigt_stelle():
    _neu("ton/b")
    assert not mb.reihe_aendern("b", notiz="siehe labor#2762-#2789 und werkbank#4 bis #9").startswith("Fehler")
    fehler = mb.reihe_aendern("b", notiz="wie in Notiz #77 beschrieben")
    assert "Stelle: ...wie in Notiz #77" in fehler, fehler
    # Im Befehl ist '#3' Code, keine Gedaechtnisnummer
    assert not mb.rezept("b", "awk '{print $1}' liste#3 | sed 's/#1//'", parameter="farbe #3").startswith("Fehler")


def test_kennungsmuster_filtert_statt_volltext():
    _neu("ton/kopier-x")
    _neu("ton-evo/welt")
    mb.reihe_aendern("welt", notiz="kopier nichts, nur Welt")
    aus = mb.reihen(kennung="ton/kopier-*", tabelle=True)
    assert "ton/kopier-x" in aus and "welt" not in aus, aus
    assert "ton-evo/welt" in mb.reihen(suche="kopier")
    assert "ton/kopier-x" in mb.reihen(kennung="kopier-*")


def test_baut_auf_nachtraeglich_setzen_und_herausnehmen():
    _neu("ton-evo/kuehl")
    _neu("ton-evo/glr")
    _neu("ton-evo/halb")
    assert "+ton-evo/kuehl" in mb.reihe_aendern("halb", baut_auf="kuehl, ton-evo/glr")
    assert "Baut auf: ton-evo/kuehl, ton-evo/glr" in mb.reihen(kennung="halb")
    assert "Darauf baut: ton-evo/halb" in mb.reihen(kennung="kuehl")
    assert "schon eingetragen" in mb.reihe_aendern("halb", baut_auf="ton-evo/kuehl")
    assert "Nicht im Messbuch: ton/alt" in mb.reihe_aendern("halb", baut_auf="ton/alt")
    assert "-ton-evo/glr" in mb.reihe_aendern("halb", baut_auf="-glr")
    zeige = mb.reihen(kennung="halb", voll=True)
    assert "Baut auf: ton-evo/kuehl, ton/alt" in zeige and "Baut auf: -ton-evo/glr" in zeige, zeige
    assert mb.reihe_aendern("halb", baut_auf="halb").startswith("Fehler")
    assert mb.reihe_aendern("halb", baut_auf="gibtsnicht").startswith("Fehler")
    assert mb.reihe_aendern("halb", baut_auf="-ton-evo/glr").startswith("Fehler")


def test_englisch_ein_ganzer_ablauf_ohne_deutsche_meldung():
    """MEMORY_LANG=en: englische Werkzeuge, Meldungen, Status und Urteile; die Datei bleibt deutsch."""
    tmp = Path(tempfile.mkdtemp(prefix="mbtest-en-"))
    code = """
import memory_server as ms, messbuch as mb, messbuch_en as en
print(en.new_series("vision/lr", "Does warmup help?", "loss < 2.0 at step 1000"))
print(en.recipe("lr", "python train.py --warmup 100", seed="1"))
print(en.measurements("lr", "loss | 1.93 | warmup | 1"))
print(en.result("lr", "met", "Warmup is worth keeping."))
print(en.series())
print(en.series(key="lr"))
print(en.edit_series("lr", status="laeuft"))
print(en.result("lr", "erfuellt", "German verdict names are accepted too."))
print(en.series(key="lr", table=False))
c = mb._connect(); print("DATEI", sorted({r[0] for r in c.execute("SELECT urteil FROM ergebnis")}))
"""
    env = dict(os.environ, MEMORY_LANG="en", MESSBUCH_DB=str(tmp / "messbuch.db"))
    aus = subprocess.run([sys.executable, "-c", code], cwd=HIER, env=env, capture_output=True, text=True)
    assert aus.returncode == 0, aus.stderr
    text = aus.stdout
    for erwartet in ("Created: vision/lr (planned).", "r1 for vision/lr. Status now: running.",
                     "m1 for vision/lr.", "e1 for vision/lr: met.", "[evaluated: met]",
                     "Criterion (fixed", "Recipes:", "History", "status running", "supersedes e1"):
        assert erwartet in text, (erwartet, text)
    for deutsch in ("Angelegt", "fuer ", "Reihe", "Kriterium", "laeuft", "erfuellt", "Chronik"):
        assert deutsch not in text.split("DATEI")[0], (deutsch, text)
    assert "DATEI ['erfuellt']" in text, "Urteil nicht deutsch in der Datei"


def test_spanne_in_ersetzt_loest_alle_dazwischen_ab():
    # 0.5.1 Nr. 17: die eigene Ausgabe "m1-m3" in ersetzt= nahm nur die Enden.
    _neu()
    assert "m1-m3" in mb.messwerte("LK", "a | 1\nb | 2\nc | 3")
    aus = mb.messwerte("LK", "a | 10\nb | 20\nc | 30", ersetzt="m1-m3")
    assert "loesen m1-m3 ab" in aus, aus
    assert "b | 2\n" not in mb.reihen(kennung="LK") + "\n", mb.reihen(kennung="LK")
    assert "loesen m4-m6 ab" in mb.messwerte("LK", "a | 1\nb | 2\nc | 3", ersetzt="m4-6")
    assert "loesen m7-m9 ab" in mb.messwerte("LK", "a | 1\nb | 2\nc | 3", ersetzt="m7 bis m9")
    assert mb.messwerte("LK", "a | 1", ersetzt="m12-m10").startswith("Fehler"), "verkehrte Spanne angenommen"
    assert mb.messwerte("LK", "a | 1", ersetzt="m10-r12").startswith("Fehler"), "gemischte Spanne angenommen"
    conn = _db()
    gueltig = conn.execute("SELECT COUNT(*) FROM messwert WHERE veraltet = ''").fetchone()[0]
    conn.close()
    assert gueltig == 3, gueltig
    mb.rezept("LK", "./a")
    mb.rezept("LK", "./b")
    mb.rezept("LK", "./c")
    assert "loest r1-r3 ab" in mb.rezept("LK", "./d", ersetzt="r1-r3")


def test_neuer_lauf_nach_ergebnis_setzt_reihe_wieder_auf_laeuft():
    # 0.5.1 Nr. 18: sonst bleibt sie ausgewertet, ohne Stillstandshinweis, und verschwindet.
    _neu("bild/w")
    mb.rezept("w", "./lauf")
    mb.messwerte("w", "T | 1")
    mb.ergebnis("w", "erfuellt", "Haelt.")
    assert "laeuft" in mb.rezept("w", "./lauf2")
    assert "[laeuft]" in mb.reihen()
    mb.ergebnis("w", "erfuellt", "Haelt weiter.")
    assert "laeuft" in mb.messwerte("w", "T | 2")
    conn = _db()
    conn.execute("UPDATE reihe SET bewegt = '2026-01-01 10:00'")
    conn.commit()
    conn.close()
    aus = mb.reihen()
    assert "bild/w [laeuft]" in aus and "kein Eintrag - laeuft der Prozess noch?" in aus, aus
    assert "ausgewertet -> laeuft" in mb.reihen(kennung="w"), mb.reihen(kennung="w")


def test_baut_auf_beim_anlegen_nimmt_kuerzel():
    # 0.5.1 Nr. 53: das Kuerzel wurde ungeprueft gespeichert und brach die Verbindung.
    _neu("bild/GK")
    aus = mb.reihe_anlegen("bild/NEU", "?", "x", baut_auf="GK")
    assert "Nicht im Messbuch" not in aus, aus
    assert "Darauf baut: bild/NEU" in mb.reihen(kennung="GK")
    assert "Baut auf: bild/GK\n" in mb.reihen(kennung="NEU"), mb.reihen(kennung="NEU")
    assert mb.reihe_anlegen("bild/X", "?", "x", baut_auf="gibtsnicht").startswith("Fehler")
    # Eine alte Datei, in der das Kuerzel roh steht, laesst es wieder herausnehmen.
    conn = _db()
    conn.execute("UPDATE reihe SET baut_auf = 'GK, XY' WHERE kennung = 'bild/NEU'")
    conn.commit()
    conn.close()
    assert "-GK" in mb.reihe_aendern("NEU", baut_auf="-GK"), mb.reihen(kennung="NEU")
    assert "-XY" in mb.reihe_aendern("NEU", baut_auf="-XY")


def test_nachtraeglich_geaendertes_kriterium_auch_bei_nachtrag_und_in_tabelle():
    # 0.5.1 Nr. 54
    mb.reihe_anlegen("ton/alt", "f?", "T >= 2,0", nachtrag="aus kriterien.txt vom 2026-10-01", begonnen="2026-10-01")
    mb.messwerte("alt", "T | 1,7")
    mb.reihe_aendern("alt", kriterium="T >= 1,5", grund="passt besser")
    zeile = [z for z in mb.reihen(kennung="alt").splitlines() if z.startswith("Kriterium (")][0]
    assert zeile.startswith("Kriterium (NACH den ersten Messwerten") and "kriterien.txt" in zeile, zeile
    tab = mb.reihen(kennung="ton/*", tabelle=True)
    assert "T >= 1,5 (nach Messwerten geaendert)" in tab, tab


def test_darauf_baut_nimmt_unterstrich_woertlich():
    # 0.5.1 Nr. 55: '_' wirkte im LIKE als Platzhalter.
    _neu("ton/a_b")
    _neu("ton/axb")
    mb.reihe_anlegen("ton/c", "?", "x", baut_auf="ton/axb")
    assert "Darauf baut" not in mb.reihen(kennung="ton/a_b")
    assert "Darauf baut: ton/c" in mb.reihen(kennung="ton/axb")


def test_reihe_nicht_durch_sich_selbst_abgeloest():
    # 0.5.1 Nr. 56
    _neu("bild/GK")
    assert mb.reihe_aendern("GK", status="abgeloest", abgeloest_durch="GK").startswith("Fehler")
    assert "[geplant]" in mb.reihen()


def test_zurueckgenommene_abloesung_zeigt_keinen_pfeil():
    # 0.5.1 Nr. 57: das Feld bleibt stehen (nichts wird geloescht), der Pfeil nicht.
    _neu("bild/LK")
    _neu("bild/NEU")
    mb.reihe_aendern("NEU", status="abgeloest", abgeloest_durch="LK")
    assert mb.reihen(kennung="NEU").startswith("bild/NEU - abgeloest -> bild/LK")
    mb.reihe_aendern("NEU", status="laeuft", grund="doch weiter")
    kopf = mb.reihen(kennung="NEU").splitlines()[0]
    assert "->" not in kopf, kopf


def test_messwert_darf_raute_mit_zahl_enthalten():
    # 0.5.1 Nr. 58: der Wert bleibt woertlich; Groesse, Arm und Quelle werden weiter geprueft.
    _neu()
    assert not mb.messwerte("LK", "Platz im Ranking | #3 | arm-a | #7 | #2").startswith("Fehler")
    assert mb.messwerte("LK", "Platz | 3 | arm #3").startswith("Fehler")
    assert mb.messwerte("LK", "Platz #3 | 3").startswith("Fehler")
    assert mb.messwerte("LK", "Platz | 3", quelle="Notiz #3").startswith("Fehler")



def test_ueberlange_spanne_wird_vor_dem_ausrollen_abgewiesen():
    # 0.5.1 zweite Durchsicht: "m3-m3000000" rollte drei Millionen Nummern aus,
    # bevor die erste geprueft war - 9 s und 533 MB, mehr Nullen fuellten den Speicher.
    import time
    _neu()
    mb.messwerte("LK", "a | 1\nb | 2\nc | 3")
    beginn = time.monotonic()
    aus = mb.messwerte("LK", "a | 9", ersetzt="m1-m3000000")
    assert time.monotonic() - beginn < 1, "Spanne ausgerollt"
    assert aus.startswith("Fehler") and "m1-m3000000" in aus, aus
    assert "loesen m1-m3 ab" in mb.messwerte("LK", "a | 9\nb | 9\nc | 9", ersetzt="m1-m3")


def test_reihe_anlegen_weist_sich_selbst_als_vorgaenger_ab():
    # 0.5.1 zweite Durchsicht: die eigene volle Kennung fiel in den Zweig fuer
    # fremde Verweise und wurde mit "Nicht im Messbuch" gespeichert.
    aus = mb.reihe_anlegen("p/B", "frage", "krit", baut_auf="p/B")
    assert aus.startswith("Fehler") and "sich selbst" in aus, aus
    assert "p/B" not in mb.reihen()
    aus = mb.reihe_anlegen("p/C", "frage", "krit", baut_auf="P/c")
    assert aus.startswith("Fehler"), aus


def test_reihen_weist_unbekannten_status_ab():
    # 0.5.1 H62: ein Tippfehler im Status meldete "Keine Reihe gefunden", und das
    # Messbuch sah leer aus, obwohl laufende Reihen da waren.
    _neu()
    aus = mb.reihen(status="lauft")
    assert aus.startswith("Fehler") and "lauft" in aus and "laeuft" in aus, aus
    assert "ausgewertet" in aus, aus
    assert "bild/LK" in mb.reihen(status="geplant")
    assert "bild/LK" in mb.reihen(status="planned")


def test_begonnen_braucht_ein_echtes_kalenderdatum():
    # 0.5.1 H63: nur das Muster wurde geprueft, 2026-13-45 stand danach als Beginn
    # in der Tabelle und bestimmte die Sortierung.
    aus = mb.reihe_anlegen("p/alt", "frage", "krit", nachtrag="ja", begonnen="2026-13-45")
    assert aus.startswith("Fehler") and "2026-13-45" in aus, aus
    assert "p/alt" not in mb.reihen(alle=True)
    assert mb.reihe_anlegen("p/alt", "frage", "krit", nachtrag="ja", begonnen="2026-02-28").startswith("Angelegt")
    aus = mb.reihe_aendern("p/alt", begonnen="2026-02-31")
    assert aus.startswith("Fehler") and "2026-02-31" in aus, aus
    assert "2026-02-31" not in mb.reihen(tabelle=True, alle=True)


def test_reihe_aendern_mit_nur_leerzeichen_aendert_nichts_und_sagt_es():
    # 0.5.1 H65: kriterium="   " ging durch die Pruefung, aenderte nichts und
    # antwortete "bild/LK: ." - das sah nach Erfolg aus.
    _neu()
    for feld in ("kriterium", "notiz", "plan", "abgeloest_durch", "status", "begonnen", "baut_auf"):
        aus = mb.reihe_aendern("LK", **{feld: "   "})
        assert aus.startswith("Fehler") and "Nichts zu aendern" in aus, (feld, aus)


if __name__ == "__main__":
    sys.exit(main())
