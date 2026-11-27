# saas-check

Probes the SaaS services you depend on from your own network, so you find out about an outage before your users do. Each target needs an expected HTTP status, can require text in the page, a time limit, or a Statuspage-style JSON status (indicator must be `none`). Exit code is 1 if any check fails; `--json` gives machine output. Python 3 standard library only.

**Problem (Reddit):** [After the M365 and Dropbox outages, what do your own SaaS checks test?](https://www.reddit.com/r/sysadmin/comments/1y679re/) (r/sysadmin): the ask was "find out before the users do". Provider status pages can lag, so this tests the real login or API page from your side.

## Use
```
python3 saas_check.py example.json
python3 saas_check.py example.json --json
```
Edit `example.json` first (the last entry is a placeholder). Run from cron and alert on a non-zero exit. A signed-in or API check needs its own endpoint; this tool sends no credentials.

## Test
`python3 -m unittest -v`
