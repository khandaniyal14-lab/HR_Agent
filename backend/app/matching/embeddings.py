import threading

from sentence_transformers import SentenceTransformer

_model = None
_model_lock = threading.Lock()


def create_embedding(text: str):
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                _model = SentenceTransformer("all-MiniLM-L6-v2")

    embedding = _model.encode(text)

    return embedding.tolist()