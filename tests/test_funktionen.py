import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import mock_open, patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config
import Bootsatz

try:
    import Keim
except ImportError:
    Keim = None

try:
    import Boden
except ImportError:
    Boden = None

try:
    import Uebergang
except RuntimeError:
    Uebergang = None


class ConfigTests(unittest.TestCase):
    def test_abraxos_einstellungen(self):
        self.assertEqual(config.BODEN_DATEISYSTEM, "ext4")
        self.assertEqual(config.BOOT_TIMEOUT, 5)
        self.assertIsNone(config.BODEN_PARTUUID)

    @unittest.skipUnless(hasattr(config, "WORLD_SIZE"), "Colorverse nicht vorhanden")
    def test_welt_config_wird_geladen(self):
        self.assertEqual(config.WORLD_SIZE, 1000)
        self.assertEqual(config.ZUSTIMMUNG_DAUER, 500)


@unittest.skipIf(Keim is None, "Colorverse nicht vorhanden")
class KeimTests(unittest.TestCase):
    def test_dienst_weg(self):
        with patch("Keim.os.path.expanduser", return_value="/home/test"):
            self.assertEqual(
                Keim.dienst_weg(),
                "/home/test/.config/systemd/user/farb-os.service",
            )

    def test_dienst_schreiben(self):
        with tempfile.TemporaryDirectory() as tmp:
            ziel = os.path.join(tmp, "farb-os.service")
            with patch("Keim.dienst_weg", return_value=ziel):
                ort = Keim.dienst_schreiben()
            self.assertEqual(ort, ziel)
            inhalt = Path(ziel).read_text(encoding="utf-8")
            self.assertIn("[Service]", inhalt)
            self.assertIn("farb_os.py", inhalt)

    def test_keimen_ohne_dienst(self):
        wort = {"geburt": True, "individualitaet": 0.5}
        with (
            patch("Keim.wache", return_value=wort),
            patch("Keim.dienst_schreiben") as schreiben,
        ):
            self.assertEqual(Keim.keimen(mit_dienst=False), wort)
            schreiben.assert_not_called()


class BootsatzTests(unittest.TestCase):
    def test_mb(self):
        self.assertEqual(Bootsatz._mb(1048576), "1.0 MB")

    def test_grund(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "a.bin").write_bytes(b"1234")
            Path(tmp, "b.bin").write_bytes(b"12")
            self.assertEqual(Bootsatz._grund(tmp), 6)

    def test_lauf(self):
        ergebnis = Bootsatz._lauf(["python3", "-c", "print('ok')"])
        self.assertEqual(ergebnis.strip(), "ok")

    def test_lauf_fehler(self):
        with self.assertRaises(RuntimeError):
            Bootsatz._lauf(["python3", "-c", "raise SystemExit(1)"])

    def test_brauche(self):
        with patch("Bootsatz.shutil.which", return_value="/usr/bin/test"):
            Bootsatz._brauche("test", "fehlt")
        with patch("Bootsatz.shutil.which", return_value=None):
            with self.assertRaises(RuntimeError):
                Bootsatz._brauche("test", "fehlt")

    def test_grub_boden(self):
        with patch("Bootsatz.BODEN_PARTUUID", None):
            self.assertEqual(Bootsatz.grub_boden(), "")
        with patch("Bootsatz.BODEN_PARTUUID", "1234-ABCD"):
            self.assertEqual(Bootsatz.grub_boden(), " boden=PARTUUID=1234-ABCD")

    def test_welt_ort(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "farb_os.py").write_text("", encoding="utf-8")
            with patch("Bootsatz.WELT_PFAD", [tmp]):
                self.assertEqual(Bootsatz._welt_ort(), tmp)

    def test_welt_ort_fehlt(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("Bootsatz.WELT_PFAD", [tmp]):
                with self.assertRaises(RuntimeError):
                    Bootsatz._welt_ort()


@unittest.skipIf(Boden is None, "Colorverse nicht vorhanden")
class BodenTests(unittest.TestCase):
    def test_lauf(self):
        ergebnis = Boden._lauf(["python3", "-c", "print('ok')"])
        self.assertEqual(ergebnis.strip(), "ok")

    def test_erste_partition(self):
        with patch("Boden.os.path.exists", side_effect=lambda p: p == "/dev/sda1"):
            self.assertEqual(Boden._erste_partition("/dev/sda"), "/dev/sda1")
        with patch("Boden.os.path.exists", return_value=False):
            with self.assertRaises(RuntimeError):
                Boden._erste_partition("/dev/sda")

    def test_grosse(self):
        with patch("builtins.open", mock_open(read_data="2048")):
            self.assertEqual(Boden._grosse("/dev/sda"), 2048 * 512)

    def test_platte_von(self):
        with (
            patch("Boden.os.path.exists", side_effect=lambda p: p == "/dev/sda"),
            patch("Boden.os.path.isdir", side_effect=lambda p: p == "/sys/block/sda"),
        ):
            self.assertEqual(Boden._platte_von("/dev/sda2"), "/dev/sda")


@unittest.skipIf(Uebergang is None, "Colorverse nicht vorhanden")
class UebergangTests(unittest.TestCase):
    def test_welt_ort(self):
        self.assertTrue(os.path.isfile(os.path.join(Uebergang._WELT, "engine.py")))

    def test_himmel_vom_boden(self):
        with tempfile.TemporaryDirectory() as tmp:
            datei = Path(tmp, "huellen_archiv.jsonl")
            datei.write_text(
                '{"id":"abc","stimmen":2}\ninvalid\n{"id":"def","stimmen":1}\n',
                encoding="utf-8",
            )
            eintraege, pfad = Uebergang.himmel_vom_boden(tmp)
            self.assertEqual(pfad, str(datei))
            self.assertEqual(len(eintraege), 2)
            self.assertEqual(eintraege[0]["id"], "abc")

    def test_himmel_vom_boden_fehlt(self):
        with tempfile.TemporaryDirectory() as tmp:
            eintraege, pfad = Uebergang.himmel_vom_boden(tmp)
            self.assertEqual(eintraege, [])
            self.assertTrue(pfad.endswith("huellen_archiv.jsonl"))

    def test_himmel_zeigen(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "huellen_archiv.jsonl").write_text(
                '{"id":"abc","stimmen":2,"genesis":{},"geschichte":{}}\n',
                encoding="utf-8",
            )
            with patch("builtins.print") as druck:
                eintraege = Uebergang.himmel_zeigen(tmp)
            self.assertEqual(len(eintraege), 1)
            druck.assert_called()

    def test_huelle_zeigen(self):
        huelle = SimpleNamespace(
            genesis={"hue": 120.0, "fraktal": 2},
            braeuche=1,
            stufe=3,
            _name=lambda: "Cluster 001",
        )
        engine = SimpleNamespace(cluster=[SimpleNamespace(huelle=huelle)])
        terminal = SimpleNamespace(
            _rgb=lambda *args: (1, 2, 3),
            _block=lambda *args: "X",
        )
        with patch.dict(sys.modules, {"Terminal": terminal}), patch("builtins.print"):
            schalen = Uebergang.huelle_zeigen(engine)
        self.assertEqual(len(schalen), 1)


if __name__ == "__main__":
    unittest.main()
