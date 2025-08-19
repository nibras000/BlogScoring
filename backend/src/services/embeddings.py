# src/services/embeddings.py
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

_model = SentenceTransformer("all-MiniLM-L6-v2")

def embed_texts(texts):
    return _model.encode(texts, normalize_embeddings=True)

def similarity(a: str, b: str) -> float:
    emb = embed_texts([a, b])
    return float(cosine_similarity([emb[0]], [emb[1]])[0][0])
