#!/usr/bin/env python3
"""saas-check: probe the SaaS services you depend on, from your own network.

Checks each target in a JSON config: an HTTP request that must return an expected
status, optionally contain expected text, and answer within a time limit. Statuspage
style endpoints (".../api/v2/status.json") are understood: indicator must be "none".
Run it from cron or a scheduler and use the exit code or --json to alert.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request


def check(t, opener=urllib.request.urlopen):
    name = t.get("name") or t["url"]
    res = {"name": name, "url": t["url"], "ok": False, "status": None, "ms": None, "problem": ""}
    req = urllib.request.Request(t["url"], headers={"User-Agent": "saas-check/1.0"})
    start = time.time()
    try:
        with opener(req, timeout=t.get("timeout", 10)) as r:
            body = r.read(200000).decode("utf-8", errors="replace")
            res["status"] = r.status
    except urllib.error.HTTPError as e:
        res["status"] = e.code
        body = ""
    except Exception as e:  # DNS failure, timeout, TLS error
        res["ms"] = int((time.time() - start) * 1000)
        res["problem"] = "%s: %s" % (type(e).__name__, e)
        return res
    res["ms"] = int((time.time() - start) * 1000)
    problems = []
    if res["status"] != t.get("expect_status", 200):
        problems.append("status %s, expected %s" % (res["status"], t.get("expect_status", 200)))
    if t.get("expect_text") and t["expect_text"] not in body:
        problems.append("text not found: %r" % t["expect_text"])
    if t.get("statuspage"):
        try:
            ind = json.loads(body)["status"]["indicator"]
            if ind != "none":
                problems.append("statuspage indicator is %r" % ind)
        except (ValueError, KeyError, TypeError):
            problems.append("could not read statuspage JSON")
    if t.get("max_ms") and res["ms"] > t["max_ms"]:
        problems.append("slow: %d ms > %d ms" % (res["ms"], t["max_ms"]))
    res["problem"] = "; ".join(problems)
    res["ok"] = not problems
    return res


def main(argv=None, opener=urllib.request.urlopen):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("config", help="JSON file: a list of targets")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    with open(a.config) as f:
        targets = json.load(f)
    results = [check(t, opener) for t in targets]
    if a.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print("%-4s %-28s %s %s" % ("OK" if r["ok"] else "FAIL", r["name"], ("%sms" % r["ms"]) if r["ms"] is not None else "-", r["problem"]))
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
