"""Deutsche Beugung und Komposita fuer die FTS5-Suche - ohne Fremdbibliothek.

Zwei Verfahren, beide beim Speichern angewandt und bei der Suche gespiegelt:

* ``stem``    - regelbasierter Stemmer (Snowball-Deutsch, eingedampft).
                "gesperrt" und "sperrte" fallen beide auf "sperrt".
* ``zerlege`` - Kompositazerlegung gegen das Vokabular des Index selbst.
                "Fusionskatalysator" -> ["fusion", "katalysator"].
                Braucht bewusst kein Woerterbuch: was schon gespeichert wurde,
                ist das Woerterbuch.

Messwerte an 34 echten Memo-Dateien (728 Absaetze, je 60 belegte Testfaelle):
exakt allein 0/60 Beugung und 0/60 Komposita, mit diesen beiden Spalten
27/60 bzw. 32/60 - ohne Treffer bei echten Fragen zu verlieren. Die 32/60
sind MIT dem Selbsttreffer-Fehler in `zerlege` gemessen (bis 2026-09-29
wurden Komposita mit 11-12 Buchstaben nie zerlegt) und nicht nachgemessen.
Nach dem Fix auf 260 echten Fragen: R@8 80,4 -> 81,2 %, also Gleichstand -
gebaut als Fehlerbehebung, nicht als Gewinn.
"""

import os
import re
import unicodedata

# Am Unterstrich wird getrennt, wie es der FTS5-Tokenisierer tut. Mit `\w+`
# stand "retries_exhausted_hook" als EIN Stamm in der Spalte, FTS5 zerlegte ihn
# in drei Glieder, und die vorderen blieben ungestemmt: "retry" fand den
# Bezeichner nicht (0.5.1 Nr. 36).
_WORT = re.compile(r"[^\W_]+", re.UNICODE)

# Sprache des Bestands: "en" (Vorgabe seit 0.3.0) oder "de". Bestimmt den
# Stemmer und ob Komposita zerlegt werden. Zur Laufzeit gelesen, nicht beim
# Import festgeschrieben - die Tests schalten um, ohne das Modul neu zu laden.
# Ohne MEMORY_LANG (SPRACHE_FEST falsch) folgt memory_server der Sprache des
# vorhandenen Bestands, siehe memory_server._sprache_folgen.
_GEWAEHLT = os.environ.get("MEMORY_LANG", "").strip().lower()
SPRACHE_FEST = _GEWAEHLT in ("de", "en")
SPRACHE = _GEWAEHLT if SPRACHE_FEST else "en"

MIN_TEIL = 5        # kuerzere Bruchstuecke sind Rauschen ("ende", "aus")
# Laengeres kommt nicht ins Woerterbuch. Bis 0.5.0 lag die Grenze bei 12, und
# gerade lange Fachwoerter fehlten als Bausteine: "Schnittstelle",
# "Konfiguration", "Geschwindigkeit" (alle 13 bis 15) wurden in keinem
# Kompositum gefunden (0.5.1 H20). Wo genau die Grenze liegt, traegt wenig: an
# der Messkopie kamen mit 16 169 Verbindungen dazu, mit 20 178, ohne Grenze 180.
# Sie bleibt, weil `kandidaten` mit ihr waechst und ueber 20 fast nur noch
# Komposita und Bezeichner aus Code stehen.
# GRENZE, die bleibt: ein langes bekanntes Wort kann ueber die echte
# Teilgrenze greifen. Mit "ertrag" und "wertschaetzung" im Woerterbuch wird
# "Ertragswertschätzung" zu "ertrag" + "wertschaetzung" statt
# "Ertragswert" + "schätzung", und "Wertschätzung" findet es. Das ist eine
# Mehrdeutigkeit der Zerlegung selbst, keine Frage der Laenge, und bleibt.
MAX_TEIL = 20
# Die Grenze bis 0.5.0. `zerlege` rechnet weiter auch mit ihr, siehe dort.
FEIN_TEIL = 12
MIN_KOMPOSITUM = 11 # darunter lohnt der Zerlegeversuch nicht
_FUGEN = ("", "s", "n", "en", "es", "e")

_S_ENDUNG = set("bdfghklmnrt")
_ST_ENDUNG = set("bdfghklmnt")


# Vor dem Stemmer wird der Umlaut selbst gefaltet (ä -> a), die Umschrift
# ue -> u (memory_server._einheitlich) erst NACH ihm, zu ae/oe siehe `staemme`:
# vorher frass sie das e der Endung - "issues" wurde "issus", "Steuern" wurde "steurn", und Grundform
# und Beugung trafen sich nicht mehr (0.5.1 Nr. 3). Gleich lang wie bis 0.5.0
# bleibt das Wort dabei, die Laengenschwellen des Stemmers greifen also wie
# vorher ("Gebühr" bleibt unter 7 Buchstaben).
_KURZ = (("Ä", "A"), ("ä", "a"), ("Ö", "O"), ("ö", "o"), ("Ü", "U"), ("ü", "u"),
         ("ẞ", "SS"), ("ß", "ss"))
# Fuer die Zerlegung dagegen die LANGE Form: das Woerterbuch fuehrt "flaeche",
# gleich ob der Text "Fläche" oder "Flaeche" schrieb (0.5.1 Nr. 37). Gefaltet
# verschmoelze "Kamera|einstellung" zu "kamerainstellung" und zerfiele nicht mehr.
_LANG = (("Ä", "Ae"), ("ä", "ae"), ("Ö", "Oe"), ("ö", "oe"), ("Ü", "Ue"), ("ü", "ue"),
         ("ẞ", "SS"), ("ß", "ss"))


def _ersetze(text: str, paare) -> str:
    for alt, neu in paare:
        text = text.replace(alt, neu)
    return text


def kanonisch(text: str) -> str:
    """Ein Text in EINER Unicode-Schreibweise: Zerlegtes zusammengesetzt (NFC).

    macOS-Dateinamen und mancher PDF-Text schreiben "ä" als "a" und ein
    Trema-Zeichen (NFD). `_WORT` trennt am Trema, die Ersetzung ä -> a greift
    nicht: aus "Blätter" wurde der Stamm "bla tter", und weder "Blatt" noch die
    zerlegt getippte Frage fand den Eintrag (0.5.1 H22). Gespeichert, gerechnet
    und gefragt wird deshalb zusammengesetzt - auch der Text selbst, denn
    `ncontent` rechnet SQL, und SQL setzt nichts zusammen ("Müesli" faltet es
    zusammengesetzt zu "musli", zerlegt blieb "muesli").

    Nur zusammengesetzt, nichts getauscht: ein Zeichen, das NFC gegen ein
    ANDERES ersetzte, bleibt stehen. Das sind wenige (die spitze Klammer
    U+2329 wuerde zur breiten CJK-Klammer, eine japanische Namensvariante zum
    Einheitszeichen, das Ohm-Zeichen zum Omega), aber dort saehe der Leser
    einen anderen Text. Weder in NFC noch in NFD kommen sie vor, fuer das
    Ziel - beide Schreibweisen suchen gleich - braucht es sie also nicht.
    Auch keine Kompatibilitaetsfaltung (NFKC): "²" ist keine 2.
    """
    if text.isascii() or unicodedata.is_normalized("NFC", text):
        return text
    fest = {z for z in set(text) if unicodedata.normalize("NFC", z) != z}
    if not fest:
        return unicodedata.normalize("NFC", text)
    stuecke = re.split("([" + re.escape("".join(sorted(fest))) + "])", text)
    return "".join(s if i % 2 else unicodedata.normalize("NFC", s)
                   for i, s in enumerate(stuecke))


def lang_geschrieben(text: str) -> str:
    """Umlaute in der Schreibweise der Zerlegung; Gross bleibt gross.

    Setzt zuerst zusammen (`kanonisch`): Zerlegung, Woerterbuch und Kandidaten
    gehen alle hier durch, also rechnet keiner von ihnen mit zerlegtem Text.
    """
    return _ersetze(kanonisch(text), _LANG)


def stem(wort: str) -> str:
    """Reduziert eine Wortform auf ihren Stamm. Nur fuer den Index gedacht,
    das Ergebnis muss kein echtes Wort sein - es muss nur kollidieren."""
    return staemme(wort)[0]


def staemme(wort: str, falte=None) -> list:
    """Alle Staemme, unter denen ein Wort im Index steht; der erste ist `stem`.

    `falte` (memory_server._einheitlich) bringt jeden Stamm in die Schreibweise
    des Index, und zwar NACH dem Stemmer. Deutsch kann ein Wort zwei Staemme
    haben, auf Index- und Frageseite gleich: "ue" im Text ist mal Umschrift
    ("Schluessel", "ueber"), mal Vokal und Endung ("Steuern", "neuen",
    "issues"). Als Umschrift gelesen muss es vor dem Stemmer gefaltet werden -
    die Rechnung bis 0.5.0 -, als Buchstaben erst danach. Beide Lesarten
    stehen im Index. "ae" und "oe" werden dagegen immer vorher gefaltet:
    deutsch sind sie fast nur Umschrift, und als Buchstaben gelesen machte die
    Laenge aus "noetige" ein "not" und aus "naemlich" ein "nam" (Gegenprobe am
    Wortschatz der Messkopie). Ein erster Entwurf ganz ohne die alte
    Lesart verlor in derselben Gegenprobe 228 Paare wie "Zustaende"/"Zustand".
    Mehrere Staemme hat auch ein Wort auf -ig oder -lich und sein Hauptwort
    auf -keit, siehe `_stem_de`.

    Die Vorsilbe "ge" faellt wie bis 0.5.0 erst ab 7 Buchstaben (in der
    Umschrift gezaehlt), "Gesetz" und "Gesetze" treffen sich also weiter nicht
    (0.5.1 Nr. 35, offen): beide Lesarten zu fuehren, mit und ohne Vorsilbe,
    setzte in der Gegenprobe "Geste" mit "gestern", "Gerät" mit "geraten" und
    "Gefahr" mit "gefahrene" gleich - ohne Woerterbuch ist die Vorsilbe nicht
    von einem Wortanfang zu unterscheiden.
    """
    falte = falte or str.lower
    wort = kanonisch(wort)
    if SPRACHE == "en":
        return [falte(stem_en(_ersetze(wort, _KURZ)))]
    w = _ersetze(wort, _KURZ).lower()
    # ae/oe vorher nur, wo `falte` sie ohnehin faltet - sonst waere der
    # Messschalter memory_server.UMSCHRIFT kein einzelnes Stellrad mehr.
    if falte("ae oe") == "a o":
        w = w.replace("ae", "a").replace("oe", "o")
    umschrift = falte(w)
    aus = []
    for w in dict.fromkeys((w, umschrift)):
        # Partizip-Vorsilbe: gesperrt -> sperrt, geflusht -> flusht
        if len(umschrift) > 6 and w.startswith("ge") and w[2] not in "aeiou":
            w = w[2:]
        aus.extend(_stem_de(w))
    return list(dict.fromkeys(falte(s) for s in aus))


# Staemme, hinter denen ein "er" zum Wort gehoert und keine Endung ist. Ohne
# das fiel "sicher" auf "sich", und die Frage danach traf jedes "sich"
# (0.5.1 H23). Bewusst nur dieser eine: eine Liste von Funktionswoertern
# haette Nebenwirkungen - "andere" bliebe "ander" und traefe "Änderung".
_ER_GEHOERT_DAZU = frozenset({"sich"})


def _stem_de(w: str) -> list:
    """Die Staemme EINER Lesart; der erste ist der Stamm von bisher."""
    if len(w) < 4:
        return [w]
    auf_en = False   # die Form kann ein Verb sein, siehe unten bei -ig
    for suf in ("ern", "em", "er", "en", "es", "e"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            auf_en = suf == "en"
            if suf in ("ern", "er") and w in _ER_GEHOERT_DAZU:
                w += "er"   # sichern, sicher -> sicher
            break
    else:
        if w.endswith("s") and len(w) > 4 and w[-2] in _S_ENDUNG:
            w = w[:-1]
    for suf in ("est", "er", "en"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            if not (suf == "er" and w[:-2] in _ER_GEHOERT_DAZU):
                w = w[: -len(suf)]
            break
    else:
        if w.endswith("st") and len(w) > 5 and w[-3] in _ST_ENDUNG:
            w = w[:-2]
    for suf in ("keit", "heit", "lich", "isch", "ung", "end", "ig", "ik"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            if suf in ("ig", "lich"):
                # Der Stamm von bisher ("abhang") und zwei weitere, je einer
                # fuer ein Hauptwort, das "abhängig" und "bestätigen" bis 0.5.0
                # nicht fanden (0.5.1 H23):
                # - das Wort mit -keit ("abhangigkeit"). Darunter steht auch
                #   die "Abhängigkeit" selbst (naechste Abfrage), und sonst
                #   nichts.
                # - das Wort mit seiner Silbe ("bestatig"), der Stamm von
                #   "Bestätigung" und "Veröffentlichung". Den bekommt NUR die
                #   Form auf -en, die ein Verb sein kann. Zuerst bekam ihn
                #   jede, und "billig" fand die "Billigung", "kundig" die
                #   "Kündigung", "fertig" die "Fertigung": der Form nach
                #   Ableitungen, heute andere Woerter (Nachbesserung 1: 22
                #   neue Fehltreffer unter 30 Paaren dagegen, so 3).
                # Nicht umgekehrt dem Hauptwort auch das -ig nehmen, wie
                # Snowball es tut: dann erbte "Abhängigkeit" den "Abhang",
                # "Zuständigkeit" den "Zustand" und "Häufigkeit" den "Haufen",
                # die das Eigenschaftswort schon faelschlich trifft (gemessen
                # 14 Fehltreffer unter 27 Paaren, so keiner).
                # GRENZEN, die bleiben - ohne Wortart ist keine zu heben:
                # "billigen" ist das Verb UND die gebeugte Form von "billig",
                # "den billigen Wein" trifft die "Billigung" also weiter, und
                # mit den gefalteten Umlauten auch "kundigen" die "Kündigung"
                # und "massigen" die "Mäßigung". Auch der eigene keit-Stamm
                # leidet unter der Faltung: "massig" (sperrig) faellt mit
                # "mäßig" zusammen, traegt dessen "massigkeit" und trifft so
                # in jeder Form die "Mäßigkeit". -er und -e zaehlen nicht als
                # Verbform, damit "billiger" und "billige" draussen bleiben;
                # der "Verteidiger" trifft die "Verteidigung" deshalb nicht
                # (an der Messkopie 2 von 201 Paaren), "ich bestätige" die
                # "Bestätigung" auch nicht. Und wo schon das Hauptwort auf
                # -keit ein anderes Wort ist, hilft kein Stamm: "fertig"
                # trifft die "Fertigkeit".
                return [w[: -len(suf)]] + ([w] if auf_en else []) + [w + "keit"]
            if suf == "keit" and w[:-4].endswith(("ig", "lich")):
                # Das Gegenstueck: das Hauptwort steht auch unter sich selbst,
                # dort trifft es sein Eigenschaftswort. Der erste Stamm bleibt.
                return [w[:-4], w]
            w = w[: -len(suf)]
            break
    return [w]


# Englisch: Porter in leicht, gleiches Ziel wie oben - kollidieren, nicht
# richtig sein. "configured", "configuring", "configures", "configuration"
# fallen alle auf "configur"; "studies", "studied", "studying" auf "studi".
_DOPPELT_OK = set("lsz")  # "fall", "miss", "buzz": die Doppelung gehoert zum Stamm
_ABLEITUNG_EN = (
    ("ational", "ate"), ("ization", "ize"), ("fulness", "ful"), ("iveness", "ive"),
    ("ousness", "ous"), ("ation", ""), ("ments", ""), ("ment", ""), ("ness", ""),
    ("ities", ""), ("ity", ""), ("ably", "able"), ("ibly", "ible"), ("ly", ""),
)


def _hat_vokal(w: str) -> bool:
    return any(c in "aeiouy" for c in w)


# Mehrzahl eines Kuerzels: "APIs", "GPUs", "IDs". Die Ausnahme fuer -us/-is
# ("status", "analysis") und die Mindestlaenge hielten sie bis 0.5.0 fest. Nur
# bei grossgeschriebenem Kuerzel - kleingeschrieben waeren "its", "has", "bus"
# dasselbe Muster.
_KUERZEL_MEHRZAHL = re.compile(r"[A-Z]{2,}s")


def _kurz_mit_stummem_e(w: str) -> bool:
    """Ein Rest wie "tun", "nam", "siz": Konsonant, Vokal, Konsonant."""
    return (len(w) == 3 and w[0] not in "aeiou" and w[1] in "aeiouy"
            and w[2] not in "aeiouwxy")


def stem_en(wort: str) -> str:
    """Englischer Stamm fuer den Index, ohne Fremdbibliothek."""
    if _KUERZEL_MEHRZAHL.fullmatch(wort):
        return wort[:-1].lower()
    w = wort.lower()
    if len(w) < 4:
        return w
    # Mehrzahl und 3. Person
    if w.endswith("sses"):
        w = w[:-2]
    elif w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    elif w.endswith(("ches", "shes", "xes", "zzes")):
        # "zzes", nicht "zes": "buzzes" -> "buzz", aber "sizes" -> "size" wie
        # "size" selbst (0.5.1 Nr. 5; bis 0.5.0 "siz" gegen "size").
        w = w[:-2]
    elif w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    # Verlaufsform und Vergangenheit
    for suf in ("ing", "ed"):
        if w.endswith(suf) and len(w) - len(suf) >= 3 and _hat_vokal(w[: -len(suf)]):
            w = w[: -len(suf)]
            if len(w) > 3 and w[-1] == w[-2] and w[-1] not in _DOPPELT_OK | set("aeiou"):
                w = w[:-1]  # stopped -> stop, running -> run
            elif _kurz_mit_stummem_e(w):
                # tuned -> tune, nicht "tun": das stumme e faellt unten erst ab
                # 5 Buchstaben, "tune" behielt es, "tuned" nicht (0.5.1 Nr. 5).
                # Ein kurzer Stamm ohne e verdoppelt im Englischen den
                # Konsonanten ("hopped"), der landet oben - so trennt sich
                # zugleich "noted" von "not" und "hoped" von "hop".
                w += "e"
            break
    # Ableitungen
    for suf, ersatz in _ABLEITUNG_EN:
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            w = w[: -len(suf)] + ersatz
            # "implementation" -> "implement", das Verb selbst aber -> "imple":
            # eine Stufe mehr, damit beide zusammenfallen (0.5.1 Nr. 5).
            if suf == "ation" and w.endswith("ment") and len(w) >= 8:
                w = w[:-4]
            break
    # Endung: stummes e weg, y nach Konsonant zu i (happy/happiness -> happi)
    if w.endswith("e") and len(w) > 4:
        w = w[:-1]
    if w.endswith("y") and len(w) > 3 and w[-2] not in "aeiou":
        w = w[:-1] + "i"
    return w


def stamm_spalte(text: str, falte=str.lower) -> str:
    """Alle Woerter eines Textes gestemmt, ohne Wiederholungen.

    `falte` bringt jeden Stamm in die Schreibweise des Index - NACH dem
    Stemmer (siehe staemme). Der Text kommt mit seiner Gross- und
    Kleinschreibung: der englische Stemmer erkennt Kuerzel daran.
    """
    # Vor der Wortsuche zusammensetzen: `_WORT` trennt am Trema-Zeichen.
    return " ".join(dict.fromkeys(
        s for t in _WORT.findall(kanonisch(text)) for s in staemme(t, falte)))


def zerlege(wort: str, vokabular: set, tiefe: int = 3) -> list:
    """Zerlegt ein Kompositum in bekannte Teile. Leere Liste, wenn es nicht geht."""
    # Teil und Kompositum in derselben Schreibweise: das Woerterbuch fuehrt
    # "flaeche", gleich ob der Text "Fläche" oder "Flaeche" schrieb - sonst
    # zerfiel "Bildschirmflaeche" nicht, solange der Teil nur mit Umlaut im
    # Bestand stand (0.5.1 Nr. 37). Die lange Form, nicht die gefaltete: die
    # Faltung verschmoelze "Kamera|einstellung" zu "kamerainstellung".
    w = lang_geschrieben(wort).lower()
    if len(w) < MIN_KOMPOSITUM or not w.isalpha():
        return []

    def rek(rest, tief, hoechstens):
        # Erst ab der zweiten Ebene darf `rest` als Ganzes ein Treffer sein.
        # Auf der obersten ist `rest` das Wort selbst, und das steht immer im
        # Woerterbuch - `_ableitungen` nimmt den eigenen Wortschatz dazu, bis
        # MAX_TEIL. Bis 2026-09-29 kam deshalb `[wort]` zurueck und wurde als
        # "nicht zerlegbar" verworfen: kein Kompositum mit 11-12 Buchstaben
        # ("Ablaufdatum") wurde je zerlegt (messung/zerlegung_selbsttreffer.py).
        if tief < tiefe and MIN_TEIL <= len(rest) <= hoechstens and rest in vokabular:
            return [rest]
        if tief == 0:
            return None
        # laengstes passendes Praefix zuerst - "fusions|katalysator" statt "fus|..."
        for schnitt in range(min(len(rest) - MIN_TEIL, hoechstens), MIN_TEIL - 1, -1):
            if rest[:schnitt] not in vokabular:
                continue
            for fuge in _FUGEN:
                if fuge and not rest[schnitt:].startswith(fuge):
                    continue
                schwanz = rest[schnitt + len(fuge):]
                if len(schwanz) < MIN_TEIL:
                    continue
                weiter = rek(schwanz, tief - 1, hoechstens)
                if weiter:
                    return [rest[:schnitt]] + weiter
        return None

    # GRENZE, die bleibt: der letzte Teil muss woertlich bekannt sein,
    # "Reaktorkatalysatoren" zerfaellt nicht, solange "Katalysatoren" nirgends
    # allein steht. Eine Regel fuer gebeugte letzte Teile war in 0.5.1 drin und
    # flog in der Schlusspruefung wieder heraus: 18 von 31 Paaren, die getrennt
    # bleiben muessen, trafen sich ("Stütze"/"unterstützen"); ohne Wortart ist
    # ein bekanntes Wort plus Endung zu oft ein anderes (docs/MEASUREMENTS.md).
    teile = rek(w, tiefe, MAX_TEIL) or []
    if teile and max(map(len, teile)) > FEIN_TEIL:
        # Ein langer Teil ist dabei: dann zaehlt AUCH die Zerlegung mit Teilen
        # bis FEIN_TEIL, wie bis 0.5.0. Das laengste bekannte Vorderglied
        # gewinnt - mit langen Woertern im Woerterbuch allein hiesse
        # "Bestätigungstaste" nur noch "bestaetigungs" + "taste" und
        # "Grundschnittstelle" nur noch "grund" + "schnittstelle"; "Bestätigung"
        # und "Stelle" faenden sie nicht mehr (an der Messkopie 56 von 7.768
        # Verbindungen). So geht keine verloren, die langen kommen dazu.
        # Ohne langen Teil ist das Ergebnis ohnehin das von bisher: jedes
        # laengere Vorderglied ist dann gescheitert, die kurzen kommen in
        # derselben Reihenfolge dran - ein zweiter Durchgang faende dasselbe.
        teile = list(dict.fromkeys((rek(w, tiefe, FEIN_TEIL) or []) + teile))
    return teile if len(teile) > 1 else []


def teile_spalte(text: str, vokabular: set) -> str:
    """Alle zerlegbaren Komposita eines Textes als Einzelteile."""
    if SPRACHE == "en":
        return ""  # englische Komposita stehen getrennt, es gibt nichts zu zerlegen
    teile = []
    for w in _WORT.findall(lang_geschrieben(text)):
        teile.extend(zerlege(w, vokabular))
    return " ".join(dict.fromkeys(teile))


# Fuer das Woerterbuch wird AUCH am Unterstrich getrennt, seit 0.5.1 wie bei
# _WORT. `\w` schliesst ihn ein, `binaer_datei` bliebe also ein Wort, scheiterte an
# isalpha() und fiele ganz heraus - obwohl beide Haelften taugliche Bausteine
# sind. Genau daran war das aus fts5vocab gelesene Woerterbuch reicher: der
# FTS5-Tokenisierer trennt am Unterstrich. In einem deutschen Wort steht keiner.
_WORTTEIL = re.compile(r"[^\W_]+", re.UNICODE)


def wortschatz(text: str) -> set:
    """Woerter aus einem Text, die als Kompositumsteil taugen."""
    return {
        w.lower()
        for w in _WORTTEIL.findall(lang_geschrieben(text))
        if MIN_TEIL <= len(w) <= MAX_TEIL and w.isalpha()
    }


def kandidaten(text: str) -> set:
    """Alles, was `zerlege` fuer diesen Text ueberhaupt nachschlagen KANN.

    `zerlege` prueft ausschliesslich Teilzeichenketten des Wortes, das es
    gerade zerlegt (`rest` ist immer ein Suffix, `rest[:schnitt]` dessen
    Praefix), und nimmt nur Teile von MIN_TEIL bis MAX_TEIL Zeichen - laenger
    ist auch kein Wort im Wortschatz. Mehr als diese Menge kann also nie
    gefragt werden.

    Das ist der Hebel, mit dem sich das Woerterbuch gezielt holen laesst statt
    ganz: der Umfang haengt am Text, nicht am Bestand. Bewusst eine etwas zu
    grosse Obermenge - welche Schnitte die Rekursion wirklich erreicht, haengt
    von den Fugen ab, und die hier nachzubilden hiesse, dieselbe Logik zweimal
    zu fuehren. Ein paar Kandidaten zu viel kosten nichts, ein fehlender waere
    eine stille Luecke in der Zerlegung.
    """
    aus = set()
    if SPRACHE == "en":
        return aus  # ohne Zerlegung gibt es nichts nachzuschlagen
    for w in _WORT.findall(lang_geschrieben(text)):
        if len(w) < MIN_KOMPOSITUM or not w.isalpha():
            continue  # kuerzere ruft zerlege gar nicht erst nach
        k = w.lower()
        for i in range(len(k) - MIN_TEIL + 1):
            for j in range(i + MIN_TEIL, min(i + MAX_TEIL, len(k)) + 1):
                aus.add(k[i:j])
    return aus
