import re

import faiss
import numpy as np

from sentence_transformers import SentenceTransformer


class EmbeddingStore:

    def __init__(self):

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        self.index = None
        self.chunks = []

    # ---------------------------------------
    # Create embeddings
    # ---------------------------------------

    def create_embeddings(self, chunks):

        self.chunks = chunks

        if not chunks:
            return

        embeddings = self.model.encode(
            chunks,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        embeddings = embeddings.astype(
            "float32"
        )

        faiss.normalize_L2(
            embeddings
        )

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(
            dimension
        )

        self.index.add(
            embeddings
        )

    # ---------------------------------------
    # Question keywords
    # ---------------------------------------

    def get_question_words(self, question):

        stop_words = {
            "what", "which", "who", "where",
            "when", "why", "how",
            "is", "are", "was", "were",
            "the", "a", "an",
            "does", "do", "did",
            "has", "have", "had",
            "can", "could",
            "would", "should",
            "mentioned", "used", "use",
            "candidate", "document",
            "file", "this", "that",
            "these", "those",
            "about", "in", "on",
            "of", "to", "for",
            "and", "or", "with",
            "tell", "give",
            "me", "please"
        }

        words = re.findall(
            r"[a-zA-Z0-9+#.-]+",
            question.lower()
        )

        return {
            word
            for word in words
            if word not in stop_words
            and len(word) > 1
        }

    # ---------------------------------------
    # Search
    # ---------------------------------------

    def search(
        self,
        question,
        top_k=6
    ):

        if self.index is None:
            return []

        if not self.chunks:
            return []

        # -----------------------------------
        # Semantic search
        # -----------------------------------

        question_embedding = self.model.encode(
            [question],
            convert_to_numpy=True,
            show_progress_bar=False
        )

        question_embedding = question_embedding.astype(
            "float32"
        )

        faiss.normalize_L2(
            question_embedding
        )

        search_k = min(
            max(top_k * 8, 20),
            len(self.chunks)
        )

        semantic_scores, indices = self.index.search(
            question_embedding,
            search_k
        )

        # -----------------------------------
        # Keyword search
        # -----------------------------------

        question_words = self.get_question_words(
            question
        )

        candidates = []

        for position, index in enumerate(
            indices[0]
        ):

            if index == -1:
                continue

            chunk = self.chunks[index]

            chunk_lower = chunk.lower()

            chunk_words = set(
                re.findall(
                    r"[a-zA-Z0-9+#.-]+",
                    chunk_lower
                )
            )

            keyword_matches = (
                question_words
                .intersection(chunk_words)
            )

            keyword_score = len(
                keyword_matches
            )

            semantic_score = float(
                semantic_scores[0][position]
            )

            # Normalize keyword contribution
            keyword_bonus = min(
                keyword_score * 0.05,
                0.30
            )

            final_score = (
                semantic_score
                + keyword_bonus
            )

            candidates.append(
                {
                    "score": final_score,
                    "semantic_score": semantic_score,
                    "keyword_score": keyword_score,
                    "text": chunk
                }
            )

        # -----------------------------------
        # Sort by relevance
        # -----------------------------------

        candidates.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        # -----------------------------------
        # Remove duplicate chunks
        # -----------------------------------

        results = []

        seen = set()

        for candidate in candidates:

            text = candidate["text"].strip()

            fingerprint = text[:150].lower()

            if fingerprint in seen:
                continue

            seen.add(fingerprint)

            results.append(text)

            if len(results) >= top_k:
                break

        return results