"""Runs a printed program word for word, but lets the SDK find wire.py in the place of the program claude. usage: record.py PROGRAM ARGUMENTS   OPTIONS (JSON in the environment) are laid over its options."""
import json, os, pathlib, runpy, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[2] / "src/world")]; sys.dont_write_bytecode = True
import claude_agent_sdk
from claude_agent_sdk._internal.transport import subprocess_cli
os.environ["REAL_CLI"] = str(pathlib.Path(claude_agent_sdk.__file__).parent / "_bundled/claude")
subprocess_cli.SubprocessCLITransport._find_cli = lambda self: str(HERE / "wire.py")
more, plain = json.loads(os.environ.get("OPTIONS", "{}")), claude_agent_sdk.ClaudeAgentOptions
claude_agent_sdk.ClaudeAgentOptions = lambda **k: plain(**{**k, **more})
sys.argv = sys.argv[1:]; runpy.run_path(str(HERE / sys.argv[0]), run_name="__main__")
