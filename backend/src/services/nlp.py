# src/services/nlp.py
import re
from collections import Counter
from typing import List, Dict
import nltk
from nltk.corpus import stopwords
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

STOP = set(stopwords.words("english"))

def simple_sentiment(text: str) -> Dict[str, float]:
    # Minimal placeholder; upgrade with a model if you prefer.
    pos_words = {"good","great","excellent","positive","benefit","improve","win","success"}
    neg_words = {"bad","poor","negative","risk","problem","loss","fail"}
    tokens = re.findall(r"[A-Za-z']+", text.lower())
    pos = sum(1 for t in tokens if t in pos_words)
    neg = sum(1 for t in tokens if t in neg_words)
    total = len(tokens) or 1
    polarity = (pos - neg) / total
    subjectivity = (pos + neg) / (total)  # crude
    return {"polarity": round(polarity, 3), "subjectivity": round(subjectivity, 3)}

def extract_keywords(texts: List[str], top_k: int = 8) -> List[str]:
    # From multiple posts: TF counts across corpus
    tokens = []
    for t in texts:
        tokens += [w for w in re.findall(r"[A-Za-z']+", t.lower()) if w not in STOP and len(w) > 3]
    common = [w for w, _ in Counter(tokens).most_common(50)]
    return common[:top_k]

def extract_topics(text: str, top_k: int = 5) -> List[str]:
    # naive: top frequent content words
    tokens = [w for w in re.findall(r"[A-Za-z']+", text.lower()) if w not in STOP and len(w) > 3]
    return [w for w, _ in Counter(tokens).most_common(top_k)]
