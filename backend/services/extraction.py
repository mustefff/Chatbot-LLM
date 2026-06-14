"""
Service 1 — Extraction
Transforme le PDF du Code de la Famille en données structurées JSON.
Le principe : on lit le PDF page par page, on nettoie, puis on reconstruit
un flux de texte continu pour ne jamais couper un article entre deux pages.
"""

import fitz  # PyMuPDF
import re
import json
from pathlib import Path


class ExtractionService:
    """Extrait le texte du PDF et structure les articles avec leurs métadonnées."""

    # Patterns pour détecter la hiérarchie du document
    PATTERNS = {
        "livre": re.compile(
            r"^(LIVRE\s+(?:PREMIER|[IVXLC]+))\s*[-–]?\s*(.*)", re.MULTILINE
        ),
        "titre": re.compile(
            r"^(TITRE\s+(?:PREMIER|PRELIMINAIRE|[IVXLC]+))\s*[-–]?\s*(.*)",
            re.MULTILINE,
        ),
        "chapitre": re.compile(
            r"^(CHAPITRE\s+(?:PREMIER|PRELIMINAIRE|[IVXLC]+))\s*[-–]?\s*(.*)",
            re.MULTILINE,
        ),
        "section": re.compile(
            r"^(SECTION\s+(?:PREMIERE|PRELIMINAIRE|[IVXLC]+))\s*[-–]?\s*(.*)",
            re.MULTILINE,
        ),
        # Un article est défini par "Article" suivi d'un numéro, en début de contexte
        # (pas une simple référence dans le texte comme "l'article 33")
        "article": re.compile(
            r"^(Article\s+(?:premier|\d+))\s*$", re.MULTILINE | re.IGNORECASE
        ),
    }

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.pages_text = []  # texte brut par page
        self.articles = []  # articles structurés

    def extraire(self) -> list[dict]:
        """Pipeline complet d'extraction."""
        print("[Service 1] Ouverture du PDF...")
        self._lire_pdf()
        print(f"[Service 1] {len(self.pages_text)} pages lues.")

        print("[Service 1] Reconstruction du texte continu...")
        texte_complet = self._reconstruire_texte()

        print("[Service 1] Extraction des articles...")
        self.articles = self._extraire_articles(texte_complet)
        print(f"[Service 1] {len(self.articles)} articles extraits.")

        return self.articles

    def _lire_pdf(self):
        """Lit le PDF page par page et stocke le texte nettoyé."""
        doc = fitz.open(self.pdf_path)
        for page_num in range(doc.page_count):
            page = doc[page_num]
            texte = page.get_text()
            # Nettoyer les artefacts
            texte = self._nettoyer_page(texte, page_num + 1)
            self.pages_text.append({"page": page_num + 1, "texte": texte})
        doc.close()

    def _nettoyer_page(self, texte: str, page_num: int) -> str:
        """Nettoie le texte d'une page (en-têtes, pieds de page, artefacts)."""
        lines = texte.split("\n")
        cleaned = []
        for line in lines:
            stripped = line.strip()
            # Supprimer l'en-tête "Sénégalais" répétitif
            if stripped == "Sénégalais":
                continue
            # Supprimer les lignes de pagination style "Page X / Y"
            if re.match(r"^Page\s+\d+\s*/\s*\d+", stripped):
                continue
            # Supprimer l'en-tête "CODE DE LA FAMILLE" et variantes
            if re.match(r"^CODE\s+DE\s+LA\s+FAMILLE", stripped, re.IGNORECASE):
                continue
            # Supprimer les numéros de page isolés (une ligne avec juste un nombre)
            if re.match(r"^\d{1,3}$", stripped):
                continue
            cleaned.append(line)
        return "\n".join(cleaned)

    def _reconstruire_texte(self) -> list[dict]:
        """
        Reconstruit le texte en associant chaque ligne à son numéro de page.
        C'est ça le truc intelligent : on garde la trace de quelle page vient
        chaque morceau de texte, mais on lit le tout comme un document continu.
        """
        lignes_avec_pages = []
        # Ignorer les pages de table des matières (pages 1-6 typiquement)
        # On détecte la TDM par la présence de beaucoup de "..." ou l'absence d'articles définis
        page_debut_contenu = self._trouver_debut_contenu()
        print(f"[Service 1] Contenu détecté à partir de la page {page_debut_contenu}.")

        for page_info in self.pages_text:
            if page_info["page"] < page_debut_contenu:
                continue
            for ligne in page_info["texte"].split("\n"):
                lignes_avec_pages.append(
                    {"texte": ligne, "page": page_info["page"]}
                )
        return lignes_avec_pages

    def _trouver_debut_contenu(self) -> int:
        """
        Trouve la première page qui contient un vrai article défini
        (pas juste une référence dans la table des matières).
        """
        for page_info in self.pages_text:
            texte = page_info["texte"]
            # Chercher "Article premier" ou "Article 1" comme définition
            if re.search(r"^Article\s+premier\s*$", texte, re.MULTILINE | re.IGNORECASE):
                return page_info["page"]
            if re.search(r"^Article\s+1\s*$", texte, re.MULTILINE):
                return page_info["page"]
        return 1  # Par défaut

    def _extraire_articles(self, lignes: list[dict]) -> list[dict]:
        """
        Parcourt le texte ligne par ligne et extrait chaque article
        avec sa hiérarchie complète. L'intelligence est ici :
        on maintient un contexte courant (livre, titre, chapitre, section)
        et chaque article hérite de ce contexte.
        """
        articles = []
        # Contexte hiérarchique courant
        contexte = {
            "livre": "",
            "titre": "",
            "chapitre": "",
            "section": "",
        }

        article_courant = None
        i = 0

        while i < len(lignes):
            ligne = lignes[i]["texte"].strip()
            page = lignes[i]["page"]

            # Détecter les changements de hiérarchie (LIVRE, TITRE, CHAPITRE, SECTION)
            for niveau in ["livre", "titre", "chapitre", "section"]:
                match = self.PATTERNS[niveau].match(ligne)
                if match:
                    label = match.group(1).strip()
                    complement = match.group(2).strip()
                    # Parfois le titre est sur la ligne suivante
                    if not complement and i + 1 < len(lignes):
                        next_line = lignes[i + 1]["texte"].strip()
                        # Si la ligne suivante n'est pas un autre pattern, c'est le titre
                        if not any(
                            self.PATTERNS[n].match(next_line)
                            for n in self.PATTERNS
                        ):
                            complement = next_line
                            i += 1
                    contexte[niveau] = f"{label} – {complement}" if complement else label
                    # Réinitialiser les niveaux inférieurs
                    niveaux = ["livre", "titre", "chapitre", "section"]
                    idx = niveaux.index(niveau)
                    for n in niveaux[idx + 1 :]:
                        contexte[n] = ""
                    break

            # Détecter un nouvel article
            match_article = self.PATTERNS["article"].match(ligne)
            if match_article:
                # Sauvegarder l'article précédent
                if article_courant:
                    article_courant["texte"] = self._nettoyer_texte_article(
                        article_courant["texte"]
                    )
                    articles.append(article_courant)

                # Extraire l'ID de l'article
                art_label = match_article.group(1)
                art_num = re.search(r"(\d+)", art_label)
                id_article = art_num.group(1) if art_num else "premier"
                if "premier" in art_label.lower() and not art_num:
                    id_article = "1"

                # Chercher le titre de l'article (ligne suivante)
                titre_article = ""
                if i + 1 < len(lignes):
                    next_line = lignes[i + 1]["texte"].strip()
                    # Le titre est la ligne qui suit "Article XXX" si ce n'est pas
                    # un début de contenu long ou un autre article
                    if next_line and not self.PATTERNS["article"].match(next_line):
                        # Vérifier que c'est bien un titre (généralement court)
                        if len(next_line) < 100 and not next_line[0].islower():
                            titre_article = next_line
                            i += 1

                article_courant = {
                    "id_article": id_article,
                    "titre_article": titre_article,
                    "texte": "",
                    "page_debut": page,
                    "page_fin": page,
                    "livre": contexte["livre"],
                    "titre": contexte["titre"],
                    "chapitre": contexte["chapitre"],
                    "section": contexte["section"],
                }
            elif article_courant:
                # Ajouter la ligne au texte de l'article courant
                # et mettre à jour la page de fin
                if ligne:
                    article_courant["texte"] += ligne + "\n"
                    article_courant["page_fin"] = page

            i += 1

        # Ne pas oublier le dernier article
        if article_courant:
            article_courant["texte"] = self._nettoyer_texte_article(
                article_courant["texte"]
            )
            articles.append(article_courant)

        return articles

    def _nettoyer_texte_article(self, texte: str) -> str:
        """Nettoie le texte final d'un article."""
        # Supprimer les sauts de ligne multiples
        texte = re.sub(r"\n{3,}", "\n\n", texte)
        # Reconstituer les mots coupés en fin de ligne (césure)
        texte = re.sub(r"-\n", "", texte)
        return texte.strip()

    def sauvegarder_json(self, output_path: str):
        """Sauvegarde les articles extraits en JSON."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.articles, f, ensure_ascii=False, indent=2)
        print(f"[Service 1] Articles sauvegardés dans {output_path}")


# Test rapide si exécuté directement
if __name__ == "__main__":
    import sys

    pdf_path = sys.argv[1] if len(sys.argv) > 1 else "../CODE-DE-LA-FAMILLE.pdf"
    service = ExtractionService(pdf_path)
    articles = service.extraire()

    # Afficher quelques articles pour vérification
    for art in articles[:5]:
        print(f"\n--- Article {art['id_article']} ---")
        print(f"Titre: {art['titre_article']}")
        print(f"Livre: {art['livre']}")
        print(f"Chapitre: {art['chapitre']}")
        print(f"Pages: {art['page_debut']}-{art['page_fin']}")
        print(f"Texte: {art['texte'][:200]}...")

    service.sauvegarder_json("data/articles_extraits.json")
