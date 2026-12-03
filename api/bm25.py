"""Okapi BM25, small enough to read in one sitting. No dependency, no index on disk."""

import math
from collections import Counter

import numpy as np


class BM25:
    def __init__(self, documents: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self._k1 = k1
        self._b = b
        self._counts = [Counter(tokens) for tokens in documents]
        self._lengths = np.array([len(tokens) for tokens in documents], dtype=float)
        self._avg_length = float(self._lengths.mean()) if len(documents) else 0.0
        frequency: Counter[str] = Counter()
        for counts in self._counts:
            frequency.update(counts.keys())
        n = len(documents)
        self._idf = {
            term: math.log(1 + (n - df + 0.5) / (df + 0.5)) for term, df in frequency.items()
        }

    def scores(self, query_tokens: list[str]) -> np.ndarray:
        result = np.zeros(len(self._counts))
        for term in set(query_tokens):
            idf = self._idf.get(term)
            if idf is None:
                continue
            for i, counts in enumerate(self._counts):
                tf = counts.get(term, 0)
                if tf:
                    norm = 1 - self._b + self._b * self._lengths[i] / self._avg_length
                    result[i] += idf * tf * (self._k1 + 1) / (tf + self._k1 * norm)
        return result
