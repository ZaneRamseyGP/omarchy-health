# System Health

An on-demand Omarchy bar widget. Click the heart to sample root space, memory usage, Linux memory pressure, CPU temperature, throttling, battery capacity and failed services. The popup refreshes every ten seconds while open and keeps the last 24 memory readings in the widget. Closing it stops sampling. The icon reflects the last sample.

Install with `omarchy plugin add https://github.com/ZaneRamseyGP/omarchy-health.git --enable --section right`. The plugin uses Python 3 and systemctl. No elevated access is required.

A dash means the reading is unavailable. Missing disk readings leave the low-space warning off. The chart skips missing memory samples.

| Reading | Meaning |
| --- | --- |
| Root space free | Space available on `/`. The icon warns below 10 GiB. |
| Memory used | Percentage calculated from `MemAvailable` and `MemTotal` in `/proc/meminfo`. |
| Memory stalls | Linux PSI “some” average over ten seconds. |
| CPU temperature | Highest reading among supported CPU sensors. |
| Peak core throttle count | Highest per-core count since boot. It includes past events. |
| Battery health | Lowest available full-to-design capacity ratio. |
| Failed services | Counts from the system and user instances of systemd. |

Run `python3 -m unittest` in the checkout to test the sampler and translation catalogs.
