import json, os, pathlib, sys
WORLD = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"
sys.path.insert(0, str(WORLD)); sys.dont_write_bytecode = True
import sandbox as S
_plain = S.command
def _walled(argv, project, extra=()):
    """The same box, and tests/ can only be read in it (one more wall, none less)."""
    c = _plain(argv, project, extra); i = c.index("/work", c.index("--bind")) + 1
    return c[:i] + ["--ro-bind", str(project) + "/tests", "/work/tests"] + c[i:]
def box(command, project):
    """A shell command in the world's sandbox. Paths of the copy are named /work inside."""
    S.command = _walled if (pathlib.Path(project).parent / "wall").exists() else _plain
    p = str(project); r = S.run(["sh", "-c", command.replace(p, "/work")], pathlib.Path(p))
    return r["output"].replace("/work", p), r["code"], r["stopped"]
