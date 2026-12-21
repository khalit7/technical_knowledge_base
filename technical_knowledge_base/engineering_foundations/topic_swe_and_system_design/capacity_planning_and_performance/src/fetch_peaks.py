"""Real peak factors: hourly Wikipedia pageviews (Wikimedia REST API, no key needed).
Writes inputs/wiki_hourly.json: per project, the hourly user pageviews for September 2026 (UTC),
and the peak-hour / mean-hour ratio computed day by day and over the month."""
import json, statistics, urllib.request
UA = {"User-Agent": "KB-capacity-page/1.0 (knowledge base research)"}
out = {"source": "https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/{project}/all-access/user/hourly/2026090100/2026093023",
       "fetched": "2026-10-04", "projects": {}}
# --recompute: recompute the statistics from the views already in inputs/wiki_hourly.json (fetched 2026-10-04) without
# fetching. Used on 2026-12-21 when the daily median was corrected: a refetch that day returned different counts
# (Wikimedia had reclassified some traffic since), so the page keeps the October data.
import sys
RECOMPUTE = "--recompute" in sys.argv
old = json.load(open("inputs/wiki_hourly.json")) if RECOMPUTE else None
if RECOMPUTE:
    out["fetched"] = old["fetched"]
for p in ["en.wikipedia", "de.wikipedia", "ja.wikipedia"]:
    if RECOMPUTE:
        v, ts = old["projects"][p]["views"], [old["projects"][p]["first"], old["projects"][p]["last"]]
    else:
        u = "https://wikimedia.org/api/rest_v1/metrics/pageviews/aggregate/%s/all-access/user/hourly/2026090100/2026093023" % p
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA)))
        v = [it["views"] for it in d["items"]]
        ts = [it["timestamp"] for it in d["items"]]
    days = [v[i:i + 24] for i in range(0, len(v) - len(v) % 24, 24)]
    daily = [max(x) / (sum(x) / 24) for x in days]
    mean = sum(v) / len(v)
    # average day shape (UTC hour of day): mean of each hour over the month / overall mean
    shape = [sum(v[h::24]) / len(v[h::24]) / mean for h in range(24)]
    out["projects"][p] = {"hours": len(v), "first": ts[0], "last": ts[-1], "views": v,
                          "peak_over_mean_month": round(max(v) / mean, 3),
                          "peak_over_mean_daily_median": round(statistics.median(daily), 3),   # the true median (mean of the two middle days of 30)
                          "peak_over_mean_daily_max": round(max(daily), 3),
                          "trough_over_mean_shape": round(min(shape), 3),
                          "peak_over_mean_shape": round(max(shape), 3),
                          "shape_utc": [round(x, 4) for x in shape]}
    print(p, len(v), out["projects"][p]["peak_over_mean_month"], out["projects"][p]["peak_over_mean_daily_median"], out["projects"][p]["peak_over_mean_shape"], out["projects"][p]["trough_over_mean_shape"])
json.dump(out, open("inputs/wiki_hourly.json", "w"))
