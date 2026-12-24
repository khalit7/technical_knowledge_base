import torch
from torch import Tensor
from torch.utils.flop_counter import (FlopCounterMode,
                                      register_flop_formula)


@torch.library.custom_op("lesson22::table_product", mutates_args=())
def table_product(a: Tensor, b: Tensor) -> Tensor:
    return a @ b


a, b = torch.ones(3, 4), torch.ones(4, 5)


def flops(call):
    with FlopCounterMode(display=False) as counter:
        call()
    return counter.get_total_flops()


print("a @ b              ", flops(lambda: a @ b))
print("table_product(a, b)", flops(lambda: table_product(a, b)))


@register_flop_formula(torch.ops.lesson22.table_product)
def formula(a_shape, b_shape, *, out_shape=None):
    return 2 * a_shape[0] * a_shape[1] * b_shape[1]


print("with a formula     ", flops(lambda: table_product(a, b)))
