#!/usr/bin/env python3
"""Tests fuer das Literaturarchiv (`memory_server.py --archiv`).

Laufen lassen: `.venv/bin/python test_archiv.py`

Das Archiv ist dieselbe Maschine wie das Gedaechtnis - was dort gilt, prueft
test_memory.py. Hier steht nur, was die Betriebsart anders macht: Datei,
Name an jeder Nummer, Arten, Quellenabgleich, Beschreibungen. Wie dort ohne
pytest, und jeder Test bekommt eine frische Wegwerfdatei.
"""

import atexit
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

# Alle Wegwerfordner eines Laufs liegen unter einer Wurzel, die mit dem Prozess
# verschwindet, auch nach gescheiterten Tests (0.5.1 T1): vorher blieben je
# vollem Lauf rund 90 Ordner liegen, und ein tmpfs unter /tmp lief voll. TMPDIR
# geht mit, damit auch die Unterprozesse unter der Wurzel anlegen.
_WURZEL = tempfile.mkdtemp(prefix="archtest-lauf-")
atexit.register(shutil.rmtree, _WURZEL, True)
tempfile.tempdir = os.environ["TMPDIR"] = _WURZEL

os.environ["MEMORY_FC_AUS"] = "1"
# Die Tests pruefen die deutschen Meldungen; die Vorgabe ist seit 0.3.0 Englisch.
os.environ["MEMORY_LANG"] = "de"
os.environ.pop("ARCHIVE_NAME", None)
# Aus der Shell nichts erben, was Werkzeuge wegnimmt oder auf die Datei des
# Nutzers zeigt - auch nicht in den Unterprozessen (0.5.1 Nr. 22).
os.environ.pop("MEMORY_TOOLS_OFF", None)
os.environ["MEMORY_DB"] = str(Path(tempfile.mkdtemp(prefix="archtest-import-")) / "memory.db")
os.environ["ARCHIVE_DB"] = str(Path(tempfile.mkdtemp(prefix="archtest-import-")) / "archive.db")
import memory_server as ms  # noqa: E402

HIER = Path(__file__).resolve().parent
ms._archiv_einrichten()

_BEFUND_A = ("Collage: Mehrkomponenten-Gleitkomma fuer Training mit wenig Speicher.\n"
             "Link: https://arxiv.org/abs/2405.03637 (geoeffnet)\n"
             "Befund: kommt ohne float32-Hauptkopie der Gewichte aus.\n"
             "Belegstaerke: Abstract")


# --------------------------------------------------------------------------
def test_laengenhinweis_im_archiv_nennt_die_archivschwelle():
    """0.5.1 H28: im Archiv sind Eintraege bis 3000 Zeichen normal; der Hinweis
    nannte trotzdem "Mittel im Bestand: ~600" und legte ein Aufteilen nahe."""
    aus = ms.remember("Quelle A " + "Befundwort " * 300, tags="probe", art="befund")
    assert "~600" not in aus, aus
    assert "3000" in aus, aus


def test_dieselbe_quelle_wird_gemeldet_auch_bei_anderem_wortlaut():
    """Zwei Projekte beschreiben dasselbe Paper verschieden - der Wortvergleich
    sieht keine Dublette, die arXiv-Nummer schon."""
    ms.remember(_BEFUND_A, tags="int8-training projekt-a", art="befund")
    aus = ms.remember("Mehrkomponenten-Gleitkomma statt float32-Hauptkopie (arXiv 2405.03637), "
                      "spart Speicher beim Vortraining grosser Modelle. Beleg: Abstract",
                      tags="training-speicher projekt-b", art="methode")
    assert "Dieselbe Quelle steht schon im Archiv" in aus, aus
    assert "  archiv#1 (2405.03637)" in aus, aus


def test_dieselbe_quelle_per_doi_und_link():
    ms.remember("NITI, DOI 10.1109/TPDS.2022.3149787. Beleg: Volltext", tags="int8-training", art="befund")
    ms.remember("Ein Werkzeug, https://github.com/beispiel/werkzeug/ Beleg: Volltext",
                tags="werkzeuge", art="werkzeug")
    aus = ms.remember("Integer-only Training, doi.org/10.1109/TPDS.2022.3149787. Beleg: Abstract",
                      tags="int8-training", art="methode")
    assert "  archiv#1 (10.1109/TPDS.2022.3149787)" in aus, aus
    aus = ms.remember("Dasselbe Repo: http://www.github.com/beispiel/werkzeug Beleg: Volltext",
                      tags="werkzeuge", art="werkzeug")
    assert "  archiv#2 (github.com/beispiel/werkzeug)" in aus, aus
    # Nur ein Rechnername ist keine Fundstelle: sonst traefe er jeden Eintrag, der ihn nennt.
    aus = ms.remember("Anderes Repo auf https://github.com/ganz/anders und https://github.com Beleg: Volltext",
                      tags="werkzeuge", art="werkzeug")
    assert "Dieselbe Quelle" not in aus, aus


def test_dieselbe_quelle_in_anderer_schreibweise():
    """0.5.1 Nr. 16: die DOI-Form einer arXiv-Nummer, "arXiv ID:", ein Link mit
    Komma dahinter und alte Nummern (hep-th/9901001) liefen am Abgleich vorbei;
    bei der alten Nummer hiess es sogar "Keine Fundstelle erkannt"."""
    assert ms._quellen("https://doi.org/10.48550/arXiv.2401.12345") == ["2401.12345"]
    assert ms._quellen("arXiv ID: 2402.00001") == ["2402.00001"]
    assert ms._quellen("https://github.com/foo/bar, Code") == ["github.com/foo/bar"]
    assert ms._quellen("siehe hep-th/9901001 und arXiv:math.GT/0309136") == [
        "hep-th/9901001", "math.GT/0309136"], ms._quellen("siehe hep-th/9901001 und arXiv:math.GT/0309136")
    assert ms._quellen("arxiv.org/abs/cond-mat/0102536v1") == ["cond-mat/0102536"]
    ms.remember("Ein Paper, arXiv:2401.12345. Beleg: Abstract", tags="a", art="befund")
    ms.remember("Ein Repo, https://github.com/foo/bar. Beleg: Volltext", tags="a", art="werkzeug")
    ms.remember("Altes Paper, arXiv:hep-th/9901001. Beleg: Volltext", tags="a", art="befund")
    aus = ms.remember("Dasselbe, https://doi.org/10.48550/arXiv.2401.12345 Beleg: Volltext",
                      tags="b", art="befund")
    assert "  archiv#1 (2401.12345)" in aus, aus
    aus = ms.remember("Dasselbe Repo: https://github.com/foo/bar, Code. Beleg: Volltext",
                      tags="b", art="werkzeug")
    assert "  archiv#2 (github.com/foo/bar)" in aus, aus
    aus = ms.remember("Dasselbe alte Paper, hep-th/9901001. Beleg: Abstract", tags="b", art="befund")
    assert "  archiv#3 (hep-th/9901001)" in aus and "Keine Fundstelle" not in aus, aus


def test_eine_fundstelle_ist_nicht_der_anfang_einer_anderen():
    """0.5.1 Nr. 40: github.com/acme/fastnet galt als dieselbe Quelle wie
    github.com/acme/fastnet-v2, die DOI 10.1000/xyz12 wie 10.1000/xyz123 - und
    die Meldung legt nahe, den Eintrag zur anderen Arbeit abzuloesen."""
    ms.remember("Repo https://github.com/acme/fastnet-v2 Beleg: Volltext", tags="a", art="werkzeug")
    ms.remember("Paper, DOI 10.1000/xyz123. Beleg: Volltext", tags="a", art="befund")
    aus = ms.remember("Anderes Repo https://github.com/acme/fastnet Beleg: Volltext",
                      tags="b", art="werkzeug")
    assert "Dieselbe Quelle" not in aus, aus
    aus = ms.remember("Anderes Paper, DOI 10.1000/xyz12. Beleg: Volltext", tags="b", art="befund")
    assert "Dieselbe Quelle" not in aus, aus
    # Gegenprobe: ein Satzzeichen dahinter beendet die Fundstelle, ein Unterpfad auch.
    aus = ms.remember("Dasselbe Repo: https://github.com/acme/fastnet. Beleg: Volltext",
                      tags="c", art="werkzeug")
    assert "  archiv#3 (github.com/acme/fastnet)" in aus and "archiv#1 (github" not in aus, aus
    ms.remember("Code unter https://github.com/acme/werk/tree/main Beleg: Volltext", tags="c", art="werkzeug")
    aus = ms.remember("Dasselbe Repo https://github.com/acme/werk Beleg: Volltext", tags="c", art="werkzeug")
    assert "  archiv#6 (github.com/acme/werk)" in aus, aus
    # Das Schema gross geschrieben ist trotzdem ein Link.
    aus = ms.remember("Laut HTTPS://GitHub.com/acme/fastnet-v2 Beleg: Volltext", tags="c", art="werkzeug")
    assert "Keine Fundstelle" not in aus and "  archiv#1 (GitHub.com/acme/fastnet-v2)" in aus, aus


def test_arxiv_nummer_mit_versionsangabe_ist_dieselbe_quelle():
    """0.5.1 Nr. 40, Nachbesserung: die Endpruefung wies arXiv:2401.12345 gegen
    einen vorhandenen arXiv:2401.12345v2 ab, weil hinter der Nummer ein
    Buchstabe steht. Die Versionsangabe vN ist bei arXiv der Normalfall."""
    ms.remember("Paper arXiv:2401.12345v2. Beleg: Volltext", tags="a", art="befund")
    ms.remember("Altes Paper hep-th/9901001v2. Beleg: Volltext", tags="a", art="befund")
    aus = ms.remember("Dasselbe, arXiv:2401.12345. Beleg: Abstract", tags="b", art="befund")
    assert "  archiv#1 (2401.12345)" in aus, aus
    aus = ms.remember("Dasselbe alte, hep-th/9901001. Beleg: Abstract", tags="b", art="befund")
    assert "  archiv#2 (hep-th/9901001)" in aus, aus
    # Gegenprobe: nur vN folgt der Nummer, eine laengere Nummer bleibt eine andere.
    aus = ms.remember("Anderes, arXiv:2401.1234. Beleg: Abstract", tags="b", art="befund")
    assert "Dieselbe Quelle" not in aus, aus


def test_alte_arxiv_nummer_ohne_vorsatz_mit_versionsangabe():
    """0.5.1 Nr. 16, Nachbesserung 2: hep-th/9901001v2 ohne "arXiv:" galt nicht
    als Fundstelle, weil das v hinter den sieben Ziffern das Wortende verletzte -
    es kam "Keine Fundstelle erkannt" statt der Dublettenwarnung."""
    assert ms._quellen("hep-th/9901001v2") == ["hep-th/9901001"], ms._quellen("hep-th/9901001v2")
    assert ms._quellen("siehe hep-th/9901001v2 und mehr") == ["hep-th/9901001"]
    # Gegenprobe: was nach der Versionsangabe noch angehaengt ist, bleibt keine Nummer.
    assert ms._quellen("hep-th/9901001vx") == []
    assert ms._quellen("hep-th/9901001v2/x") == []
    ms.remember("Altes Paper hep-th/9901001v2. Beleg: Volltext", tags="a", art="befund")
    aus = ms.remember("Dasselbe hep-th/9901001v3 Beleg: Abstract", tags="b", art="befund")
    assert "  archiv#1 (hep-th/9901001)" in aus and "Keine Fundstelle" not in aus, aus

def test_pfad_ist_keine_alte_arxiv_nummer():
    """Durchsicht 0.5.1: ohne Vorsatz galt jedes Kleinwort/sieben Ziffern als
    alte arXiv-Nummer - ein Pfad oder eine Ticketnummer wurde zur Fundstelle."""
    assert ms._quellen("Pfad build/2024123 und Ticket jira/4711000 im Log") == []
    assert ms._quellen("siehe gr-qc/9809069, astro-ph/0101001 und math.GT/0309136") == [
        "gr-qc/9809069", "astro-ph/0101001", "math.GT/0309136"]
    # Mit Vorsatz bleibt es eine Nummer, wie sie dasteht.
    assert ms._quellen("arXiv:build/2024123") == ["build/2024123"]


def test_abgeloeste_quelle_wird_nicht_mehr_gemeldet():
    ms.remember(_BEFUND_A, tags="int8-training", art="befund")
    ms.remember(_BEFUND_A + " (ergaenzt)", tags="int8-training", art="befund", ersetzt="1")
    aus = ms.remember("Nochmal arXiv:2405.03637. Beleg: Abstract", tags="int8-training", art="befund")
    assert "  archiv#2 (" in aus and "  archiv#1 (" not in aus, aus


def test_fehlende_fundstelle_und_belegstaerke_werden_angemahnt():
    aus = ms.remember("Kleine Modelle lernen Zellautomaten schlecht.", tags="zellautomaten", art="befund")
    assert "Keine Fundstelle erkannt" in aus and "Belegstaerke fehlt" in aus, aus
    aus = ms.remember(_BEFUND_A, tags="int8-training", art="befund")
    assert "Keine Fundstelle" not in aus and "Belegstaerke fehlt" not in aus, aus
    # Eine Luecke hat naturgemaess keine Fundstelle, eine Spur keinen Beleg.
    aus = ms.remember("Niemand misst Kopfbreiten unter 16.", tags="winzige-transformer", art="luecke")
    assert "Keine Fundstelle" not in aus and "Belegstaerke" not in aus, aus
    aus = ms.remember("Eine Zweitmeinung nennt Silva 2024 Chess Transformer.", tags="schach", art="spur")
    assert "Keine Fundstelle" not in aus and "Belegstaerke" not in aus, aus


def test_belegstaerke_zaehlt_nur_als_angabe_nicht_als_wortteil():
    """0.5.1 H58: "Speicherbelegung" oder "no evidence for X" galten als
    Belegstaerke, und der Hinweis auf die fehlende blieb aus."""
    for text in ("Befund C zur Speicherbelegung bei int8, https://z.org/q/r",
                 "Finding D: no evidence for gains at int8, https://z.org/q/s"):
        aus = ms.remember(text, tags="int8-training", art="befund")
        assert "Belegstaerke fehlt" in aus, (text, aus)
    for text in ("Befund E, https://z.org/q/t Belegstärke: Volltext",
                 "Befund F, https://z.org/q/u Beleg: geprueft am Code",
                 "Finding G, https://z.org/q/v evidence level: full text",
                 "Befund H, https://z.org/q/w (unbestätigt)"):
        aus = ms.remember(text, tags="int8-training", art="befund")
        assert "Belegstaerke fehlt" not in aus, (text, aus)


def test_fetter_link_ist_dieselbe_quelle():
    """0.5.1 H60: **https://x.org/a/b** gab den Schluessel "x.org/a/b**", und die
    schon abgelegte Quelle x.org/a/b wurde nicht gemeldet."""
    assert ms._quellen("Fund **https://x.org/a/b** und *https://x.org/c/d*.") == [
        "x.org/a/b", "x.org/c/d"]
    ms.remember("Fund A, https://x.org/a/b Beleg: Volltext", tags="a", art="befund")
    aus = ms.remember("Fund B, **https://x.org/a/b** Beleg: Abstract", tags="a", art="befund")
    assert "  archiv#1 (x.org/a/b)" in aus, aus


def test_jede_nummer_traegt_den_archivnamen():
    aus = ms.remember(_BEFUND_A, tags="int8-training", art="befund")
    assert aus.startswith("Gespeichert archiv#1 "), aus
    assert "archiv#1" in ms.zeige("archiv#1") and "archiv#1" in ms.recall("Collage")
    assert "archiv#1" in ms.einordnen("1", art="methode")
    assert "gehoert zum Gedaechtnis" in ms.zeige("werkbank#1")


def test_fremde_nummern_im_text_bleiben_beim_lesen_und_bearbeiten_unberuehrt():
    """0.5.1 Nr. 6: "PR #482" und "Farbe #333" wurden zu "archiv#482" und
    "archiv#333" - und wer den gezeigten Text per bearbeiten zurueckgab,
    schrieb die Vorsaetze fest in die Datei."""
    ms.remember(_BEFUND_A, tags="int8-training", art="befund")
    ms.remember("Rang #1 der Liste, Korrektur in PR #482, Textfarbe #333, siehe [[1]]. "
                "Beleg: Volltext", tags="int8-training", art="befund")
    aus = ms.zeige("2")
    assert "PR #482" in aus and "Textfarbe #333" in aus and "[[archiv#1]]" in aus, aus
    gezeigt = aus.split("\n", 1)[1].strip()
    assert "Rang archiv#1" in gezeigt, gezeigt   # gibt es, also benannt
    ms.bearbeiten("archiv#2", text=gezeigt.replace("der Liste", "der Bestenliste"))
    with sqlite3.connect(ms.DB_PATH) as conn:
        text = conn.execute("SELECT content FROM eintrag WHERE id = 3").fetchone()[0]
    assert "archiv#" not in text and "Rang #1 der Bestenliste" in text, text


def test_querverweis_uebersteht_den_rundlauf_ueber_bearbeiten():
    """0.5.1 Nr. 6, Nachbesserung: die Regel fuer "archiv#N" griff auch in
    "[[archiv#2]]" und liess "[[#2]]" zurueck - das ist kein Querverweis mehr
    und wird beim Lesen nicht mehr benannt."""
    ms.remember("a und [[2]] und siehe #2 und PR #482. Beleg: Volltext",
                tags="int8-training", art="befund")
    ms.remember(_BEFUND_A, tags="int8-training", art="befund")
    gezeigt = ms.zeige("1").split("\n", 1)[1].strip()
    assert "[[archiv#2]]" in gezeigt and "siehe archiv#2" in gezeigt, gezeigt
    ms.bearbeiten(1, text=gezeigt.replace("a und", "A und"))
    with sqlite3.connect(ms.DB_PATH) as conn:
        text = conn.execute("SELECT content FROM eintrag WHERE id = 3").fetchone()[0]
    assert text == "A und [[2]] und siehe #2 und PR #482. Beleg: Volltext", text
    assert "[[archiv#2]]" in ms.zeige("3"), ms.zeige("3")

def test_fremder_name_auf_archiv_bleibt_beim_speichern_ganz():
    """Durchsicht 0.5.1: der eigene Name wurde auch am Ende eines fremden
    weggenommen - aus "mein-archiv#2" wurde dauerhaft "mein-#2" in der Datei."""
    ms.remember("Querbezug: siehe mein-archiv#2, kochbuch-archiv#3 und x.archiv#4, "
                "eigener archiv#1. Beleg: Volltext", tags="int8-training", art="befund")
    with sqlite3.connect(ms.DB_PATH) as conn:
        text = conn.execute("SELECT content FROM eintrag WHERE id = 1").fetchone()[0]
    assert text == ("Querbezug: siehe mein-archiv#2, kochbuch-archiv#3 und x.archiv#4, "
                    "eigener #1. Beleg: Volltext"), text
    gezeigt = ms.zeige("1")
    assert "mein-archiv#2" in gezeigt and "eigener archiv#1" in gezeigt, gezeigt


def test_spur_ist_ausgeblendet_und_wird_gezaehlt():
    ms.remember("Eine Zweitmeinung nennt eine Arbeit zu flauschigen Zellautomaten.", tags="zellautomaten", art="spur")
    aus = ms.recall("flauschigen Zellautomaten")
    assert "Keine Treffer" in aus and "1 Spuren/Verworfene ausgeblendet" in aus, aus
    assert "archiv#1" in ms.recall("flauschigen Zellautomaten", art="spur")
    ms.remember("Erfunden: Grcic 2023 zu flauschigen Zellautomaten, nicht auffindbar.",
                tags="zellautomaten", art="verworfen")
    aus = ms.recall("flauschigen Zellautomaten")
    assert "Keine Treffer" in aus and "2 Spuren/Verworfene ausgeblendet" in aus, aus
    assert "archiv#2" in ms.recall("flauschigen Zellautomaten", art="spur,verworfen")


def test_arten_des_gedaechtnisses_gelten_im_archiv_nicht():
    aus = ms.remember("Ein Fallstrick.", tags="x", art="fallstrick")
    assert aus.startswith("Fehler") and "befund" in aus, aus


def test_memory_db_trifft_nie_das_archiv():
    """Ein gesetztes MEMORY_DB (Gedaechtnis) darf das Archiv nicht umleiten - und umgekehrt."""
    alt = {k: os.environ.pop(k, None) for k in ("ARCHIVE_DB", "MEMORY_DB")}
    try:
        os.environ["MEMORY_DB"] = "/home/x/frugal-memory/memory.db"
        repo = Path("/irgendwo/frugal-memory")
        assert ms._db_pfad(repo, "archive.db", "ARCHIVE_DB") == repo / "archive.db"
        os.environ["ARCHIVE_DB"] = "/home/x/archiv/archive.db"
        assert ms._db_pfad(repo) == Path("/home/x/frugal-memory/memory.db")
        paket = Path("/usr/lib/python3/site-packages")
        assert ms._db_pfad(paket, "archive.db", "UNGESETZT").parts[-2:] == ("frugal-memory", "archive.db")
    finally:
        for k, v in alt.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def test_wegwerfordner_liegen_unter_der_laufwurzel():
    """0.5.1 T1: jeder volle Lauf liess rund 90 Wegwerfordner im Temp-Verzeichnis
    liegen, und ein tmpfs unter /tmp lief voll. Was hier und in den Unterprozessen
    angelegt wird, muss unter der einen Wurzel liegen, die am Ende verschwindet."""
    wurzel = Path(_WURZEL).resolve()
    assert wurzel.name.startswith("archtest-lauf-"), wurzel
    assert Path(tempfile.gettempdir()).resolve() == wurzel
    assert Path(os.environ["TMPDIR"]).resolve() == wurzel
    assert wurzel in Path(tempfile.mkdtemp()).resolve().parents


def test_die_suite_erbt_keine_schalter_aus_der_shell():
    """0.5.1 Nr. 22: ein in der Shell gesetztes MEMORY_TOOLS_OFF nahm dem Archiv
    remember weg, und die Unterprozesse oeffneten das MEMORY_DB des Nutzers."""
    assert "MEMORY_TOOLS_OFF" not in os.environ and not ms.WERKZEUGE_AUS, ms.WERKZEUGE_AUS
    assert Path(os.environ["MEMORY_DB"]).parent.name.startswith("archtest-import-"), os.environ["MEMORY_DB"]


def test_beschreibungen_und_anweisung_sind_die_des_archivs():
    werkzeuge = {w.name: w.description for w in ms.server._tool_manager.list_tools()}
    assert werkzeuge["remember"].startswith("Stores one literature entry"), werkzeuge["remember"][:80]
    for name in ("remember", "recall", "einordnen"):
        assert "befund" in werkzeuge[name] and "fallstrick" not in werkzeuge[name], name
    assert "archiv#N" in ms.server._lowlevel_server.instructions


def test_verdichten_und_themen_empfehlen_im_archiv_keine_chronik():
    """0.5.1 Nr. 47: verdichten riet zu art="verlauf" (englisch kind="history"),
    die es im Archiv nicht gibt - der Aufruf endete mit "Unbekannte Art"."""
    code = """
import memory_server as ms
ms._archiv_einrichten()
w = {t.name: t.description for t in ms.server._tool_manager.list_tools()}
print(w["verdichten" if "verdichten" in w else "consolidate"])
print(w["themen" if "themen" in w else "topics"])
"""
    tmp = Path(tempfile.mkdtemp(prefix="archtest-verd-"))
    for sprache in ("de", "en"):
        env = dict(os.environ, MEMORY_LANG=sprache, ARCHIVE_DB=str(tmp / f"a-{sprache}.db"),
                   MEMORY_DB=str(tmp / "m.db"))
        aus = subprocess.run([sys.executable, "-c", code], cwd=HIER, env=env,
                             capture_output=True, text=True)
        assert aus.returncode == 0, aus.stderr
        for wort in ("verlauf", "history", "chronicle", "Chronik"):
            assert wort not in aus.stdout, (sprache, wort, aus.stdout)
        assert ('Default "alle"' if sprache == "de" else 'Default "all"') in aus.stdout, aus.stdout


def test_server_startet_mit_schalter_und_englisch():
    """`--archiv` ueber main(), deutsch und englisch: Werkzeuge, Arten, Name, Datei."""
    tmp = Path(tempfile.mkdtemp(prefix="archtest-start-"))
    code = """
import sys, memory_server as ms
art = sys.argv[1]
sys.argv = ["frugal-memory", "--archiv"]
ms.server.run = lambda **k: None
ms.main()
w = {t.name: t.description for t in ms.server._tool_manager.list_tools()}
print(sorted(w))
print(ms.DB_PATH.name, ms.NAME)
print("finding" in w["remember"] or "befund" in w["remember"], "pitfall" in w["remember"] or "fallstrick" in w["remember"])
print(ms.remember("A paper, https://arxiv.org/abs/2405.03637 Evidence: abstract", tags="t", art=art))
"""
    for sprache, art, name, gespeichert in (("de", "befund", "archiv", "Gespeichert archiv#1"),
                                             ("en", "finding", "archive", "Stored archive#1")):
        env = dict(os.environ, MEMORY_LANG=sprache, ARCHIVE_DB=str(tmp / f"archive-{sprache}.db"),
                   MEMORY_DB=str(tmp / "memory.db"))
        aus = subprocess.run([sys.executable, "-c", code, art, "x"], cwd=HIER, env=env,
                             capture_output=True, text=True)
        assert aus.returncode == 0, aus.stderr
        zeilen = aus.stdout.strip().splitlines()
        assert zeilen[1] == f"archive-{sprache}.db {name}", zeilen
        assert zeilen[2] == "True False", (sprache, zeilen)
        assert zeilen[3].startswith(gespeichert), (sprache, zeilen)
    assert not (tmp / "memory.db").exists(), "Gedaechtnis im Archivbetrieb angelegt"


def test_sprachfehler_im_archiv_nennt_archiv_und_schalter():
    """0.5.1 Nr. 14: der Rat sagte "Dieses Gedaechtnis" und nachziehen ohne
    --archiv. Wer ihm folgte, stellte memory.db um, und das Archiv blieb gesperrt."""
    import morphologie
    ms.remember(_BEFUND_A, tags="int8-training", art="befund")
    for sprache, muss, darf_nicht in (
            ("en", ("This archive", "nachziehen.py --archive",
                    "frugal-memory-nachziehen --archive"), "This memory"),
            ("de", ("Dieses Archiv", "nachziehen.py --archiv ",
                    "frugal-memory-nachziehen --archiv "), "Dieses Gedaechtnis")):
        if sprache == "de":   # dieselbe Lage spiegelbildlich: Datei englisch, Server deutsch
            ms.DB_PATH = ms.DB_PATH.parent / "englisch.db"
            morphologie.SPRACHE = "en"
            ms.remember("A paper, https://arxiv.org/abs/2405.03637 Evidence: abstract",
                        tags="t", art="finding")
        morphologie.SPRACHE = "en" if sprache == "en" else "de"
        try:
            ms._connect()
        except ms.Abgelehnt as fehler:
            text = str(fehler)
        else:
            raise AssertionError("Archiv in fremder Sprache angenommen")
        finally:
            morphologie.SPRACHE = "de"
        for teil in muss:
            assert teil in text, (sprache, teil, text)
        assert darf_nicht not in text, text


def test_gast_am_archiv_raet_zum_schalter_und_nennt_das_archiv():
    """Schlusspruefung: der Gast riet bei altem Schemastand zu nachziehen.py
    ohne --archiv (das stellte memory.db um, wie bei 0.5.1 Nr. 14) und nannte
    das Archiv wie einen Rechner. Dasselbe fuer eine Datei vom Zwischenstand,
    die auf Stand 7 in der alten Rechnung steht - die nahm der Gast still an."""
    ms.remember(_BEFUND_A, tags="int8-training", art="befund")
    for schluessel, wert, muss in (("einheit", "umschrift2-de", "umschrift2-de"),
                                   ("stand", "6", "Schemastand 6")):
        conn = sqlite3.connect(ms.DB_PATH)
        conn.execute("UPDATE schema SET wert = ? WHERE schluessel = ?", (wert, schluessel))
        conn.commit()
        conn.close()
        ms.GAST = True
        try:
            ms.recall("Gleitkomma")
        except ms.Abgelehnt as fehler:
            text = str(fehler)
        else:
            raise AssertionError(f"Gast hat ein Archiv mit {schluessel}={wert} angenommen")
        finally:
            ms.GAST = False
        assert muss in text and "Dieses Archiv" in text, text
        assert "nachziehen.py --archiv " in text and "frugal-memory-nachziehen --archiv" in text, text
        assert f"'{ms.NAME}'" not in text and f"Auf {ms.NAME}" not in text, text


def test_anweisung_und_beschreibung_nennen_den_eigenen_archivnamen():
    """0.5.1 Nr. 15: mit ARCHIVE_NAME hiessen die Nummern kochbuch#N, Anweisung
    und remember-Beschreibung sagten aber archiv#N - und so notierte Nummern
    weist das Archiv als fremd ab."""
    tmp = Path(tempfile.mkdtemp(prefix="archtest-name-"))
    code = """
import memory_server as ms
ms._archiv_einrichten()
w = {t.name: t.description for t in ms.server._tool_manager.list_tools()}
print(ms.server._lowlevel_server.instructions)
print(w["remember"])
"""
    for sprache, alt in (("de", "archiv#"), ("en", "archive#")):
        env = dict(os.environ, MEMORY_LANG=sprache, ARCHIVE_NAME="Kochbuch",
                   ARCHIVE_DB=str(tmp / f"a-{sprache}.db"), MEMORY_DB=str(tmp / "m.db"))
        aus = subprocess.run([sys.executable, "-c", code], cwd=HIER, env=env,
                             capture_output=True, text=True)
        assert aus.returncode == 0, aus.stderr
        assert "kochbuch#N" in aus.stdout and "kochbuch#id" in aus.stdout, (sprache, aus.stdout)
        assert alt not in aus.stdout, (sprache, aus.stdout)


def test_gedaechtnisdatei_als_archiv_wird_abgelehnt():
    """0.5.1 H1, Gegenrichtung: zeigte ARCHIVE_DB auf eine memory.db, nahm
    das Archiv sie still an und trug seine Arten in ihr Vokabular ein."""
    probe = "import memory_server as ms; ms.remember('Kompass klemmt', tags='p', art='fallstrick')"
    lauf = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True,
                          env={**os.environ, "MEMORY_DB": str(ms.DB_PATH)},
                          cwd=Path(__file__).resolve().parent)
    assert lauf.returncode == 0, lauf.stderr
    try:
        ms.recall("Kompass")
    except ms.Abgelehnt as fehler:
        assert "ARCHIVE_DB" in str(fehler) and str(ms.DB_PATH) in str(fehler), fehler
    else:
        raise AssertionError("die Gedaechtnisdatei wurde als Archiv angenommen")
    conn = sqlite3.connect(ms.DB_PATH)
    try:
        assert not conn.execute("SELECT 1 FROM art_vokabular WHERE art = 'befund'").fetchone()
    finally:
        conn.close()


# --------------------------------------------------------------------------
def main() -> int:
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    fehler = 0
    for name, fn in tests:
        ms.DB_PATH = Path(tempfile.mkdtemp(prefix="archtest-")) / "archive.db"
        del ms._OFFENE_FRAGEN[:]
        try:
            fn()
            print(f"ok    {name}")
        except Exception:
            fehler += 1
            print(f"FEHLER {name}")
            traceback.print_exc()
    print(f"\n{len(tests) - fehler}/{len(tests)} bestanden")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
