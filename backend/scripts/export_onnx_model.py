"""Export the MiniLM sentence encoder to a quantized ONNX model.

Why: the full ML stack (torch + transformers + sentence-transformers) is
~1 GB and cannot ship inside a Vercel Python function. The ONNX export runs on
``onnxruntime`` + ``tokenizers`` (~70 MB installed), so production keeps real
semantic search instead of degrading to keyword matching.

Output (committed, ~23 MB):
    backend/models/minilm-onnx/model.onnx       int8 dynamic-quantized encoder
    backend/models/minilm-onnx/tokenizer.json   HuggingFace fast tokenizer

Usage (dev machine with torch, transformers, onnx and onnxscript installed):
    cd backend
    python scripts/export_onnx_model.py [--verify]

``--verify`` compares ONNX embeddings with sentence-transformers on sample
sentences and fails if mean cosine agreement drops below 0.98.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = BACKEND_DIR / "models" / "minilm-onnx"
MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
CACHE_DIR = BACKEND_DIR / "model_cache"

SAMPLES = [
    "my code worked locally but fails in production",
    "exam tomorrow and I have not studied",
    "This Is Fine dog sitting in a burning room, calm denial",
    "surprised by an obvious outcome",
    "boss asked me to work on sunday",
]


def export() -> None:
    import torch
    from transformers import AutoModel, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, cache_dir=str(CACHE_DIR))
    # Eager attention + a *padded* dummy batch: with SDPA and an all-ones mask,
    # transformers skips building the attention mask while tracing, and the
    # exported graph then ignores padding (batch results drift from singles).
    model = AutoModel.from_pretrained(
        MODEL_ID, cache_dir=str(CACHE_DIR), attn_implementation="eager"
    ).eval()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tokenizer.backend_tokenizer.save(str(OUT_DIR / "tokenizer.json"))

    dummy = tokenizer(
        ["hello world", "a noticeably longer sentence so the first row is padded"],
        padding=True,
        return_tensors="pt",
    )
    with tempfile.TemporaryDirectory() as tmp:
        fp32_path = Path(tmp) / "model_fp32.onnx"
        torch.onnx.export(
            model,
            (dummy["input_ids"], dummy["attention_mask"], dummy["token_type_ids"]),
            str(fp32_path),
            input_names=["input_ids", "attention_mask", "token_type_ids"],
            output_names=["last_hidden_state"],
            dynamic_axes={
                "input_ids": {0: "batch", 1: "seq"},
                "attention_mask": {0: "batch", 1: "seq"},
                "token_type_ids": {0: "batch", 1: "seq"},
                "last_hidden_state": {0: "batch", 1: "seq"},
            },
            opset_version=17,
            dynamo=False,
        )

        from onnxruntime.quantization import QuantType, quantize_dynamic

        # Per-channel int8 keeps ~0.99 cosine agreement with the fp32 model
        # (per-tensor int8 drops to ~0.96) at a quarter of the size.
        quantize_dynamic(
            str(fp32_path),
            str(OUT_DIR / "model.onnx"),
            per_channel=True,
            weight_type=QuantType.QInt8,
        )

    size_mb = (OUT_DIR / "model.onnx").stat().st_size / 1e6
    print(f"Exported {OUT_DIR / 'model.onnx'} ({size_mb:.1f} MB)")


def verify() -> float:
    import numpy as np
    from sentence_transformers import SentenceTransformer

    sys.path.insert(0, str(BACKEND_DIR))
    from app.services.onnx_encoder import OnnxSentenceEncoder

    reference = SentenceTransformer(MODEL_ID, cache_folder=str(CACHE_DIR))
    expected = reference.encode(SAMPLES, normalize_embeddings=True)
    actual = OnnxSentenceEncoder(OUT_DIR).encode(SAMPLES)

    agreement = float(np.mean(np.sum(expected * np.asarray(actual), axis=1)))
    print(f"Mean cosine agreement ONNX vs sentence-transformers: {agreement:.4f}")
    return agreement


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--verify", action="store_true", help="only verify the existing export")
    args = parser.parse_args()

    if not args.verify:
        export()
    agreement = verify()
    return 0 if agreement >= 0.98 else 1


if __name__ == "__main__":
    raise SystemExit(main())
