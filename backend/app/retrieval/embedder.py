"""Turns text into vectors with a small local model. No text leaves the machine."""

import asyncio
from typing import Protocol

from sentence_transformers import SentenceTransformer

# From the model card: questions get this prefix, passages do not
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


class Embedder(Protocol):
    @property
    def dimension(self) -> int: ...
    async def embed_passages(self, texts: list[str]) -> list[list[float]]: ...
    async def embed_query(self, text: str) -> list[float]: ...


class LocalEmbedder:
    def __init__(self, model_name: str, revision: str) -> None:
        self._model = SentenceTransformer(model_name, revision=revision, device="cpu")
        # Longer input would be cut off without any warning
        self.max_tokens = int(self._model.max_seq_length or 0)
        size = self._model.get_embedding_dimension()
        if size is None:
            raise ValueError(f"{model_name} does not report its vector size")
        self.dimension: int = size

    def token_spans(self, text: str) -> list[tuple[int, int]]:
        encoded = self._model.tokenizer(
            text, add_special_tokens=False, return_offsets_mapping=True, verbose=False
        )
        return [(int(a), int(b)) for a, b in encoded["offset_mapping"]]

    def _encode(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return [[float(x) for x in v] for v in vectors]

    async def embed_passages(self, texts: list[str]) -> list[list[float]]:
        return await asyncio.to_thread(self._encode, texts)

    async def embed_query(self, text: str) -> list[float]:
        return (await asyncio.to_thread(self._encode, [QUERY_PREFIX + text]))[0]
