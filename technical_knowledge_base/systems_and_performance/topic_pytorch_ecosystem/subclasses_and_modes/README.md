# Tensor subclasses and modes

Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_pytorch_ecosystem/subclasses_and_modes/ (child of Topic: pytorch-ecosystem; Notion page 4405c17b0d0d81a6bd4dea99e8660ea4)

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 22 of the PyTorch course, in Part 5, a wider lesson: the two places where Python can catch a call (`__torch_function__`, `__torch_dispatch__`), an 8-bit weight as a wrapper subclass that lets an unchanged model run, refusing unknown operators, dispatch modes, and counting FLOPs with what the count leaves out, all run on PyTorch 2.16.0. Tabs: Reading, Advanced (every call that three kinds of subclass receive, subclasses under `torch.compile`, DTensor and torchao's weights taken apart, FSDP2 hooks, new devices), Further reading. No video.
