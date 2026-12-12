#!/usr/bin/env python3
"""Recompute the figures in Report TRI-2026-01 from readiness-results-public.json.

Usage:  python3 recompute.py [path-to-json]
Needs only the Python standard library.
"""
import json, math, sys, collections, statistics

path = sys.argv[1] if len(sys.argv) > 1 else "readiness-results-public.json"
data = json.load(open(path, encoding="utf-8"))
rows = data["results"]
GROUPS = [("public_4yr", "Public four-year colleges"), ("public_2yr", "Public two-year colleges"),
          ("city_town", "Cities and towns"), ("county", "Counties")]
ok = [r for r in rows if r["status"] == "ok"]

def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

print("Table 3.1  Tested pages with at least one automated failure")
tot_n = tot_k = 0
stats = []
for key, label in GROUPS:
    g = [r for r in ok if r["stratum"] == key]
    k = sum(1 for r in g if r["violations"]); n = len(g); u = 100 - n
    lo, hi = wilson(k, n)
    print(f"  {label:28s} tested {n:3d}  failing {k:3d}  {100*k/n:4.0f}%  95% range {100*lo:.0f}% to {100*hi:.0f}%  bounds {100*k/(n+u):.0f}% to {100*(k+u)/(n+u):.0f}%")
    stats.append((n, k)); tot_n += n; tot_k += k
p = tot_k / tot_n
chi = sum((k - n * p) ** 2 / (n * p) + ((n - k) - n * (1 - p)) ** 2 / (n * (1 - p)) for n, k in stats)
pval = math.erfc(math.sqrt(chi / 2)) + math.sqrt(2 * chi / math.pi) * math.exp(-chi / 2)
print(f"  chi-square {chi:.2f}, 3 df, p = {pval:.3f}")

fail = [r for r in ok if r["violations"]]
counts = [len({v["id"] for v in r["violations"]}) for r in fail]
print(f"\nFailing pages {len(fail)}, passing {len(ok)-len(fail)}; median rules per failing page {statistics.median(counts)}; "
      f"three or more rules {sum(c>=3 for c in counts)}; one or two {sum(c<=2 for c in counts)}; worst {max(counts)}")
print("Failing pages with a serious or critical failure:",
      sum(any(v["impact"] in ("serious", "critical") for v in r["violations"]) for r in fail))
rules = collections.Counter(v["id"] for r in fail for v in {x["id"]: x for x in r["violations"]}.values())
print("Distinct rules that failed:", len(rules))
top = [k for k, _ in rules.most_common(10)]
print("\nFigure 3.1  Share of tested pages failing each of the ten most common rules (4yr, 2yr, city/town, county)")
for k in top:
    sh = []
    for key, _ in GROUPS:
        g = [r for r in ok if r["stratum"] == key]
        sh.append(100 * sum(any(v["id"] == k for v in r["violations"]) for r in g) / len(g))
    print(f"  {k:30s}", "  ".join(f"{x:5.1f}%" for x in sh))
for n in (3, 5):
    s = set(top[:n]); print(f"Failing pages that failed only on the first {n} of these rules:", sum(all(v['id'] in s for v in r['violations']) for r in fail))

print("\nTable 3.3  Reach")
for g in data["reach"]:
    print("  ", g["stratum"], {k: g[k] for k in ("sampled", "scanned", "unreachable", "http_error", "robots_disallowed")}, g["unreachable_by_cause"])

print("\nSection 3.4  Content signals")
print("  declare a language:", sum(bool(r["has_lang"]) for r in ok), "of", len(ok))
loc = [r for r in ok if r["stratum"] in ("city_town", "county")]
print("  no top-level heading:", sum(r["h1_count"] == 0 for r in ok), "| cities and counties:", sum(r["h1_count"] == 0 for r in loc), "of", len(loc))
print("  skip heading levels:", sum((r["heading_skips"] or 0) > 0 for r in ok))
print("  vague links:", sum((r["vague_links"] or 0) > 0 for r in ok))
g = [r["reading_grade"] for r in ok if r["reading_grade"] is not None]
print(f"  reading grade: median {statistics.median(g):.1f}, {sum(x > 12 for x in g)} of {len(g)} above grade 12")

print("\nSection 3.5  Items for human review")
inc = collections.Counter(i["id"] for r in ok for i in {x["id"]: x for x in r["incomplete"]}.values())
print("  pages with at least one item:", sum(bool(r["incomplete"]) for r in ok),
      "| color-contrast:", inc["color-contrast"], "| video-caption:", inc["video-caption"],
      "| nothing to fail and nothing to review:", sum((not r["incomplete"]) and (not r["violations"]) for r in ok))

print("\nSample")
print("  states and territories:", len({r["state"] for r in rows}),
      "| loaded only after a retry:", sum(1 for r in ok if r.get("attempts") and r["attempts"][0]["outcome"] != "loaded"),
      "| scan dates (UTC):", dict(collections.Counter(r["scanned_on"] for r in rows)))
