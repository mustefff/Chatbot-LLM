"""
Service 4 — Indexation
Stocke les chunks vectorisés dans ChromaDB (base vectorielle embarquée).
Simple, gratuit, pas besoin de serveur externe.
"""

import chromadb
from pathlib import Path


class IndexationService:
    """Stocke et gère la base vectorielle ChromaDB."""

    def __init__(self, persist_dir: str = "data/chroma_db"):
        """Initialise ChromaDB avec persistance sur disque."""
        Path(persist_dir).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection_name = "code_famille_senegal"
        print(f"[Service 4] ChromaDB initialisé dans {persist_dir}")

    def creer_collection(self):
        """Crée ou recrée la collection."""
        # Supprimer si elle existe déjà
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        print(f"[Service 4] Collection '{self.collection_name}' créée.")

    def charger_collection(self):
        """Charge une collection existante."""
        self.collection = self.client.get_collection(self.collection_name)
        print(f"[Service 4] Collection chargée: {self.collection.count()} documents.")

    def indexer(self, chunks: list[dict]):
        """Indexe tous les chunks dans ChromaDB."""
        print(f"[Service 4] Indexation de {len(chunks)} chunks...")

        ids = []
        embeddings = []
        documents = []
        metadatas = []

        for chunk in chunks:
            ids.append(chunk["chunk_id"])
            embeddings.append(chunk["embedding"])
            documents.append(chunk["texte"])
            metadatas.append({
                "id_article": chunk["id_article"],
                "titre_article": chunk["titre_article"],
                "page_debut": chunk["page_debut"],
                "page_fin": chunk["page_fin"],
                "livre": chunk["livre"],
                "titre": chunk.get("titre", ""),
                "chapitre": chunk["chapitre"],
                "section": chunk.get("section", ""),
                "tokens": chunk["tokens"],
            })

        # ChromaDB limite à ~5000 docs par batch
        batch_size = 500
        for i in range(0, len(ids), batch_size):
            end = min(i + batch_size, len(ids))
            self.collection.add(
                ids=ids[i:end],
                embeddings=embeddings[i:end],
                documents=documents[i:end],
                metadatas=metadatas[i:end],
            )

        print(f"[Service 4] {len(ids)} chunks indexés. Total: {self.collection.count()}")

    def rechercher(self, query_embedding: list[float], top_k: int = 4) -> list[dict]:
        """Recherche les chunks les plus similaires à un vecteur question."""
        resultats = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        items = []
        for i in range(len(resultats["ids"][0])):
            items.append({
                "chunk_id": resultats["ids"][0][i],
                "texte": resultats["documents"][0][i],
                "score": 1 - resultats["distances"][0][i],  # cosine → similarité
                **resultats["metadatas"][0][i],
            })

        return items
