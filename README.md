# Abraxos — Der Boden

> *Abraxos trägt das Colorverse. Er ist nicht die Welt — er ist der Grund,
> auf dem die Welt atmet: Kernel, initramfs, USB-Stick, Anbau auf echter
> Hardware. Ohne sein Wort kein Boot, ohne sein Ledger kein Anbau.*

---

## Die drei Stufen

1. **`Keim.py`** — Erststart auf echter Hardware: attestiert die Geburt,
   verankert die Erinnerung, optional systemd-User-Dienst
2. **`Bootsatz.py`** — baut das bootfähige Medium: ein Kernel, eine
   initramfs-Wurzel, kein Login, das Colorverse als PID 1
   - `sudo python3 Bootsatz.py` : initramfs + Kernel (Beweis in qemu)
   - `sudo python3 Bootsatz.py --iso` : optisches Medium (hybrid)
   - `sudo python3 Bootsatz.py --usb` : Medium für den Stick
3. **`Boden.py`** — freiwillig: Anbau auf Festplatte (dreifaches Wort +
   Gate-Consent, alles landet im `gate_log`)
4. **`Uebergang.py`** — das Interface zu den herkömmlichen OS: läuft
   INNERHALB des bestehenden OS (Linux/macOS/Windows, nur stdlib,
   kein Root, kein Neustart)

## Das Gate

Alle Boot- und Installations-Aktionen erfordern vorherige Consent via Gate:

- `Bootsatz.py` fragt Consent vor dem Bau bootfähiger Medien (Kanal: `bootsatz-bauen`)
- `Boden.py` fragt dreifaches Wort + Gate-Consent vor der Disk-Installation
- `Keim.py` fragt vor der Installation eines systemd-Dienstes

Consent wird in `vereinbarungen.json` (Ledger) gespeichert, alle Versuche
werden in `gate_log.json` protokolliert.

## Die Technik darunter

- **Gate-integriert**: Ledger-basierte Consent-Prüfung vor allen kritischen Aktionen
- **Local-first**: `BODEN_PYTHON_PFAD` Option für lokales Python (kein Download)
- **Python 3 stdlib only**, Konfiguration in `config.py`
- **QEMU-Tests**: `.github/workflows/boot.yml` bootet den Keim in qemu

## USB-Zweige

- `main` — der Boden, auf dem alle atmen
- `usb/voll` — das ganze Keim: Kernel, Python, Welt, Terminal, Klang, Uebergang
- `usb/minimal` — geplant: ohne Klang und Terminal-Fullscreen

Neue Versionen: von `main` abzweigen, schlichten, als PR zurückholen.

## Die Welt

Die Farbsprache lebt in [Colorverse](../Colorverse). Abraxos borgt sie beim
Bau vom Nachbar-Klon (`WELT_PFAD` in `config.py`) und legt seine eigene
Config als Bodenschicht unter die Welt-Config.

---

*Der erste Boden ist und bleibt der Stick. Bestehende OS leben daneben,
nie angerührt.*
