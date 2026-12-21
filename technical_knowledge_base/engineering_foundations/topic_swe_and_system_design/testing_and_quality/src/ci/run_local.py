"""Run a GitHub Actions workflow's jobs on this machine, in containers, the way a GitHub runner would for these steps
(lesson 3, section 9). Not a general runner: it handles exactly what ci.yml uses.
    python run_local.py <workspace> <out.json>
- Jobs run in `needs:` order; a job whose needed job failed is skipped, and a job stops at its first failing step.
- Each job runs in a fresh python:3.12-slim container (Ubuntu runners have Python; actions/setup-python@v7.1.0 with
  3.12 is therefore a no-op here), with the workspace copied in (what actions/checkout does).
- `services:` start first, each in its own container, and the job waits until its health check passes; the job
  container shares the service's network namespace, so localhost:5432 reaches Postgres as GitHub's port mapping does.
- `run:` steps run with bash -e, each timed; env from the job's env, plus CI=true and GITHUB_ACTIONS=true as on GitHub.
What differs from GitHub: the job runs in python:3.12-slim on this machine, not on an ubuntu-24.04 virtual machine
(so actions/setup-python is a no-op), and the step times are this machine's, not GitHub's.
Containers are named swe-l3-ci-*, capped (2 CPUs, at most 2 GiB) and always removed. Run under the docker lock."""
import json
import subprocess
import sys
import time
from pathlib import Path

import yaml

IMAGES = {"python:3.12-slim": "python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14",
          "postgres:17.6": "postgres:17.6@sha256:00bc86618629af00d2937fdc5a5d63db3ff8450acf52f0636ec813c7f4902929"}


def docker(*args, check=True):
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"docker {' '.join(args[:3])}: {r.stderr[-400:]}")
    return r


def tail(s, n=12):
    return "\n".join(s.strip().splitlines()[-n:])


def run_job(name, job, ws):
    started, rec = [], {"job": name, "steps": [], "services": {}}
    t_job = time.perf_counter()
    try:
        net = []
        for sname, svc in (job.get("services") or {}).items():
            cname = f"swe-l3-ci-{name}-{sname}"
            docker("rm", "-fv", cname, check=False)
            opts = svc.get("options", "")
            health = opts.split('--health-cmd "')[1].split('"')[0] if "--health-cmd" in opts else None
            args = ["run", "-d", "--name", cname, "--memory", "1g", "--cpus", "2", "--cpuset-cpus", "8,9"]
            for k, v in (svc.get("env") or {}).items():
                args += ["-e", f"{k}={v}"]
            if health:
                args += ["--health-cmd", health, "--health-interval", "1s", "--health-timeout", "3s", "--health-retries", "60"]
            t = time.perf_counter()
            docker(*args, IMAGES[svc["image"]])
            started.append(cname)
            deadline = time.time() + 90                       # bounded wait for the health check (seconds)
            while health and docker("inspect", "--format", "{{.State.Health.Status}}", cname).stdout.strip() != "healthy":
                if time.time() > deadline:
                    raise RuntimeError(f"service {sname} not healthy in 90 s")
                time.sleep(0.5)
            rec["services"][sname] = {"image": IMAGES[svc["image"]], "healthy_after_s": round(time.perf_counter() - t, 2)}
            net = ["--network", f"container:{cname}"]
        jc = f"swe-l3-ci-{name}-job"
        docker("rm", "-fv", jc, check=False)
        docker("run", "-d", "--name", jc, "--memory", "2g", "--cpus", "2", "--cpuset-cpus", "4,5", *net,
               IMAGES["python:3.12-slim"], "sleep", "infinity")
        started.append(jc)
        env = ["-e", "CI=true", "-e", "GITHUB_ACTIONS=true"]      # set by every GitHub runner (Hypothesis reads CI)
        for k, v in (job.get("env") or {}).items():
            env += ["-e", f"{k}={v}"]
        ok = True
        for step in job["steps"]:
            s = {"name": step.get("name") or step.get("uses") or step.get("run", "")[:40]}
            t = time.perf_counter()
            if "uses" in step:
                s["uses"] = step["uses"]
                if step["uses"].startswith("actions/checkout"):
                    docker("exec", jc, "mkdir", "-p", "/work")
                    docker("cp", f"{ws}/.", f"{jc}:/work")
                    s["did"] = "workspace copied into /work"
                elif step["uses"].startswith("actions/setup-python"):
                    v = docker("exec", jc, "python", "--version").stdout.strip()
                    s["did"] = f"no-op: the image has {v}"
                s.update(exit=0, seconds=round(time.perf_counter() - t, 2))
            else:
                r = docker("exec", "-w", "/work", *env, jc, "bash", "-e", "-o", "pipefail", "-c", step["run"], check=False)
                s.update(run=step["run"], exit=r.returncode, seconds=round(time.perf_counter() - t, 2),
                         output=tail(r.stdout + r.stderr))
            rec["steps"].append(s)
            print(f"  [{name}] {s['name']}: exit {s['exit']} in {s['seconds']} s", flush=True)
            if s["exit"]:
                ok = False
                break
        rec["status"] = "success" if ok else "failure"
    finally:
        for c in started:
            docker("rm", "-fv", c, check=False)
    rec["seconds"] = round(time.perf_counter() - t_job, 2)
    return rec


def main(ws, out):
    wf = yaml.safe_load((Path(ws) / ".github/workflows/ci.yml").read_text())
    jobs, done, results = wf["jobs"], {}, []
    t0 = time.perf_counter()
    for name in jobs:                                     # ci.yml lists jobs in needs order
        needs = jobs[name].get("needs", [])
        needs = [needs] if isinstance(needs, str) else needs
        if any(done.get(n) != "success" for n in needs):
            done[name] = "skipped"
            results.append({"job": name, "status": "skipped", "because": needs})
            print(f"  [{name}] skipped (needs {needs})")
            continue
        r = run_job(name, jobs[name], ws)
        done[name] = r["status"]
        results.append(r)
    res = {"workspace": Path(ws).name, "jobs": results, "seconds": round(time.perf_counter() - t0, 2),
           "date": time.strftime("%Y-%m-%d"), "docker": docker("version", "--format", "{{.Server.Version}}").stdout.strip()}
    Path(out).write_text(json.dumps(res, indent=1, ensure_ascii=True).replace(str(Path.home()), "~") + "\n")
    print("workflow:", {r["job"]: r["status"] for r in results}, res["seconds"], "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
