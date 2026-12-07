"""Tests: Monats-Videos brauchen Einzelvideo-Satz, eigenen Hintergrund, Tür höchstens 1×."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import qa_check  # noqa: E402


def section(vid, hg, scene, standalone=True, bg=True):
    p = (qa_check.VID_STANDALONE + " " if standalone else "") + scene + " "
    if bg:
        p += f"In the background: {hg}. "
    p += ("No people, no text, no logos. Slow-life atmosphere, 8 seconds, vertical 9:16, "
          "1080x1920 resolution (Full HD). Ambient sound only: soft rain, no music, no voices. "
          + qa_check.VID_FORMULA)
    return (f"### {vid} · Video · Fokus A\n1. **Licht/Tageszeit:** Morgen {vid}\n2. **Requisit:** Tasse {vid}\n"
            f"3. **Stoff-Farbe:** Leinen {vid}\n4. **Kamera/Bewegung:** statisch\n- **Ort/Szene:** Ort {vid}\n"
            f"- **Hintergrund:** {hg}\n- **Motiv:** Motiv\n- **Geräusch:** Regen\n- **Dateiname:** {vid}\n"
            f"```\n{p}\n```\n\n")


def run(text):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "videos-2099-01.md"
        f.write_text("# Monats-Videos 2099-01\n\n## Agent 6 · Monats-Prompts\n\n" + text, encoding="utf-8")
        p = subprocess.run([sys.executable, str(ROOT / "scripts" / "qa_check.py"), str(f), "--month"],
                           capture_output=True, text=True)
        return p.stdout


SCENE = "A quiet kitchen table on a winter morning with a stoneware cup and gentle steam rising slowly."


class MonatVideo(unittest.TestCase):
    def test_ok(self):
        out = run(section("2099-01-V01", "white tiled wall", SCENE) + section("2099-01-V02", "green bookshelf", SCENE))
        self.assertNotIn("Einzelvideo-Satz", out)
        self.assertNotIn("Hintergrund doppelt", out)

    def test_ohne_einzelvideo_satz(self):
        self.assertIn("Einzelvideo-Satz", run(section("2099-01-V01", "white wall", SCENE, standalone=False)))

    def test_ohne_hintergrund_satz(self):
        self.assertIn("In the background", run(section("2099-01-V01", "white wall", SCENE, bg=False)))

    def test_hintergrund_doppelt(self):
        out = run(section("2099-01-V01", "white wall", SCENE) + section("2099-01-V02", "White wall", SCENE))
        self.assertIn("Hintergrund doppelt", out)

    def test_tuer_zweimal(self):
        out = run(section("2099-01-V01", "a wooden door", SCENE) + section("2099-01-V02", "glass front door", SCENE))
        self.assertIn("Tür/Flur in 2 Videos", out)


if __name__ == "__main__":
    unittest.main()
