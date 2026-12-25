import torch
import watched
from model import GPTConfig, get_batch, make_model

x, y = get_batch(GPTConfig())
report = torch._dynamo.explain(make_model())(x, y)

print("compiled graphs:", report.graph_count)
print("breaks:", report.graph_break_count)
for each in report.break_reasons:
    line = each.user_stack[-1]
    print(f"{line.filename}, line {line.lineno}: {line.line}")
    print("reason:", each.reason)
