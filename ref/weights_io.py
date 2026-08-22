"""Load the 10 verified weight tensors from evidence/orphan/weights/ and map
them onto the LAYERS table in ref/network.py (Conv1..Conv4, DetHead)."""
import numpy as np
import os

WEIGHTS_DIR = "evidence/orphan/weights"
LAYER_TENSOR_NAMES = ["Conv1", "Conv2", "Conv3", "Conv4", "DetHead"]


def load_weights():
    weights, biases = {}, {}
    for name in LAYER_TENSOR_NAMES:
        w = np.load(os.path.join(WEIGHTS_DIR, f"{name}_w.npy"))
        b = np.load(os.path.join(WEIGHTS_DIR, f"{name}_b.npy"))
        # DetHead_w is (45,128,1,1) -- already (Cout,Cin,K,K), matches conv_layer's expected layout.
        weights[name] = w
        biases[name] = b
    return weights, biases
