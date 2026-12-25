"""The versions that the run used, and the processor, as one line of JSON."""
import json, platform, re; from importlib.metadata import version
print(json.dumps({**{n: version(n) for n in ('torch', 'transformers', 'accelerate', 'lightning', 'peft', 'trl', 'torchtitan')}, 'python': platform.python_version(), 'cpu': re.search(r'model name\s*: (.*)', open('/proc/cpuinfo').read()).group(1)}))
