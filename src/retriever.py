# Retriever: load docs, embed them, build FAISS index, return top-k hits.
import os, json, numpy as np
import faiss
from openai import OpenAI
from typing import List, Dict
from src.utils import time_ms

class Retriever:
    def __init__(self, openai_client: OpenAI, embed_model="text-embedding-3-small", index_path=None):
        self.client = openai_client
        self.embed_model = embed_model
        self.index = None
        self.id_to_meta = {}
        self.index_path = index_path

    def embed_text(self, texts: List[str]) -> np.ndarray:
        # OpenAI python client usage for embeddings
        # returns numpy array of shape (n, dim)
        resp = self.client.embeddings.create(model=self.embed_model, input=texts)
        vecs = [r.embedding for r in resp.data]
        return np.array(vecs, dtype=np.float32)

    def build_index_from_folder(self, folder="kb", dim=None):
        files = sorted([os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".txt")])
        docs = []
        metas = []
        for idx, fpath in enumerate(files):
            text = open(fpath, encoding="utf-8").read()
            docs.append(text)
            metas.append({"id": idx, "path": fpath, "text_snippet": text[:400]})
        vecs = self.embed_text(docs)
        dim = vecs.shape[1]
        index = faiss.IndexFlatL2(dim)
        index.add(vecs)
        self.index = index
        for i,m in enumerate(metas):
            self.id_to_meta[i] = m

    def query(self, q: str, top_k=3):
        start = time_ms()
        qv = self.embed_text([q]).astype(np.float32)
        D, I = self.index.search(qv, top_k)
        results = []
        for dist, idx in zip(D[0], I[0]):
            meta = self.id_to_meta[int(idx)]
            results.append({"id": meta["id"], "path": meta["path"], "score": float(dist), "snippet": meta["text_snippet"]})
        end = time_ms()
        return {"query": q, "results": results, "latency_ms": end - start}
