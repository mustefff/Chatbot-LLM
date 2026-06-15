"""
Service 6 — Réponse LLM (Génération augmentée)
Génère une réponse juridique basée sur les articles retrouvés.
Supporte : OpenAI, Google Gemini, ou un mode local (sans LLM externe).
"""

import os
import json


# Template de prompt conforme au support de cours
SYSTEM_PROMPT = """Vous êtes un expert juridique spécialisé dans le Code de la Famille sénégalais.

RÈGLES STRICTES :
1. Répondez UNIQUEMENT sur la base des articles fournis ci-dessous.
2. Citez systématiquement chaque article utilisé avec son numéro et son titre.
3. Si la réponse ne se trouve pas dans les articles fournis, dites-le explicitement.
4. Structurez votre réponse clairement : explication, puis sources utilisées.
5. Répondez en français.
6. Soyez précis et pédagogique."""

USER_TEMPLATE = """ARTICLES PERTINENTS :
{context}

QUESTION : {question}

Répondez en citant les articles pertinents. À la fin, listez les sources utilisées au format :
📄 Art. [numéro] – [titre] (Page [page])"""


class ReponseService:
    """Génère des réponses via un LLM en utilisant les articles retrouvés."""

    def __init__(self, provider: str = "local", api_key: str = None):
        """
        Providers supportés :
        - "openai" : GPT-4 via API OpenAI
        - "groq"   : Llama/Mixtral via API Groq
        - "gemini" : Google Gemini via API
        - "ollama" : LLM local via Ollama (http://localhost:11434), pas de clé requise
        - "local"  : Pas de LLM, retourne les articles formatés
        """
        self.provider = provider
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY") or os.environ.get("GEMINI_API_KEY") or os.environ.get("GROQ_API_KEY")
        self.client = None

        if provider == "openai" and self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
                print("[Service 6] OpenAI GPT configuré.")
            except ImportError:
                print("[Service 6] ⚠ openai non installé. Mode local activé.")
                self.provider = "local"
        elif provider == "groq" and self.api_key:
            try:
                from openai import OpenAI
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.groq.com/openai/v1"
                )
                print("[Service 6] Groq configuré.")
            except ImportError:
                print("[Service 6] ⚠ openai non installé. Mode local activé.")
                self.provider = "local"
        elif provider == "ollama":
            # Ollama expose une API compatible OpenAI sur http://localhost:11434/v1.
            # La clé est ignorée par Ollama mais le SDK OpenAI exige une valeur non vide.
            try:
                from openai import OpenAI
                base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
                self.client = OpenAI(api_key="ollama", base_url=base_url)
                print(f"[Service 6] Ollama configuré ({base_url}).")
            except ImportError:
                print("[Service 6] ⚠ openai non installé. Mode local activé.")
                self.provider = "local"
        elif provider == "gemini" and self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.client = genai.GenerativeModel("gemini-1.5-flash")
                print("[Service 6] Google Gemini configuré.")
            except ImportError:
                print("[Service 6] ⚠ google-generativeai non installé. Mode local activé.")
                self.provider = "local"
        else:
            self.provider = "local"
            print("[Service 6] Mode local (sans LLM). Les articles sont retournés directement.")

    def generer_reponse(self, question: str, articles: list[dict]) -> dict:
        """Génère une réponse à partir de la question et des articles pertinents."""

        # Construire le contexte avec les articles
        context = self._formater_contexte(articles)

        # Construire le prompt utilisateur
        user_prompt = USER_TEMPLATE.format(context=context, question=question)

        # Générer la réponse selon le provider
        if self.provider == "openai" and self.client:
            reponse_texte = self._generer_openai(user_prompt)
        elif self.provider == "groq" and self.client:
            reponse_texte = self._generer_groq(user_prompt)
        elif self.provider == "ollama" and self.client:
            reponse_texte = self._generer_ollama(user_prompt)
        elif self.provider == "gemini" and self.client:
            reponse_texte = self._generer_gemini(user_prompt)
        else:
            reponse_texte = self._generer_local(question, articles)

        # Construire les sources
        sources = self._extraire_sources(articles)

        return {
            "question": question,
            "reponse": reponse_texte,
            "sources": sources,
            "provider": self.provider,
        }

    def _formater_contexte(self, articles: list[dict]) -> str:
        """Formate les articles en contexte lisible pour le LLM."""
        parties = []
        for art in articles:
            parties.append(
                f"--- Article {art['id_article']} – {art['titre_article']} ---\n"
                f"Livre: {art.get('livre', 'N/A')}\n"
                f"Chapitre: {art.get('chapitre', 'N/A')}\n"
                f"Page: {art.get('page_debut', 'N/A')}\n\n"
                f"{art['texte']}\n"
            )
        return "\n".join(parties)

    def _generer_openai(self, user_prompt: str) -> str:
        """Génère via OpenAI GPT."""
        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=1500,
        )
        return response.choices[0].message.content

    def _generer_groq(self, user_prompt: str) -> str:
        """Génère via Groq (utilisant le SDK OpenAI).

        Modèle configurable via la variable d'env GROQ_MODEL.
        Défaut : llama-3.3-70b-versatile (qualité supérieure, gratuit).
        Alternative rapide : llama-3.1-8b-instant.
        Les anciens llama3-8b-8192 / llama3-70b-8192 ont été dépréciés par Groq fin 2024.
        """
        model = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=1500,
        )
        return response.choices[0].message.content

    def _generer_ollama(self, user_prompt: str) -> str:
        """Génère via Ollama local (API compatible OpenAI sur localhost:11434).

        Modèle configurable via OLLAMA_MODEL. Aucun défaut "sûr" — un modèle
        Ollama doit être pull au préalable (`ollama pull <model>`).
        """
        model = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:7b")
        response = self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            max_tokens=1500,
        )
        return response.choices[0].message.content

    def _generer_gemini(self, user_prompt: str) -> str:
        """Génère via Google Gemini."""
        full_prompt = f"{SYSTEM_PROMPT}\n\n{user_prompt}"
        response = self.client.generate_content(full_prompt)
        return response.text

    def _generer_local(self, question: str, articles: list[dict]) -> str:
        """
        Mode local : pas de LLM externe.
        Retourne les articles les plus pertinents formatés proprement.
        """
        reponse = f"Voici les articles du Code de la Famille pertinents pour votre question :\n\n"

        for i, art in enumerate(articles, 1):
            reponse += f"**{i}. Article {art['id_article']} – {art['titre_article']}**\n"
            reponse += f"_{art.get('livre', '')} | {art.get('chapitre', '')}_\n\n"
            # Limiter le texte pour la lisibilité
            texte = art["texte"]
            if len(texte) > 500:
                texte = texte[:500] + "..."
            reponse += f"{texte}\n\n"

        reponse += (
            "\n> ⚠️ Mode local actif (pas de LLM configuré). "
            "Les articles ci-dessus sont les plus pertinents trouvés. "
            "Configurez une clé API (OpenAI ou Gemini) pour obtenir des réponses synthétisées."
        )
        return reponse

    def _extraire_sources(self, articles: list[dict]) -> list[dict]:
        """Extrait les sources cliquables."""
        return [
            {
                "id_article": art["id_article"],
                "titre_article": art["titre_article"],
                "page": art.get("page_debut", 0),
                "score": round(art.get("score", 0), 4),
                "livre": art.get("livre", ""),
            }
            for art in articles
        ]
