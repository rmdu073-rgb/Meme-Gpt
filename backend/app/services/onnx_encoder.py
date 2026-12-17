"""Lightweight MiniLM sentence encoder on onnxruntime.

Produces the same 384-d, L2-normalised embeddings as
``SentenceTransformer("all-MiniLM-L6-v2")`` (mean pooling over the last hidden
state), without torch. Used wherever the full ML stack is not installed, most
importantly inside the Vercel Python function. The model files are generated
by ``backend/scripts/export_onnx_model.py``.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Sequence, Union

MAX_SEQ_LENGTH = 256  # sentence-transformers default for all-MiniLM-L6-v2
DEFAULT_MODEL_DIR = Path(__file__).resolve().parent.parent.parent / "models" / "minilm-onnx"


class OnnxSentenceEncoder:
    """Encode sentences with a quantized MiniLM ONNX graph."""

    def __init__(self, model_dir: Union[str, Path] = DEFAULT_MODEL_DIR) -> None:
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        model_dir = Path(model_dir)
        self._np = np
        self._tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self._tokenizer.enable_truncation(max_length=MAX_SEQ_LENGTH)
        self._tokenizer.enable_padding(pad_id=0, pad_token="[PAD]")

        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self._session = ort.InferenceSession(
            str(model_dir / "model.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )
        self._input_names = {i.name for i in self._session.get_inputs()}

    @staticmethod
    def available(model_dir: Union[str, Path] = DEFAULT_MODEL_DIR) -> bool:
        model_dir = Path(model_dir)
        return (model_dir / "model.onnx").is_file() and (model_dir / "tokenizer.json").is_file()

    def encode(self, texts: Sequence[str], batch_size: int = 1) -> List[List[float]]:
        """Encode texts; one row per run by default.

        The graph is dynamically quantized, so activation scales are computed
        per run: batching rows together lets one text shift another's vector
        (~0.99 cosine). Single-row runs make every embedding independent of
        what it was encoded alongside, which keeps query and corpus vectors
        consistent. ``batch_size`` > 1 trades that for throughput.
        """
        np = self._np
        batch_size = max(1, int(batch_size))
        out: List[List[float]] = []
        for start in range(0, len(texts), batch_size):
            batch = [t or " " for t in texts[start:start + batch_size]]
            encodings = self._tokenizer.encode_batch(batch)
            input_ids = np.array([e.ids for e in encodings], dtype=np.int64)
            attention = np.array([e.attention_mask for e in encodings], dtype=np.int64)
            feeds = {"input_ids": input_ids, "attention_mask": attention}
            if "token_type_ids" in self._input_names:
                feeds["token_type_ids"] = np.array([e.type_ids for e in encodings], dtype=np.int64)

            hidden = self._session.run(None, feeds)[0]  # (batch, seq, 384)
            mask = attention[..., None].astype(np.float32)
            pooled = (hidden * mask).sum(axis=1) / np.clip(mask.sum(axis=1), 1e-9, None)
            norms = np.linalg.norm(pooled, axis=1, keepdims=True)
            pooled = pooled / np.clip(norms, 1e-12, None)
            out.extend(pooled.astype(np.float32).tolist())
        return out
