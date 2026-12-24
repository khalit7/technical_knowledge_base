"""wren's records as a small database: SciFact's 300 test claims, the abstracts they cite, SciFact's verdict for each pair, year and journal from Europe PMC (fetch_years.py).
Writes out/wren.sql (text, kept) and <BIG>/wren.sqlite."""
import json, os, sqlite3
BIG = os.path.expanduser('~/kb_data/rag/l18'); D = os.path.expanduser('~/kb_data/rag/world/raw/scifact/release/data/')
Y = json.load(open(BIG + '/raw/years.json')); P = {int(k): v for k, v in Y['papers'].items()}
# looked up one by one on Europe PMC on 2026-12-24: spelling differs (year, journal, PubMed id), or several papers have the same title and the abstract decides
BY_HAND = {123859: (2013, 'Nat Med', 24270544), 2014909: (2016, 'Nat Cell Biol', 27183469), 16999023: (2007, 'Cell Stem Cell', 18371391), 17081238: (1995, 'Cell', 7889569),
           18174210: (2008, 'PLoS Med', 18351796), 33387953: (2015, 'Nat Med', 25485910), 30655442: (1998, 'Nucleic Acids Res', 9399791), 37480103: (2005, 'JAMA', 16287958),
           2831620: (None, None, None)}   # not found there: the year stays empty
rows = [json.loads(l) for l in open(D + 'claims_dev.jsonl')]; C = {d['doc_id']: d for d in map(json.loads, open(D + 'corpus.jsonl'))}
claims, verdicts, studies = [], [], {}
for r in rows:
    claims.append((r['id'], r['claim'])); ev = {int(d): e[0]['label'] for d, e in r['evidence'].items()}
    for d in sorted({int(x) for x in r['cited_doc_ids']} | set(ev)):
        verdicts.append((r['id'], d, ev.get(d, 'NONE')))
        y, j = BY_HAND[d][:2] if d in BY_HAND else (P[d]['year'], P[d]['journal']); studies[d] = (d, C[d]['title'], j, y)
SCHEMA = """CREATE TABLE claims (
  claim_id INTEGER PRIMARY KEY,
  claim TEXT
);
CREATE TABLE studies (
  study_id INTEGER PRIMARY KEY,
  title TEXT,
  journal TEXT,
  year INTEGER
);
CREATE TABLE verdicts (
  claim_id INTEGER REFERENCES claims(claim_id),
  study_id INTEGER REFERENCES studies(study_id),
  verdict TEXT
);"""
if __name__ == '__main__':
    f = BIG + '/wren.sqlite'; os.path.exists(f) and os.remove(f); con = sqlite3.connect(f); con.executescript(SCHEMA)
    con.executemany('INSERT INTO claims VALUES (?,?)', sorted(claims)); con.executemany('INSERT INTO studies VALUES (?,?,?,?)', sorted(studies.values())); con.executemany('INSERT INTO verdicts VALUES (?,?,?)', sorted(verdicts)); con.commit()
    open('out/wren.sql', 'w').write('\n'.join(con.iterdump()) + '\n')
    for q in ['SELECT COUNT(*) FROM claims', 'SELECT COUNT(*),COUNT(year),MIN(year),MAX(year) FROM studies', 'SELECT verdict,COUNT(*),COUNT(DISTINCT claim_id) FROM verdicts GROUP BY 1',
      "SELECT COUNT(*),COUNT(DISTINCT v.claim_id) FROM verdicts v JOIN studies s ON s.study_id=v.study_id WHERE verdict='CONTRADICT' AND year>2010",
      "SELECT COUNT(DISTINCT v.claim_id) FROM verdicts v JOIN studies s ON s.study_id=v.study_id WHERE verdict='CONTRADICT' AND year>=2010",
      "SELECT claim_id,COUNT(*) FROM verdicts WHERE verdict='CONTRADICT' GROUP BY 1 HAVING COUNT(*)>1", "SELECT claim_id,COUNT(*) FROM verdicts GROUP BY 1 ORDER BY 2 DESC LIMIT 8",
      "SELECT year,COUNT(*) FROM studies GROUP BY 1", "SELECT journal,COUNT(*) FROM studies GROUP BY 1 ORDER BY 2 DESC LIMIT 10",
      "SELECT c.claim_id,claim,s.year,title,verdict FROM verdicts v JOIN studies s ON s.study_id=v.study_id JOIN claims c ON c.claim_id=v.claim_id WHERE v.claim_id IN (SELECT claim_id FROM verdicts WHERE verdict='CONTRADICT' GROUP BY 1 HAVING COUNT(*)>1)"]:
        print(q); [print('   ', r) for r in con.execute(q)]
