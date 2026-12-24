"""40 questions about wren's records, each with one value as its answer. Written with their reference queries on 2026-12-24, before any model saw them.
kind: look (one record holds the answer), count (many records), group (compare groups), other (average, share, gap)"""
import json, os, sqlite3
C = "verdict='CONTRADICT'"; J = 'verdicts v JOIN studies s ON s.study_id=v.study_id'
Q = [
('count', 'How many of our claims are contradicted by a study from after 2010?', f"SELECT COUNT(DISTINCT v.claim_id) FROM {J} WHERE {C} AND s.year>2010"),
('count', 'How many of our claims are contradicted by at least one study?', f"SELECT COUNT(DISTINCT claim_id) FROM verdicts WHERE {C}"),
('count', 'How many of our claims are supported by at least one study?', "SELECT COUNT(DISTINCT claim_id) FROM verdicts WHERE verdict='SUPPORT'"),
('count', 'How many claims do we have in total?', 'SELECT COUNT(*) FROM claims'),
('count', 'How many different studies do we have in total?', 'SELECT COUNT(*) FROM studies'),
('count', 'How many studies were published in 2013?', 'SELECT COUNT(*) FROM studies WHERE year=2013'),
('count', 'How many studies were published before 2000?', 'SELECT COUNT(*) FROM studies WHERE year<2000'),
('count', 'How many claims are contradicted by a study from before 2000?', f"SELECT COUNT(DISTINCT v.claim_id) FROM {J} WHERE {C} AND s.year<2000"),
('count', 'How many claims are supported by a study from 2015 or later?', f"SELECT COUNT(DISTINCT v.claim_id) FROM {J} WHERE verdict='SUPPORT' AND s.year>=2015"),
('count', 'How many claims are supported by a study that appeared in Nature?', f"SELECT COUNT(DISTINCT v.claim_id) FROM {J} WHERE verdict='SUPPORT' AND s.journal='Nature'"),
('count', 'How many claims are contradicted by a study that appeared in JAMA?', f"SELECT COUNT(DISTINCT v.claim_id) FROM {J} WHERE {C} AND s.journal='JAMA'"),
('count', 'How many of our studies appeared in PLoS Med?', "SELECT COUNT(*) FROM studies WHERE journal='PLoS Med'"),
('count', 'How many claims have neither a supporting nor a contradicting study?', "SELECT COUNT(*) FROM claims WHERE claim_id NOT IN (SELECT claim_id FROM verdicts WHERE verdict IN ('SUPPORT','CONTRADICT'))"),
('count', 'How many claims cite more than one study?', 'SELECT COUNT(*) FROM (SELECT claim_id FROM verdicts GROUP BY claim_id HAVING COUNT(*)>1)'),
('count', 'How many claims are contradicted by two or more studies?', f"SELECT COUNT(*) FROM (SELECT claim_id FROM verdicts WHERE {C} GROUP BY claim_id HAVING COUNT(*)>1)"),
('count', 'How many different journals are there among our studies?', 'SELECT COUNT(DISTINCT journal) FROM studies'),
('count', 'For how many studies is the year missing?', 'SELECT COUNT(*) FROM studies WHERE year IS NULL'),
('count', 'How many claims are supported by a study published between 2005 and 2010, both years included?', f"SELECT COUNT(DISTINCT v.claim_id) FROM {J} WHERE verdict='SUPPORT' AND s.year BETWEEN 2005 AND 2010"),
('count', 'How many studies are cited by more than one claim?', 'SELECT COUNT(*) FROM (SELECT study_id FROM verdicts GROUP BY study_id HAVING COUNT(DISTINCT claim_id)>1)'),
('count', 'How many studies contradict at least one of our claims?', f"SELECT COUNT(DISTINCT study_id) FROM verdicts WHERE {C}"),
('group', 'Which journal has the most studies in our records?', 'SELECT journal FROM studies GROUP BY journal ORDER BY COUNT(*) DESC LIMIT 1'),
('group', 'In which year were most of our studies published?', 'SELECT year FROM studies GROUP BY year ORDER BY COUNT(*) DESC LIMIT 1'),
('group', 'Which journal published the most studies that contradict a claim?', f"SELECT journal FROM {J} WHERE {C} GROUP BY journal ORDER BY COUNT(DISTINCT s.study_id) DESC LIMIT 1"),
('group', 'What is the number (claim_id) of the claim that is contradicted by the most studies?', f"SELECT claim_id FROM verdicts WHERE {C} GROUP BY claim_id ORDER BY COUNT(*) DESC LIMIT 1"),
('group', 'How many studies contradict the claim that is contradicted most often?', f"SELECT MAX(n) FROM (SELECT COUNT(*) n FROM verdicts WHERE {C} GROUP BY claim_id)"),
('group', 'How many more claims are supported than contradicted?', f"SELECT (SELECT COUNT(DISTINCT claim_id) FROM verdicts WHERE verdict='SUPPORT')-(SELECT COUNT(DISTINCT claim_id) FROM verdicts WHERE {C})"),
('group', 'In which year was our oldest study published?', 'SELECT MIN(year) FROM studies'),
('group', 'In which year was our newest study published?', 'SELECT MAX(year) FROM studies'),
('other', 'What is the average publication year of the studies that contradict a claim? Count every such study once.', f"SELECT AVG(year) FROM studies WHERE study_id IN (SELECT study_id FROM verdicts WHERE {C})"),
('other', 'What percentage of all our claims is contradicted by at least one study?', f"SELECT 100.0*(SELECT COUNT(DISTINCT claim_id) FROM verdicts WHERE {C})/(SELECT COUNT(*) FROM claims)"),
('look', 'In which year was the study "An adoption study of human obesity." published?', "SELECT year FROM studies WHERE title='An adoption study of human obesity.'"),
('look', 'In which journal did the study "Prevalent abnormal prion protein in human appendixes after bovine spongiform encephalopathy epizootic: large scale survey" appear?', "SELECT journal FROM studies WHERE study_id=13734012"),
('look', 'Which claim do we have about 0-dimensional biomaterials? Give its number (claim_id).', "SELECT claim_id FROM claims WHERE claim LIKE '0-dimensional biomaterials%'"),
('look', 'What is the verdict on the claim "1/2000 in UK have abnormal PrP positivity."?', 'SELECT verdict FROM verdicts WHERE claim_id=5'),
('look', 'In which year was the study published that contradicts the claim "Gene expression does not vary appreciably across genetically identical cells." and appeared after 2010?', f"SELECT year FROM {J} WHERE claim_id=452 AND {C} AND year>2010"),
('look', 'In which year was the study "Familial obesity and leanness." published?', "SELECT year FROM studies WHERE title='Familial obesity and leanness.'"),
('look', 'Which journal published "The body-mass index of twins who have been reared apart."?', "SELECT journal FROM studies WHERE title LIKE 'The body-mass index of twins who have been reared apart%'"),
('look', 'In which year was the study "Interleukin-2 gene variation impairs regulatory T cell function and causes autoimmunity" published?', "SELECT year FROM studies WHERE title LIKE 'Interleukin-2 gene variation impairs%'"),
('look', 'What is the number (study_id) of the study "Genetics of obesity in adult adoptees and their biological siblings."?', "SELECT study_id FROM studies WHERE title LIKE 'Genetics of obesity in adult adoptees%'"),
('look', 'In which journal did the study "Genetic analysis of human obesity in an Italian sample." appear?', "SELECT journal FROM studies WHERE title LIKE 'Genetic analysis of human obesity in an Italian sample%'"),
]
assert len(Q) == 40 and len({q for _, q, _ in Q}) == 40
def references():
    con = sqlite3.connect('file:' + os.path.expanduser('~/kb_data/rag/l18/wren.sqlite') + '?mode=ro', uri=True); out = []
    for i, (k, q, s) in enumerate(Q):
        r = con.execute(s).fetchall(); assert len(r) == 1 and len(r[0]) == 1, (q, r); out.append({'id': i, 'kind': k, 'question': q, 'sql': s, 'answer': r[0][0]})
    return out
if __name__ == '__main__':
    R = references(); json.dump(R, open('out/wren_questions.json', 'w'), indent=1); [print(r['id'], r['kind'], r['answer'], '|', r['question']) for r in R]
