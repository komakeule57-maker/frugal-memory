#!/usr/bin/env python3
"""Uebernimmt ein Datei-Memory (ein Ordner voller *.md) in die memory.db.

Absatzweise, weil das gemessen die brauchbare Koernung ist: ganze Dateien als
je ein Eintrag liefern bei limit=10 rund 261 KB zurueck statt 5,7 KB.

Mehrfach aufrufbar - bereits vorhandene Absaetze werden uebersprungen.

Geschrieben wird in `eintrag`, den Speicher ab Schemastand 5; den FTS-Index
`suche` ziehen die Trigger nach. Die neuen Eintraege tragen die Art 'gemischt'
und bekommen sie beim Lesen per einordnen().

    python3 import_memos.py [ordner] [--dry-run] [--with-index]
    frugal-memory-import [ordner] [--dry-run] [--with-index]   (pip-Installation)

--trocken und --mit-index gelten weiter als deutsche Schreibweise.

--mit-index nimmt zusaetzlich MEMORY.md auf, und zwar zeilenweise statt
absatzweise: jeder Listenpunkt ist ein eigener Eintrag. Das ist noetig, bevor
man den Index kuerzt - manche Fakten stehen NUR dort und in keiner Memo-Datei.
Danach nicht mehr verwenden: die gekuerzten Zeilen kaemen sonst zusaetzlich zu
den ausfuehrlichen in die Datenbank, ohne etwas beizutragen.
"""

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import memory_server as ms

# Claude Code legt sein Datei-Gedaechtnis unter ~/.claude/projects/<projekt>/memory
# ab, wobei <projekt> der Arbeitsordner ist, in dem jedes Zeichen ausser
# Buchstaben und Ziffern zum Bindestrich wird (so im Programm von Claude Code,
# 2.1.330: replace(/[^a-zA-Z0-9]/g, "-")). Bis 0.5.0 wurde nur '/' ersetzt, und
# unter /home/u/my_project lag die Vermutung daneben (0.5.1 Nr. P1).
# Ohne Argument wird daraus der Ordner fuer das aktuelle Verzeichnis geraten -
# das trifft aber nur zu, wenn man IM gemeinten Projekt steht, und fast niemand
# tut das, weil das Skript hier im Repo liegt. Der Rateschluss bleibt trotzdem
# richtig; was fehlte, war die Hilfe beim Danebenliegen: statt nur "Kein Ordner"
# zeigt `_kandidaten()` die tatsaechlich vorhandenen Memory-Ordner des Rechners.
PROJEKTWURZEL = Path.home() / ".claude/projects"


def standard_ordner() -> Path:
    return PROJEKTWURZEL / re.sub(r"[^A-Za-z0-9]", "-", str(Path.cwd())) / "memory"


def _kandidaten() -> list:
    """Alle Memory-Ordner auf diesem Rechner, die ueberhaupt Memos enthalten."""
    if not PROJEKTWURZEL.is_dir():
        return []
    return sorted(
        p for p in PROJEKTWURZEL.glob("*/memory")
        if p.is_dir() and any(p.glob("*.md"))
    )


INDEX = "MEMORY.md"          # der Index selbst gehoert nicht in die Datenbank
MIN_ZEICHEN = 40             # Ueberschriften und Fragmente bringen nichts
MAX_ZEICHEN = 1200           # darueber zerteilen: ein einziger Riesenabsatz frisst
                             # sonst die ganze Rueckgabe von recall
# Trennstellen nach Vorliebe - erst Absaetze, zuletzt Kommas
TRENNER = ("\n\n", "\n", ". ", "; ", ", **", ", ")


def zerteile(text: str, grenze: int = MAX_ZEICHEN) -> list:
    """Schneidet zu lange Stuecke an der obersten passenden Trennstelle."""
    if len(text) <= grenze:
        return [text]
    for sep in TRENNER:
        if sep not in text:
            continue
        stuecke, puffer = [], ""
        for teil in text.split(sep):
            kandidat = f"{puffer}{sep}{teil}" if puffer else teil
            if puffer and len(kandidat) > grenze:
                stuecke.append(puffer)
                puffer = teil
            else:
                puffer = kandidat
        if puffer:
            stuecke.append(puffer)
        if len(stuecke) > 1:
            fertig = []
            for s in stuecke:
                fertig.extend(zerteile(s, grenze) if len(s) > grenze else [s])
            return fertig
    return [text[i:i + grenze] for i in range(0, len(text), grenze)]


def zeitstempel(pfad: Path, text: str) -> str:
    """Bevorzugt das 'modified' aus dem Frontmatter, sonst die Dateizeit.

    Nur aus dem Kopf, den auch rumpf() als solchen abschneidet: ein
    eingeruecktes 'modified:' im Rumpf (ein YAML-Beispiel) wurde sonst zum
    Datum des Eintrags - falsch, aber echt aussehend (0.5.1 H76).
    """
    kopf = FRONTMATTER.match(text)
    m = kopf and _ist_frontmatter(kopf.group(1)) and re.search(
        r"^\s*modified:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})", kopf.group(1), re.M)
    if m:
        return f"{m.group(1)} 00:00:00"
    return datetime.fromtimestamp(pfad.stat().st_mtime, timezone.utc).strftime(
        "%Y-%m-%d %H:%M:%S"
    )


# Frontmatter nur, wenn die Datei damit ANFAENGT und der Block wie YAML aussieht.
# Bis 0.5.0 fiel alles bis zum zweiten '---' irgendwo im Text weg - eine
# Tabellen-Trennzeile |---|---| reichte, und die Saetze davor waren still
# verloren (0.5.1 Nr. 19). Ein Block aus Prosa zwischen zwei Linien bleibt Text:
# lieber ein Kopf zu viel im Bestand als ein Absatz zu wenig.
FRONTMATTER = re.compile(r"\A\s*---[ \t]*\n(.*?)^---[ \t]*$", re.S | re.M)
# Strenger seit der zweiten Durchsicht: eine Ueberschrift ('# ...') sieht aus wie
# ein YAML-Kommentar, eine Markdown-Liste wie eine YAML-Liste und "Hinweis: ..."
# wie ein Feld - der ganze Block fiel still weg. Frontmatter-Schluessel sind
# klein geschrieben (name, description, tags, modified), ein Satz faengt gross
# an; Listenpunkte und Einrueckung zaehlen nur unter einem Schluessel. Eine
# Raute macht den Block zu Text - auch ein echter YAML-Kommentar: lieber ein
# Kopf zu viel im Bestand.
YAML_SCHLUESSEL = re.compile(r"^[a-z_][\w.-]*\s*:(\s|$)")
YAML_FORTSETZUNG = re.compile(r"^(\s|- )")


def _ist_frontmatter(block: str) -> bool:
    schluessel = False
    for zeile in (z for z in block.splitlines() if z.strip()):
        if YAML_SCHLUESSEL.match(zeile):
            schluessel = True
        elif not (schluessel and YAML_FORTSETZUNG.match(zeile)):
            return False
    return True


def rumpf(text: str) -> str:
    m = FRONTMATTER.match(text)
    if m and _ist_frontmatter(m.group(1)):
        return text[m.end():].strip()
    return text.strip()



HILFE = """usage: frugal-memory-import [folder] [--dry-run] [--with-index]

Imports a folder of markdown memory files (*.md) paragraph by paragraph.
  --dry-run     only count, store nothing (also --trocken)
  --with-index  also import MEMORY.md, one entry per list item (also --mit-index)"""

# Jeder Schalter in beiden Sprachen. Bis 0.3.0 galt nur `--trocken`, und ein
# `--dry-run` wurde uebergangen - der Probelauf importierte wirklich.
SCHALTER = {"--trocken": "trocken", "--dry-run": "trocken",
            "--mit-index": "mit_index", "--with-index": "mit_index"}


def main() -> int:
    if "-h" in sys.argv[1:] or "--help" in sys.argv[1:]:
        print(HILFE)
        return 0
    unbekannt = [a for a in sys.argv[1:] if a.startswith("-") and a not in SCHALTER]
    if unbekannt:
        print(f"frugal-memory-import: unknown option {', '.join(unbekannt)} - nothing imported.\n\n{HILFE}",
              file=sys.stderr)
        return 2
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    # Jeder weitere Ordner fiel still weg, und der Lauf endete mit 0 - man
    # glaubte beide importiert (0.5.1 H66). Abgewiesen statt nacheinander
    # importiert: ein halber Import mit Fehler im zweiten Ordner waere schwerer
    # zu durchschauen als keiner.
    if len(args) > 1:
        print(ms._t("frugal-memory-import: nur ein Ordner auf einmal, nicht {n} ({ordner}) - "
                    "nichts importiert.", n=len(args), ordner=", ".join(args)) + f"\n\n{HILFE}",
              file=sys.stderr)
        return 2
    gewollt = {SCHALTER[a] for a in sys.argv[1:] if a in SCHALTER}
    trocken = "trocken" in gewollt
    mit_index = "mit_index" in gewollt
    ordner = Path(args[0]).expanduser() if args else standard_ordner()
    if not ordner.is_dir():
        print(f"Kein Ordner: {ordner}")
        if not args:
            print("Ohne Argument wird der Ordner aus dem Arbeitsverzeichnis geraten -")
            print("gemeint ist das Projekt, dessen Memory importiert werden soll,")
            print("nicht der Ordner, in dem dieses Skript liegt.")
            gefunden = _kandidaten()
            if gefunden:
                print("Auf diesem Rechner liegen Memos in:")
                for k in gefunden:
                    print(f"    {k}")
                name = Path(sys.argv[0]).name
                aufruf = f"python3 {name}" if name.endswith(".py") else name
                print(f"Also z.B.: {aufruf} {gefunden[0]}")
            else:
                print(f"Unter {PROJEKTWURZEL}/*/memory liegt keiner - Pfad mitgeben.")
        return 1

    dateien = sorted(p for p in ordner.glob("*.md") if p.name != INDEX)
    # Nur der Name genau so: auf APFS und NTFS ist (ordner / INDEX).exists()
    # auch fuer eine memory.md wahr, die oben schon als Memo gelistet ist.
    if mit_index and any(p.name == INDEX for p in ordner.iterdir()):
        dateien.append(ordner / INDEX)
    if not dateien:
        print(f"Keine *.md in {ordner} (ausser {INDEX})")
        return 1

    # Der Probelauf auf einem frischen Pfad legte die Datei an und schrieb ihr
    # die Sprache der Shell fest - ein Server in der anderen Sprache wies die
    # leere Datei danach ab (0.5.1 Nr. 28). Ohne Datei ist nichts bekannt.
    ohne_datei = trocken and not ms.DB_PATH.exists()
    # Auf einer aelteren Datei baute _connect() sie um und schrieb den neuen Stand
    # fest - schon der Probelauf sperrte damit alle Server mit altem Code aus
    # (zweite Durchsicht). Er liest sie deshalb nur und sagt, was der echte Lauf
    # taete. Neuere Dateien weist _connect() ohne Umbau ab, wie im echten Lauf.
    stand = None if ohne_datei or not trocken else (ms._stand_der_datei(ms.DB_PATH) or (None,))[0]
    alt_lesend = stand is not None and stand < ms.SCHEMA_STAND
    # Eine Ablehnung (fremde Datei, Archiv, Sprache) als Meldung wie in
    # nachziehen, nicht als Traceback (Durchsicht von H1/H2).
    try:
        if alt_lesend:
            gespeichert = ms._sprache_der_datei(ms.DB_PATH)
            if gespeichert not in (None, ms.morphologie.SPRACHE):
                raise ms.Abgelehnt(ms._sprachfehler(gespeichert))
            try:
                conn = ms.sqlite3.connect(ms._uri_lesend(ms.DB_PATH), uri=True,
                                          timeout=ms.SPERRFRIST)
            except ms.sqlite3.Error as fehler:
                raise ms._nicht_zu_oeffnen(fehler) from fehler
        else:
            conn = None if ohne_datei else ms._connect()
    except ms.Abgelehnt as fehler:
        print(fehler, file=sys.stderr)
        return 2
    try:
        # Vorhandenes einmal normalisiert einlesen. Ein exakter Vergleich
        # uebersieht Stuecke, die sich nur in der Einrueckung unterscheiden -
        # genau so sind am 2026-09-10 35 Doppler entstanden.
        tabelle = None if ohne_datei else next(
            (t for t in ("eintrag", "mem") if ms._gibt_es(conn, t)), None)
        bekannt = set() if tabelle is None else {
            re.sub(r"\s+", " ", r[0]).strip()
            for r in conn.execute(f"SELECT content FROM {tabelle}")
        }
        neu = uebersprungen = kurz = 0
        kein_utf8 = []
        # Je zerschnittenem Absatz die Ids seiner Stuecke. Nur sie koennen eine
        # Kette sein: zwei Absaetze, die der Autor getrennt hat, band die
        # Vermutung sonst zusammen, wenn der erste offen endete und der
        # zweite klein anfing ("npm ...", 0.5.1 H38).
        zerschnitten = []
        for pfad in dateien:
            # Memos und Notizen sind UTF-8, die Systemkodierung (Windows: cp1252)
            # machte Umlaute zu Zeichensalat oder brach ab (0.5.1 Nr. 20). Wer
            # nicht UTF-8 ist, wird nicht umgedeutet, sondern genannt. -sig, weil
            # Windows-Editoren gern eine Byte-Order-Mark voranstellen, die sonst
            # das Frontmatter verdeckt.
            try:
                text = pfad.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError as exc:
                kein_utf8.append(pfad)
                print(ms._t("Uebersprungen, kein UTF-8: {pfad} (Byte {pos}). Als UTF-8 "
                            "speichern und erneut importieren.", pfad=pfad, pos=exc.start),
                      file=sys.stderr)
                continue
            # Wie remember: zusammengesetzt speichern. Gerade Memos vom Mac
            # kommen zerlegt, der Dateiname (die Marke) dort immer (0.5.1 H22).
            text = ms.kanonisch(text)
            ts = zeitstempel(pfad, text)
            ist_index = pfad.name == INDEX
            if ist_index:
                # Der Index ist eine Liste, kein Fliesstext - je Punkt ein Eintrag.
                stuecke = [z for z in text.splitlines() if z.lstrip().startswith("- ")]
            else:
                stuecke = re.split(r"\n\s*\n", rumpf(text))

            for stueck in stuecke:
                # Marke: bei Memo-Dateien der Dateiname, beim Index das Ziel des
                # Verweises ("- [Titel](slug.md) — ...") - sonst traegt der halbe
                # Bestand "index" und man sieht Treffern nicht an, worum es geht.
                marke = ms.kanonisch(pfad.stem)
                if ist_index:
                    m = re.search(r"\]\((.+?)\.md\)", stueck)
                    marke = m.group(1) if m else "index"
                geteilt = zerteile(stueck.strip())
                eigene = []
                if len(geteilt) > 1:
                    zerschnitten.append(eigene)
                for absatz in geteilt:
                    absatz = absatz.strip()
                    # Die Grenze gilt fuer eigenstaendige Absaetze. Das kurze
                    # Ende eines zerschnittenen ist ein ganzer Satz und fiel bis
                    # 0.5.0 still weg (0.5.1 Nr. 10). Angehaengt wird es nicht:
                    # das veraenderte Vorstueck kaeme beim naechsten Lauf als
                    # Doppel neben das schon importierte.
                    if not absatz:
                        continue
                    if len(absatz) < MIN_ZEICHEN and len(geteilt) == 1:
                        kurz += 1
                        continue
                    schluessel = re.sub(r"\s+", " ", absatz).strip()
                    if schluessel in bekannt:
                        uebersprungen += 1
                        continue
                    bekannt.add(schluessel)
                    if trocken:
                        neu += 1
                        continue
                    # Dieselben Wege wie `remember`: Ableitungen in der
                    # Schreibweise des Index, Marken- und Woerterverzeichnis
                    # mitfuehren. Bis 2026-10-19 rechnete der Import selbst
                    # und liess die Umschrift-Faltung und beide Verzeichnisse aus.
                    stems, teile = ms._ableitungen(conn, absatz, marke)
                    eigene.append(conn.execute(
                        "INSERT INTO eintrag (content, tags, ts, stems, teile)"
                        " VALUES (?,?,?,?,?)",
                        (absatz, marke, ts, stems, teile),
                    ).lastrowid)
                    ms._marken_eintragen(conn, marke)
                    ms._vokabel_eintragen(conn, f"{absatz} {marke}")
                    neu += 1
        if not trocken:
            # Zerschnittene Memos als Kette vermerken - nur unter dem, was
            # dieser Lauf eingelesen hat, und je Absatz fuer sich. Der Import
            # ist der einzige Ort, an dem Ketten entstehen.
            for eigene in zerschnitten:
                if len(eigene) > 1:
                    ms._ketten_nachtragen(conn, eigene)
            conn.commit()
        gesamt = 0 if tabelle is None else conn.execute(
            f"SELECT count(*) FROM {tabelle}").fetchone()[0]
    finally:
        if conn is not None:
            conn.close()

    zahlen = dict(neu=neu, dateien=len(dateien) - len(kein_utf8), vorhanden=uebersprungen,
                  gesamt=gesamt)
    print(ms._t("Wuerde uebernehmen: {neu} Absaetze aus {dateien} Dateien ({vorhanden} schon "
                "vorhanden). Bestand jetzt: {gesamt}", **zahlen) if trocken else
          ms._t("Uebernommen: {neu} Absaetze aus {dateien} Dateien ({vorhanden} schon "
                "vorhanden). Bestand jetzt: {gesamt}", **zahlen))
    if kurz:
        print(ms._t("Weggelassen, weil kuerzer als {min} Zeichen: {n} Absaetze.",
                    min=MIN_ZEICHEN, n=kurz))
    if kein_utf8:
        print(ms._t("Nicht gelesen, kein UTF-8: {n} Dateien (siehe oben).", n=len(kein_utf8)))
    if alt_lesend:
        print(ms._t("Datenbank steht auf Schemastand {stand}. Der echte Import hebt sie auf "
                    "{soll} - danach lehnen Server mit aelterem Code (0.5.0: bis 6) sie ab.",
                    stand=stand, soll=ms.SCHEMA_STAND))
    if ohne_datei:
        print(ms._t("Datenbank: {pfad} (noch nicht angelegt)", pfad=ms.DB_PATH))
    else:
        print(ms._t("Datenbank: {pfad} ({kb} KB)", pfad=ms.DB_PATH,
                    kb=f"{ms.DB_PATH.stat().st_size / 1024:.0f}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
