# System Health

An on-demand Omarchy bar widget. Click the heart to sample root space, memory usage, Linux memory pressure, CPU temperature, throttling, battery capacity and failed services. The popup refreshes every ten seconds while open and keeps the last 24 memory readings in the widget. Closing it stops sampling. The icon reflects the last sample.

Install with `omarchy plugin add https://github.com/ZaneRamseyGP/omarchy-health.git --enable --section right`. The plugin uses Python 3 and systemctl. No elevated access is required.

A dash means the system lacks a readable sensor or service. Temperature is the highest supported CPU sensor. The throttle count is the highest per-core count since boot, not a current alert. Battery health is the lowest available full-to-design capacity ratio. Memory pressure is the ten-second PSI “some” average. The low-space warning appears below 10 GiB free on the root filesystem.
