"""download_models.py: fetch the open models of the Interpretability course at pinned revisions into ~/.cache/huggingface,
and write out/models.json (repo, branch, commit sha, licence, files). Run under the "download" lock, CPU only.
Usage: python download_models.py            (all)   |   python download_models.py pythia-70m   (one family)"""
import json, os, sys
from huggingface_hub import HfApi, snapshot_download

H = os.path.dirname(os.path.abspath(__file__))
# Pythia training checkpoints (2,097,152 tokens a step): Olsson et al. 2022 see induction heads form after about 2.5e9 to 5e9
# tokens, i.e. steps ~1,200 to ~2,400 for Pythia; the list spans before, through and long after that window. Pythia keeps
# steps 0, 1, 2, 4, ..., 512, then every 1,000 to 143,000 (no step 1500).
PY_STEPS = [0, 64, 128, 256, 512, 1000, 2000, 3000, 4000, 5000, 6000, 8000, 16000, 33000, 66000, 143000]
MODELS = {
    "gpt2": [("openai-community/gpt2", "main")],
    "qwen": [("Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"),   # the guest (architecture lesson 12)
             ("Qwen/Qwen2.5-0.5B", "060db6499f32faf8b98477b0a26969ef7d8b9987")],            # its base (lesson 14's diff)
    "qwen3": [("Qwen/Qwen3-0.6B", "c1899de289a04d12100db370d81485cdf75e47ca")],              # lesson 12 (attribution graphs)
    # per-layer transcoders for Qwen3-0.6B (circuit-tracer's); weights only, not the 33.6 GB of feature dashboards
    "transcoders": [("mwhanna/qwen3-0.6b-transcoders-lowl0", "f28e5268fa1f3f685e028a8ba64a553e862dc7c3")],
    "pythia-70m": [("EleutherAI/pythia-70m", f"step{s}") for s in PY_STEPS],
    "pythia-160m": [("EleutherAI/pythia-160m", f"step{s}") for s in PY_STEPS],
    "pythia-410m": [("EleutherAI/pythia-410m", f"step{s}") for s in PY_STEPS],
}
PATTERNS = ["*.json", "*.txt", "*.safetensors", "*.model", "merges.txt", "vocab.json"]

def main():
    fams = sys.argv[1:] or list(MODELS)
    api = HfApi()
    out_p = os.path.join(H, "out", "models.json")
    rec = json.load(open(out_p)) if os.path.exists(out_p) else {}
    for fam in fams:
        for repo, rev in MODELS[fam]:
            info = api.model_info(repo, revision=rev, files_metadata=False)
            files = [s.rfilename for s in info.siblings]
            pats = PATTERNS if any(f.endswith(".safetensors") for f in files) else PATTERNS + ["pytorch_model.bin"]
            if fam == "transcoders": pats = ["*.yaml", "README.md", "layer_*.safetensors"]
            path = snapshot_download(repo, revision=info.sha, allow_patterns=pats)
            lic = (info.card_data or {}).get("license") if info.card_data else None
            if lic is None and rev.startswith("step"): lic = "apache-2.0 (Pythia main branch card)"
            rec[f"{repo}@{rev}"] = dict(repo=repo, branch=rev, sha=info.sha, license=lic,
                                        files=sorted(os.listdir(path)))
            print(repo, rev, info.sha, lic, flush=True)
            json.dump(rec, open(out_p, "w"), indent=1)

if __name__ == "__main__":
    main()
