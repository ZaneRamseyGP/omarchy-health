import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from sample import battery_health, sample


class HealthTests(unittest.TestCase):
  @patch("sample.failed", return_value=0)
  @patch("sample.shutil.disk_usage", side_effect=OSError)
  def test_partial_sample(self, disk, services):
    with TemporaryDirectory() as folder, patch("sample.Path", side_effect=lambda p: Path(folder) / p.lstrip("/")):
      proc = Path(folder) / "proc"
      (proc / "pressure").mkdir(parents=True)
      (proc / "pressure/memory").write_text("full avg10=1.20\nsome avg10=4.75\n")
      readings = sample()
      self.assertIsNone(readings["free"])
      self.assertIsNone(readings["memory"])
      self.assertEqual(readings["pressure"], 4.75)
      self.assertEqual(readings["system"], 0)
      (proc / "meminfo").write_text("MemTotal: 400 kB\nMemAvailable: 100 kB\n")
      (proc / "pressure/memory").write_text("some avg10=\n")
      readings = sample()
      self.assertIsNone(readings["pressure"])
      self.assertEqual(readings["memory"], 75)

  def test_battery(self):
    with TemporaryDirectory() as folder:
      device = Path(folder)
      self.assertIsNone(battery_health(device))
      (device / "energy_full").write_text("75")
      (device / "energy_full_design").write_text("0")
      self.assertIsNone(battery_health(device))
      (device / "charge_full_design").write_text("200")
      (device / "charge_full").write_text("170")
      self.assertEqual(battery_health(device), 85)

  def test_catalogs(self):
    keys = json.loads(Path("i18n/en.json").read_text()).keys()
    for catalog in Path("i18n").glob("*.json"):
      self.assertEqual(json.loads(catalog.read_text()).keys(), keys)
