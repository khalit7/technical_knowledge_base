from transformers import PretrainedConfig, PreTrainedModel
from gpt import GPT
from page import chars, loss_of


class SmallConfig(PretrainedConfig):
    model_type = "small-gpt"


class SmallModel(PreTrainedModel):         # so that it can be saved
    config_class = SmallConfig
    _tied_weights_keys = {"gpt.head.weight": "gpt.tok.weight"}

    def __init__(self, config):
        super().__init__(config)
        self.gpt = GPT(len(chars))
        self.post_init()

    def _init_weights(self, module):       # GPT has done it
        pass

    def get_input_embeddings(self):
        return self.gpt.tok

    def get_output_embeddings(self):
        return self.gpt.head

    def forward(self, input_ids, labels):  # the loss comes from here
        return {"loss": loss_of(self.gpt, input_ids, labels)}
