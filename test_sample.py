import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from sample import battery_health


class HealthTests(unittest.TestCase):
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
