"""Recompute the post's reference value ($447, "in CMS Medicare data, the 95th percentile") from the public CMS file.

  python3 -I cms.py <scratch>/cms           (from this src/ folder; writes inputs/cms.json, derived numbers only)

The inputs are the CMS dataset "Medicare Physician & Other Practitioners - by Provider and Service", data year 2024
(data.cms.gov dataset 92396110-2aed-4d63-a6a2-5d6207d46a29, the link in the post's footnote 3), filtered to HCPCS 90837
("Psychotherapy, 1 hour") and one Washington city per file, fetched with
  curl -g "https://data.cms.gov/data-api/v1/dataset/<id>/data?filter[Rndrng_Prvdr_City]=<City>&filter[HCPCS_Cd]=90837&filter[Rndrng_Prvdr_State_Abrvtn]=WA&size=5000"
into <scratch>/cms/<City>.json (read 14 December 2026). The rows name individual providers, so they stay in scratch; the
repo keeps only the percentiles. Percentiles use linear interpolation between order statistics (numpy's default).
"""
import glob, json, math, os, statistics as st, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q; f = math.floor(k); c = math.ceil(k)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


rows, cities = [], []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.json'))):
    d = json.load(open(f)); rows += d; cities.append([os.path.basename(f)[:-5].replace('%20', ' '), len(d)])
out = {'_doc': 'written by cms.py from the CMS 2024 provider-and-service file, HCPCS 90837; percentiles across providers of their average charge per service',
       'read': '2026-12-14', 'cities': cities}
for name, rr in (('seattle', [r for r in rows if r['Rndrng_Prvdr_City'] == 'Seattle']), ('metro', rows)):
    s = [float(r['Avg_Sbmtd_Chrg']) for r in rr]; a = [float(r['Avg_Mdcr_Alowd_Amt']) for r in rr]
    out[name] = {'providers': len(rr), 'submitted_p95': round(pct(s, .95), 1), 'submitted_p90': round(pct(s, .90), 1),
                 'submitted_median': round(st.median(s), 1), 'submitted_max': round(max(s), 1),
                 'allowed_median': round(st.median(a), 1), 'allowed_p95': round(pct(a, .95), 1),
                 'p95_rank': round((len(s) - 1) * .95 + 1, 1)}
json.dump(out, open(os.path.join(HERE, 'inputs', 'cms.json'), 'w', encoding='utf-8'), indent=1)
print(json.dumps(out))
