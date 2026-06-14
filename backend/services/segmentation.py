"""
Service 2 — Segmentation
Découpe les articles extraits en chunks exploitables pour la vectorisation.
Stratégie simple : chaque article = 1 chunk (car la plupart sont courts).
Les articles longs sont découpés en sous-chunks avec overlap.
"""

import re
import json
from pathlib import Path


class SegmentationService:
    """Découpe les articles en chunks sémantiques avec métadonnées."""

    def __init__(self, taille_max: int = 500, overlap: int = 75):
        self.taille_max = taille_max  # en mots (approximation tokens)
        self.overlap = overlap

    def segmenter(self, articles: list[dict]) -> list[dict]:
        """Segmente tous les articles en chunks."""
        print("[Service 2] Segmentation des articles...")
        chunks = []

        for article in articles:
            texte = article["texte"]
            mots = texte.split()
            nb_mots = len(mots)

            if nb_mots <= self.taille_max:
                # L'article tient en un seul chunk
                chunk = self._creer_chunk(article, texte, chunk_num=1)
                chunks.append(chunk)
            else:
                # Découper en sous-chunks avec overlap
                sous_chunks = self._decouper_avec_overlap(texte)
                for num, sous_texte in enumerate(sous_chunks, 1):
                    chunk = self._creer_chunk(article, sous_texte, chunk_num=num)
                    chunks.append(chunk)

        print(f"[Service 2] {len(chunks)} chunks créés à partir de {len(articles)} articles.")
        return chunks

    def _creer_chunk(self, article: dict, texte: str, chunk_num: int) -> dict:
        """Crée un chunk avec toutes les métadonnées héritées de l'article."""
        return {
            "chunk_id": f"art_{article['id_article']}_chunk_{chunk_num}",
            "id_article": article["id_article"],
            "titre_article": article["titre_article"],
            "texte": texte,
            "page_debut": article["page_debut"],
            "page_fin": article["page_fin"],
            "livre": article["livre"],
            "titre": article.get("titre", ""),
            "chapitre": article["chapitre"],
            "section": article.get("section", ""),
            "tokens": len(texte.split()),
        }

    def _decouper_avec_overlap(self, texte: str) -> list[str]:
        """
        Découpe un texte long en morceaux avec chevauchement.
        On essaie de couper aux phrases (points) plutôt qu'au milieu d'une phrase.
        """
        phrases = re.split(r"(?<=[.;])\s+", texte)
        sous_chunks = []
        chunk_courant = []
        mots_courant = 0

        for phrase in phrases:
            mots_phrase = len(phrase.split())

            if mots_courant + mots_phrase > self.taille_max and chunk_courant:
                # Sauvegarder le chunk courant
                sous_chunks.append(" ".join(chunk_courant))

                # Garder les dernières phrases pour l'overlap
                overlap_mots = 0
                overlap_phrases = []
                for p in reversed(chunk_courant):
                    overlap_mots += len(p.split())
                    overlap_phrases.insert(0, p)
                    if overlap_mots >= self.overlap:
                        break

                chunk_courant = overlap_phrases
                mots_courant = sum(len(p.split()) for p in chunk_courant)

            chunk_courant.append(phrase)
            mots_courant += mots_phrase

        # Dernier chunk
        if chunk_courant:
            sous_chunks.append(" ".join(chunk_courant))

        return sous_chunks

    def sauvegarder_json(self, chunks: list[dict], output_path: str):
        """Sauvegarde les chunks en JSON."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)
        print(f"[Service 2] Chunks sauvegardés dans {output_path}")


if __name__ == "__main__":
    # Test avec les articles extraits
    with open("data/articles_extraits.json", "r", encoding="utf-8") as f:
        articles = json.load(f)

    service = SegmentationService()
    chunks = service.segmenter(articles)

    # Afficher quelques chunks
    for chunk in chunks[:3]:
        print(f"\n--- {chunk['chunk_id']} ---")
        print(f"Article: {chunk['id_article']} - {chunk['titre_article']}")
        print(f"Tokens: {chunk['tokens']}")
        print(f"Texte: {chunk['texte'][:150]}...")

    service.sauvegarder_json(chunks, "data/chunks.json")
