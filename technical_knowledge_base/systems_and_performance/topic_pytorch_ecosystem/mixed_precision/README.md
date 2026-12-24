# Mixed precision: which numbers can be 16-bit?

Child of Topic: pytorch-ecosystem. Notion page: `4405c17b0d0d81a1a7e6d4b3dfe2ab7d`.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 14 of the PyTorch course: what 16-bit numbers can hold, slopes that become 0 in float16, why parameters stay in float32, what autocast does to each operation, the GradScaler, time and memory on three model widths, and mistakes that raise no error, all run on PyTorch 2.16.0. Tabs: Reading, Advanced (powers of two, hardware without the type, the scaler's settings and messages, autocast's lists), Further reading. No video.
