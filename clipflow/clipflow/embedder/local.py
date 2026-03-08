from typing import Optional, List
import numpy as np


class LocalEmbedder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", device: str = "cpu"):
        self.model_name = model_name
        self.device = device
        self.model = None
        self._load_model()

    def _load_model(self) -> None:
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.model_name, device=self.device)
        except ImportError:
            pass

    def encode(self, texts: List[str]) -> List[List[float]]:
        if self.model is None:
            return self._dummy_encode(texts)
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def encode_single(self, text: str) -> List[float]:
        return self.encode([text])[0]

    def _dummy_encode(self, texts: List[str]) -> List[List[float]]:
        np.random.seed(42)
        dim = 384
        return [np.random.randn(dim).tolist() for _ in texts]

    def similarity(self, text1: str, text2: str) -> float:
        emb1 = self.encode_single(text1)
        emb2 = self.encode_single(text2)
        return float(np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2)))


_embedder: Optional[LocalEmbedder] = None


def get_embedder(model_name: str = "all-MiniLM-L6-v2", device: str = "cpu") -> LocalEmbedder:
    global _embedder
    if _embedder is None:
        _embedder = LocalEmbedder(model_name, device)
    return _embedder
