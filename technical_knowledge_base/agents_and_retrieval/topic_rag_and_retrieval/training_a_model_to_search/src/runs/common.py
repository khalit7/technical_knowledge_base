"""The search tool, the prompts, the scoring. Used unchanged by the baselines and by training."""
import os,json,re,string,collections,pathlib,bm25s,Stemmer
D=pathlib.Path(__file__).parent/"data"; MODEL="Qwen/Qwen2.5-1.5B-Instruct"; REV="989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
PATH_=str(pathlib.Path.home()/f".cache/huggingface/hub/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/{REV}")
TOPK=3; MAX_WORDS=100; MAX_SEARCHES=4; MAX_TURNS=5; MAXC=2560
CALL_END=151658; IM_END=151645   # </tool_call>, <|im_end|>: generation stops after one call, and the harness closes the message
STOP="a an and are as at be but by for if in into is it no not of on or such that the their then there these they this to was will with".split()
class Search:
    def __init__(s):
        s.C=json.load(open(D/"corpus.json")); s.st=Stemmer.Stemmer("porter"); s.r=bm25s.BM25(k1=.9,b=.4,method="lucene")
        s.r.index(s.tok([c["title"]+" "+c["text"] for c in s.C]),show_progress=False)
    def tok(s,t): return bm25s.tokenize(t,stopwords=STOP,stemmer=s.st,show_progress=False)
    def titles(s,q,k=TOPK): return [s.C[i]["title"] for i in s.ids(q,k)]
    def ids(s,q,k):
        r,sc=s.r.retrieve(s.tok([q]),k=k,show_progress=False,n_threads=1)
        return [int(i) for i,v in zip(r[0],sc[0]) if v>0]
    def text(s,q,k=TOPK):
        ix=s.ids(q,k)
        if not ix: return "No results."
        return "\n".join(f"[{n+1}] {s.C[i]['title']}: {' '.join(s.C[i]['text'].split()[:MAX_WORDS])}" for n,i in enumerate(ix))
_S=None
def engine():
    global _S
    if _S is None: _S=Search()
    return _S
class Env:
    """One question's search tool, with its budget. TRL makes one per rollout and calls reset() before each question."""
    def __init__(self): self.n=0; self.q=''
    def reset(self,**row): self.n=0; self.q=row['question']
    def search(self,query: str) -> str:
        """Search a collection of Wikipedia paragraphs and return the 3 best matching paragraphs.

        Args:
            query: A short search query, such as a name or a few key words.
        """
        if not isinstance(query,str) or not query.strip(): raise ValueError("query must be a non-empty string")
        self.n+=1
        if self.n>MAX_SEARCHES: raise ValueError("No searches left. Finish with <answer>short answer</answer>")
        left=MAX_SEARCHES-self.n; a="<answer>short answer</answer>"
        return engine().text(query)+"\n\n"+(f"Question: {self.q}\n" if REMIND else "")+(f"({left} searches left. Either search for what is still missing, or finish with {a})" if left else f"(No searches left. Finish with {a})")
REMIND=int(os.environ.get("L15_REMIND","1"))
PROMPT=os.environ.get("L15_PROMPT","C")
FMT={"A":"Give the final answer as a name, date, number or short phrase, or yes or no, inside <answer> and </answer>.",
"B":"Write one short sentence of reasoning, then the final answer inside <answer> and </answer>. The final answer is only a name, a date, a number, a short phrase, yes or no; never a full sentence.\nExample of a last message: The film was directed by Jane Roe, and Jane Roe was born in Leeds. <answer>Leeds</answer>",
"C":"End your last message with the final answer inside <answer> and </answer>: only a name, a date, a number, a short phrase, yes or no; never a full sentence.\nExample of a last message: <answer>Leeds</answer>"}[PROMPT]
TOOL=f"You can call the search tool, one call at a time, at most {MAX_SEARCHES} times. Most questions need facts from two different paragraphs: read the results, then search again for what is still missing."
def msgs(q,mode,k=TOPK):
    """The format instruction is the same text in every mode; only the source of the paragraphs differs."""
    pre={"none":"","rag":f"Use these search results.\n{engine().text(q,k)}\n\n" if mode=="rag" else "","tool":TOOL+"\n\n"}[mode]
    return [dict(role="system",content="You are a careful assistant that answers questions."),dict(role="user",content=f"{pre}{FMT}\n\nQuestion: {q}")]
def norm(s):
    s="".join(c for c in s.lower() if c not in string.punctuation); return " ".join(re.sub(r"\b(a|an|the)\b"," ",s).split())
def answer_of(text):
    m=re.findall(r"<answer>(.*?)</answer>",text,re.S); return m[-1].strip() if m else None
def em(p,g): return float(norm(p)==norm(g))
def f1(p,g):
    a,b=norm(p),norm(g)
    if a!=b and (a in("yes","no","noanswer") or b in("yes","no","noanswer")): return 0.
    a,b=a.split(),b.split(); c=sum((collections.Counter(a)&collections.Counter(b)).values())
    return 0. if not c else 2*c/(len(a)+len(b))
TC=re.compile(r"<tool_call>(.*?)(?:</tool_call>|$)",re.S)
def malformed(text):
    """tool calls that cannot run, among those the model attempted, in one assistant turn"""
    bad=n=0
    for body in TC.findall(text):
        n+=1
        try:
            j=json.loads(body); ok=j["name"]=="search" and isinstance(j["arguments"]["query"],str) and j["arguments"]["query"].strip() and set(j["arguments"])=={"query"}
        except Exception: ok=False
        bad+=not ok
    if n==0 and re.search(r'"arguments"\s*:|</tool_call>',text): n,bad=1,1    # a call written without its opening tag
    return n,bad
