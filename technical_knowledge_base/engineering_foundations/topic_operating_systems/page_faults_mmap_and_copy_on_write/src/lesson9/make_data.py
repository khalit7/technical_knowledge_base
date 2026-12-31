"""Writes the dataset: 10,000 rows of 256 numbers (255 features, 1 label), 4 bytes each: 10,240,000 bytes, 2,500 pages of 4,096."""
import sys
import numpy as np

rng = np.random.default_rng(0)
features = rng.standard_normal((10_000, 255), dtype=np.float32)
rule = rng.standard_normal((255, 10), dtype=np.float32)
label = (features @ rule).argmax(axis=1)                 # which of ten classes: something that can be learned
np.column_stack([features, label]).astype(np.float32).tofile(sys.argv[1])
