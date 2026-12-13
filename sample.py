#!/usr/bin/python3
import json
import shutil
import subprocess
from pathlib import Path


def value(path, cast=float):
  try:
    return cast(path.read_text().strip())
  except (OSError, ValueError):
    return None


def battery_health(device):
  for unit in ("energy", "charge"):
    full = value(device / (unit + "_full"))
    design = value(device / (unit + "_full_design"))
    if full and design and design > 0:
      return round(100 * full / design)
  return None


def failed(scope):
  try:
    output = subprocess.check_output(["systemctl", scope, "list-units", "--failed",
      "--type=service", "--no-legend", "--plain", "--no-pager"], timeout=1, stderr=subprocess.DEVNULL)
    return len(output.splitlines())
  except (OSError, subprocess.SubprocessError):
    return None


def memory_used():
  lines = (value(Path("/proc/meminfo"), str) or "").splitlines()
  mem = {}
  for line in lines:
    parts = line.split()
    if len(parts) >= 2 and parts[0] in ("MemTotal:", "MemAvailable:") and parts[1].isdecimal():
      mem[parts[0]] = int(parts[1])
  total = mem.get("MemTotal:", 0)
  available = mem.get("MemAvailable:")
  if total and available is not None and available <= total:
    return round(100 * (1 - available / total))
  return None


def memory_pressure():
  lines = (value(Path("/proc/pressure/memory"), str) or "").splitlines()
  for line in lines:
    if line.startswith("some "):
      fields = dict(field.split("=", 1) for field in line.split() if "=" in field)
      try:
        pressure = float(fields["avg10"])
        return pressure if 0 <= pressure <= 100 else None
      except (KeyError, ValueError):
        return None
  return None


def sample():
  hwmon = Path("/sys/class/hwmon")
  temps = [value(path) for chip in hwmon.glob("hwmon*")
           if value(chip / "name", str) in ("coretemp", "k10temp", "zenpower", "cpu_thermal")
           for path in chip.glob("temp*_input")]
  peak = max((temp for temp in temps if temp is not None), default=None)
  batteries = [battery_health(p) for p in Path("/sys/class/power_supply").glob("*")
               if value(p / "type", str) == "Battery"]
  counts = [value(p, int) for p in Path("/sys/devices/system/cpu").glob("cpu*/thermal_throttle/core_throttle_count")]
  try:
    free = round(shutil.disk_usage("/").free / 2**30, 2)
  except OSError:
    free = None
  return dict(free=free, memory=memory_used(), pressure=memory_pressure(),
    temp=round(peak / 1000) if peak is not None else None,
    throttle=max((n for n in counts if n is not None), default=None),
    battery=min((n for n in batteries if n is not None), default=None),
    system=failed("--system"), user=failed("--user"))


if __name__ == "__main__":
  print(json.dumps(sample()))
