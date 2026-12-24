"""40 questions about the whole library, from one sentence that describes it (one call). Writes out/questions.json."""
import json, re; from frontier import ask
P = '''A library holds 5,183 abstracts of biomedical research papers: cell biology, genetics, immunology, infectious disease, cancer, heart disease, nutrition, mental health, drugs, public health.

Write 40 questions that somebody might ask about the library as a whole. To answer such a question well, one has to know many of the abstracts; no single abstract answers it. Vary them: main themes, points on which studies disagree, common methods, kinds of patients studied, recurring limits, how fields are connected. Use at most 20 words for each question. Do not ask for counts or percentages. Each question must make sense without knowing what is in the library.

Write one question on each line, without numbers.'''
if __name__ == '__main__':
    q = [re.sub(r'^\s*\d+[.)]\s*', '', l).strip() for l in ask(P).split('\n') if l.strip()]; assert len(q) == 40 == len(set(q)), len(q)
    json.dump({'prompt': P, 'questions': q}, open('out/questions.json', 'w'), indent=1, ensure_ascii=False); print('\n'.join(q))
