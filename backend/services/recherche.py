"""
Service 5 — Recherche (Retrieval)
Reçoit une question utilisateur, l'encode en vecteur,
et retrouve les articles les plus pertinents dans la base.
"""


class RechercheService:
    """Recherche les articles pertinents pour une question donnée."""

    def __init__(self, vectorisation_svc, indexation_svc):
        self.vect = vectorisation_svc
        self.idx = indexation_svc

    def rechercher(self, question: str, top_k: int = 4) -> list[dict]:
        """
        Encode la question et cherche les chunks les plus similaires.
        Retourne les résultats triés par score de pertinence.
        """
        print(f"[Service 5] Recherche pour: '{question}'")

        # Encoder la question avec le même modèle que les chunks
        vecteur_question = self.vect.encoder_question(question)

        # Rechercher dans ChromaDB
        resultats = self.idx.rechercher(vecteur_question, top_k=top_k)

        print(f"[Service 5] {len(resultats)} résultats trouvés.")
        for r in resultats:
            print(f"  → Art. {r['id_article']} - {r['titre_article']} (score: {r['score']:.3f})")

        return resultats
