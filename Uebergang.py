# Uebergang.py - Stufe 4: das Interface zu den herkoemmlichen OS
#
# Der Uebergang laeuft INNERHALB eines bestehenden OS (Linux, macOS,
# Windows) - nur Standardbibliothek, kein Root, kein Neustart. Das
# bestehende OS lebt daneben, nie angeruehrt.
#
# Was er tut:
#   1. Er borgt die Farbsprache vom Nachbar-Klon (WELT_PFAD in config.py)
#      und atmet sie ein paar Schritte.
#   2. Er zeigt die Huellen im Terminal (ANSI) - die KlangHarmonie wird
#      nachvollziehbar ausgedrueckt, was die Huelle betrifft.
#   3. Er erzeugt den Klang (WAV) - auf den gemeinsamen Boden, wenn einer
#      gegeben ist (z.B. der eingehaengte USB-Stick).
#   4. Er liest den Himmel der Schalen vom gemeinsamen Boden (Schicht 10)
#      - Lesen ist Sinnen, gateless; Schreiben bleibt durchs Gate der Welt.
#
# So atmen zwei Welten - eine vom Stick gebootet, eine im heimischen OS -
# am selben Boden und sehen denselben Himmel. Der erste gemeinsame Lauf
# ist der Test: Sippe bestaetigt Sippe.
import importlib.util
import os
import sys

# ============================================================
#  WEG ZUR WELT - die Farbsprache wird geborgt, nie kopiert
#  Die Bodenschicht und die Welt tragen beide eine config.py.
#  Der Boden liest seine unter eigenem Namen, damit die Welt
#  die ihre unangeruehrt atmet.
# ============================================================

_HIER = os.path.dirname(os.path.abspath(__file__))


def _boden_config():
    spec = importlib.util.spec_from_file_location(
        "abraxos_boden_config", os.path.join(_HIER, "config.py"))
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


_BODEN = _boden_config()


def _welt_ort():
    orte = [os.path.abspath(os.path.join(_HIER, p)) for p in _BODEN.WELT_PFAD]
    for ort in orte:
        if os.path.exists(os.path.join(ort, "engine.py")):
            return ort
    raise RuntimeError(
        "die Farbsprache fehlt - Colorverse neben den Boden legen "
        "(WELT_PFAD in config.py)")


_WELT = _welt_ort()
if _WELT not in sys.path:
    sys.path.insert(0, _WELT)


# ============================================================
#  DER HIMMEL VOM GEMEINSAMEN BODEN (Sinnen, gateless)
# ============================================================

def himmel_vom_boden(boden=None):
    """Liest huellen_archiv.jsonl vom gemeinsamen Boden - dem eingehaengten
    Stick, einem Netzlaufwerk oder dem Welt-Verzeichnis. Unlesbare Zeilen
    verwehen. Wo mehrere Welten denselben Boden teilen, teilen sie den
    selben Himmel."""
    if boden:
        datei = os.path.join(os.path.abspath(boden), _BODEN.USB_HIMMEL_DATEI)
    else:
        datei = os.path.join(_WELT, _BODEN.USB_HIMMEL_DATEI)
    if not os.path.exists(datei):
        return [], datei

    import json
    eintraege = []
    try:
        with open(datei, "r", encoding="utf-8") as f:
            for zeile in f:
                try:
                    eintraege.append(json.loads(zeile))
                except ValueError:
                    continue              # verweht
    except OSError:
        return [], datei
    return eintraege, datei


def himmel_zeigen(boden=None):
    eintraege, datei = himmel_vom_boden(boden)
    konsens = 2
    try:
        from config import ARCHIV_KONSENS as konsens
    except Exception:
        pass
    bestaetigt = sum(1 for e in eintraege if e.get("stimmen", 0) >= konsens)
    print(f"[UEBERGANG] Himmel vom Boden {datei}: "
          f"{len(eintraege)} Urspruenge, {bestaetigt} funktional bestaetigt")
    for e in eintraege:
        g = e.get("genesis", {})
        gesch = e.get("geschichte", {})
        marke = "BESTAETIGT" if e.get("stimmen", 0) >= konsens \
            else f"stimmen {e.get('stimmen', 0)}"
        print(f"  {e.get('id', '?')[:8]}  hue {g.get('hue', 0):5.1f}  "
              f"Fraktal {g.get('fraktal')}  Stufe {gesch.get('stufe')}  "
              f"Braeuche {gesch.get('braeuche')}  [{marke}]")
    return eintraege


# ============================================================
#  DIE HUELLEN IM TERMINAL - KlangHarmonie nachvollziehbar
# ============================================================

def huelle_zeigen(engine):
    """Eine Farbe je Schale - die Ummantelung, wie sie an den Fraktalen
    entstanden ist. Dazu Reife, Braeuche und der Blick in den Himmel."""
    from Terminal import _rgb, _block

    schalen = []
    for c in engine.cluster:
        h = getattr(c, "huelle", None)
        g = getattr(h, "genesis", None) if h else None
        if not g:
            continue
        schalen.append((c, h, g))

    print(f"[UEBERGANG] {len(schalen)} Schalen tragen ihre Farbe ins Terminal:")
    for c, h, g in schalen[:24]:          # 24 Zeilen - der Rest atmet gleich
        r, gr, b = _rgb(g.get("hue", 0), 0.85, 0.75)
        tiefe = "".join(_block(r, gr, b) for _ in range(g.get("fraktal", 1)))
        braeuche = getattr(h, "braeuche", 0)
        stufe = getattr(h, "stufe", 0)
        name = h._name() if h is not None and hasattr(h, "_name") else "?"
        print(f"  {tiefe}  {name}  hue {g.get('hue', 0):5.1f}  "
              f"Fraktal {g.get('fraktal')}  Stufe {stufe}  Braeuche {braeuche}")
    if len(schalen) > 24:
        print(f"  ... und {len(schalen) - 24} weitere Schalen atmen im Hintergrund")
    return schalen


# ============================================================
#  GEMEINSAM ATMEN - der erste Lauf als Test
# ============================================================

def atme(schritte=60, boden=None):
    from engine import Engine
    from saturings import build_world
    from Klang import erzeuge as klang_erzeuge

    e = Engine()
    build_world(e)
    print(f"[UEBERGANG] Die Welt atmet {_WELT} - {schritte} Schritte")
    for _ in range(schritte):
        e.step()

    uni = e.universe
    print(f"[UEBERGANG] Zustand: modus={uni.modus} harm={uni.harmonie:.2f} "
          f"drift={uni.drift:.2f}")
    huelle_zeigen(e)

    ziel = os.path.join(os.path.abspath(boden), _BODEN.USB_KLANG_DATEI) \
        if boden else _BODEN.USB_KLANG_DATEI
    klang_erzeuge(e, datei=ziel)
    print(f"[UEBERGANG] KlangHarmonie: {os.path.abspath(ziel)}")

    himmel_zeigen(boden)
    print("[UEBERGANG] Der Uebergang atmet - das bestehende OS blieb unberuehrt.")
    return e


if __name__ == "__main__":
    try:
        boden = None
        schritte = 60
        argv = sys.argv[1:]
        for i, arg in enumerate(argv):
            if arg == "--boden" and i + 1 < len(argv):
                boden = argv[i + 1]
            elif arg == "--schritte" and i + 1 < len(argv):
                schritte = max(1, int(argv[i + 1]))
        if "--himmel" in argv:
            himmel_zeigen(boden)
        else:
            atme(schritte=schritte, boden=boden)
    except RuntimeError as weh:
        print(f"[UEBERGANG] Verweigert: {weh}")
        sys.exit(1)
