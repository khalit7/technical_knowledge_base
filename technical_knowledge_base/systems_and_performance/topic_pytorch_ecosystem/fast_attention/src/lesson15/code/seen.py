from torch.profiler import ProfilerActivity, profile


def kernel(call):
    with profile(activities=[ProfilerActivity.CPU]) as prof:
        call()
    for row in prof.key_averages():
        if row.key.startswith("aten::_scaled_dot_product"):
            return row.key
