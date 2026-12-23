# What a model is trained to predict: next token, masked tokens, and more than one token

Notion: https://app.notion.com/p/3fd5c17b0d0d8105b616c17c1439f766
Site: https://khalit7.github.io/technical_knowledge_base/models_and_training/topic_llm_architecture/families_and_objectives/

Lesson 11 of the LLM architecture course (rebuilt in place from "Families and objectives" on 2026-12-22). The same sentence turned into training targets five ways: next-token prediction, masked language modelling, the prefix LM, span corruption with an encoder-decoder and cross-attention, and multi-token prediction; the mask each needs, by hand on lesson 0's toy; wren trained each way three times and judged on the same held-out tasks; why next-token prediction won for models that write; and what each objective makes the vectors hold (linear probes).

Tabs: Reading (the lesson), Advanced (the older page whole, A0 to A10, including diffusion language models), Further reading. Built from `src/` with `bash src/build.sh`; `src/README.md` says how, which scripts made which numbers, and where each old section now lives.
