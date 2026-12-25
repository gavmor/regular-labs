"""Print rank and shape of selected tensors in a GGUF header (metadata only, no weight reads)."""
import sys

from gguf import GGUFReader

WANTED = ("blk.0.ffn_gate_exps.weight", "blk.0.ffn_down_exps.weight", "token_embd.weight",
          "per_layer_token_embd.weight", "output.weight", "blk.0.attn_qkv_gate.weight")

reader = GGUFReader(sys.argv[1], "r")
print("tensors:", len(reader.tensors))
for t in reader.tensors:
    if t.name in WANTED:
        print(f"{t.name:40} n_dims={len(t.shape)} shape={list(t.shape)} type={t.tensor_type.name}")
ranks = {}
for t in reader.tensors:
    ranks[len(t.shape)] = ranks.get(len(t.shape), 0) + 1
print("rank histogram:", ranks)
print("tensors with trailing singleton dim:", sum(1 for t in reader.tensors if len(t.shape) > 1 and t.shape[-1] == 1))
