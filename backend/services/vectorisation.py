"""
Service 3 — Vectorisation
Transforme les chunks textuels en vecteurs (embeddings) pour la recherche sémantique.
Utilise sentence-transformers avec un modèle multilingue.
"""

from sentence_transformers import SentenceTransformer


class VectorisationService:
    """Encode les chunks en vecteurs denses avec sentence-transformers."""

    def __init__(self, model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        """
        Modèle par défaut : paraphrase-multilingual-MiniLM-L12-v2
        - ~470 Mo (léger)
        - 384 dimensions
        - Bon en français
        - Gratuit et local
        
        Alternative plus performante : intfloat/multilingual-e5-large (1024 dim, ~2.2 Go)
        """
        print(f"[Service 3] Chargement du modèle {model_name}...")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        print(f"[Service 3] Modèle chargé. Dimension: {self.dimension}")

    def vectoriser(self, chunks: list[dict]) -> list[dict]:
        """Ajoute un embedding à chaque chunk."""
        print(f"[Service 3] Vectorisation de {len(chunks)} chunks...")
        textes = [c["texte"] for c in chunks]
        embeddings = self.model.encode(textes, batch_size=32, show_progress_bar=True)

        for chunk, vec in zip(chunks, embeddings):
            chunk["embedding"] = vec.tolist()

        print(f"[Service 3] Vectorisation terminée.")
        return chunks

    def encoder_question(self, question: str) -> list[float]:
        """Encode une question utilisateur en vecteur."""
        return self.model.encode([question])[0].tolist()
