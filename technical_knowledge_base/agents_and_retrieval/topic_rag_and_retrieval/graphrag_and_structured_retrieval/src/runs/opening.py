"""The passages of the page's opening: lesson 7's merged list for one question about the whole library and one about a fact. Writes out/opening.json"""
import json, whole as H; from graph import W
QS = ['On which clinical questions do studies in the collection reach conflicting conclusions?', 'Is a high birthweight linked to breast cancer?']
if __name__ == '__main__':
    s = W.scifact(); o = [{'question': q, 'passages': [{'id': d, **{k: s.docs[d][k] for k in ('title', 'text')}} for d in l[:10]]} for q, l in zip(QS, H.merged(QS))]; json.dump(o, open('out/opening.json', 'w'), indent=1, ensure_ascii=False)
    for x in o: print('\n' + x['question']); [print(' ', p['id'], p['title']) for p in x['passages']]
