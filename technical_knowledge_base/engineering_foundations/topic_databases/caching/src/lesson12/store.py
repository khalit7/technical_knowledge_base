"""l12.json holds every measurement of the lesson; each script replaces only its own parts."""
import json, os
F = os.path.dirname(os.path.abspath(__file__)) + '/l12.json'
def get(): return json.load(open(F)) if os.path.exists(F) else {}
def put(new): d = get(); d.update(new); json.dump(d, open(F, 'w'), indent=1); open(F, 'a').write('\n')
