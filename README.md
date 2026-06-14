# 🏛️ Chatbot Juridique – Code de la Famille du Sénégal

Système **RAG** (Retrieval-Augmented Generation) qui permet de poser des questions en français sur le Code de la Famille sénégalais et d'obtenir des réponses avec les articles de loi exacts et leurs pages dans le PDF.

---

## 📌 C'est quoi le RAG ?

Le RAG c'est une technique qui combine **recherche** + **IA générative** :

1. Tu poses une question : *"À quel âge peut-on se marier au Sénégal ?"*
2. Le système **cherche** les articles de loi les plus pertinents dans une base de données
3. Il envoie ces articles à un **LLM** (IA) qui formule une réponse claire
4. Tu obtiens la réponse **+ les sources** (numéro d'article, page du PDF)

---

## 🏗️ Comment ça marche ? (Le flux complet)

Le système a **2 phases** :

### Phase 1 : INGESTION (une seule fois)
> On prépare le PDF pour qu'il soit recherchable par l'IA.

```
PDF (Code de la Famille)
        │
        ▼
┌─────────────────────┐
│  Service 1           │  Lit le PDF page par page, nettoie le texte,
│  EXTRACTION          │  et extrait chaque article avec son numéro,
│  (extraction.py)     │  son titre, son livre, son chapitre, sa page.
└────────┬────────────┘  → Produit : articles_extraits.json (852 articles)
         │
         ▼
┌─────────────────────┐
│  Service 2           │  Chaque article devient un "chunk" (morceau).
│  SEGMENTATION        │  Si un article est trop long, il est découpé
│  (segmentation.py)   │  en sous-morceaux avec chevauchement.
└────────┬────────────┘  → Produit : chunks.json (853 chunks)
         │
         ▼
┌─────────────────────┐
│  Service 3           │  Chaque chunk est transformé en un vecteur
│  VECTORISATION       │  (une liste de nombres) par un modèle IA.
│  (vectorisation.py)  │  Des textes similaires = des vecteurs proches.
└────────┬────────────┘  → Ajoute un "embedding" à chaque chunk
         │
         ▼
┌─────────────────────┐
│  Service 4           │  Les vecteurs + métadonnées sont stockés
│  INDEXATION          │  dans ChromaDB (base de données vectorielle).
│  (indexation.py)     │  C'est la "mémoire" du système.
└─────────────────────┘  → Produit : dossier chroma_db/
```

### Phase 2 : INFÉRENCE (à chaque question)
> L'utilisateur pose une question et obtient une réponse.

```
Question de l'utilisateur
  "Quelles sont les conditions du mariage ?"
        │
        ▼
┌─────────────────────┐
│  Service 5           │  La question est transformée en vecteur
│  RECHERCHE           │  avec le MÊME modèle, puis comparée
│  (recherche.py)      │  à tous les vecteurs de la base.
└────────┬────────────┘  → Retourne les 4 articles les plus proches
         │
         ▼
┌─────────────────────┐
│  Service 6           │  Les articles trouvés + la question sont
│  RÉPONSE LLM        │  envoyés à un LLM (GPT-4, Gemini, etc.)
│  (reponse.py)        │  qui formule une réponse claire et citée.
└─────────────────────┘  → Réponse + sources (article, page du PDF)
```

---

## 📁 Structure du projet

```
AI Praticing/
│
├── CODE-DE-LA-FAMILLE.pdf       ← Le PDF source (109 pages, 854 articles)
├── README.md                    ← Ce fichier
├── venv/                        ← Environnement virtuel Python
│
├── backend/                     ← Le serveur (API)
│   ├── main.py                  ← Point d'entrée FastAPI (les endpoints API)
│   ├── requirements.txt         ← Liste des dépendances Python
│   ├── services/                ← Les 6 services du RAG
│   │   ├── __init__.py
│   │   ├── extraction.py        ← Service 1 : PDF → articles JSON
│   │   ├── segmentation.py      ← Service 2 : articles → chunks
│   │   ├── vectorisation.py     ← Service 3 : chunks → vecteurs
│   │   ├── indexation.py        ← Service 4 : vecteurs → ChromaDB
│   │   ├── recherche.py         ← Service 5 : question → articles pertinents
│   │   └── reponse.py           ← Service 6 : articles → réponse LLM
│   └── data/                    ← Données générées
│       ├── articles_extraits.json  ← Les 852 articles extraits du PDF
│       ├── chunks.json             ← Les chunks segmentés
│       └── chroma_db/              ← La base vectorielle ChromaDB
│
├── frontend/                    ← L'interface web (chatbot)
│   ├── index.html               ← Page HTML du chatbot
│   ├── index.css                ← Styles (design dark mode)
│   └── app.js                   ← Logique JavaScript (appels API)
│
└── scripts/
    └── ingest.py                ← Script qui lance les Services 1→4 d'un coup
```

---

## 🚀 Comment lancer le projet

### Prérequis
- Python 3.10+
- Le fichier `CODE-DE-LA-FAMILLE.pdf` dans le dossier racine

### Étape 1 : Activer l'environnement virtuel

```bash
cd "/Users/papidiaw/Downloads/AI Praticing"
source venv/bin/activate
```

> Tu dois voir `(venv)` apparaître au début de ta ligne de commande.

### Étape 2 : Ingestion du PDF (une seule fois)

```bash
python3 scripts/ingest.py
```

> Ça va extraire les articles, les découper, les vectoriser et les stocker dans ChromaDB.
> ⏱️ Ça prend ~2 minutes la première fois (téléchargement du modèle IA).

### Étape 3 : Lancer le serveur backend

```bash
cd backend
python3 -m uvicorn main:app --reload --port 8000
```

> Le serveur tourne sur http://localhost:8000
> Tu verras les requêtes défiler en temps réel dans ce terminal.

### Étape 4 : Ouvrir le frontend

Dans un **autre terminal** (ou depuis le Finder) :

```bash
open "/Users/papidiaw/Downloads/AI Praticing/frontend/index.html"
```

> Le chatbot s'ouvre dans ton navigateur. Tape ta question et appuie sur Entrée !

---

## 🔌 Les endpoints API

Le backend expose ces endpoints REST :

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/api/extract` | POST | Service 1 : extrait les articles du PDF |
| `/api/segment` | POST | Service 2 : segmente en chunks |
| `/api/vectorize` | POST | Service 3 : vectorise les chunks |
| `/api/index` | POST | Service 4 : indexe dans ChromaDB |
| `/api/search` | POST | Service 5 : cherche les articles pertinents |
| `/api/chat` | POST | Service 6 : réponse complète (recherche + LLM) |
| `/api/ingest` | POST | Pipeline complet (Services 1→4 en une fois) |
| `/api/stats` | GET | Statistiques de la base |

### Exemple d'appel API

```bash
# Poser une question
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Quelles sont les conditions du mariage ?", "top_k": 4}'
```

---

## 🧠 Le découpage intelligent (Service 1)

Le point clé du projet : le système **ne coupe pas les articles bêtement** entre les pages. Il :

1. **Lit le PDF page par page** et nettoie le texte (en-têtes, numéros de page)
2. **Reconstruit un flux continu** : tout le texte est lu comme un document normal
3. **Détecte la hiérarchie** : LIVRE → TITRE → CHAPITRE → SECTION → Article
4. **Extrait chaque article** avec toutes ses métadonnées (numéro, titre, page, livre...)
5. Si un article commence page 23 et finit page 24, il est **complet** (pas coupé)
6. Différencie les **définitions** d'articles des **simples références** dans le texte

---

## ⚙️ Configuration du LLM (optionnel)

Par défaut, le système fonctionne en **mode local** (pas de LLM externe). Les articles pertinents sont retournés directement sans synthèse.

Pour activer un LLM, lance le serveur avec une variable d'environnement :

### Avec OpenAI GPT-4 :
```bash
OPENAI_API_KEY="ta-clé-ici" LLM_PROVIDER="openai" python3 -m uvicorn main:app --reload --port 8000
```

### Avec Google Gemini :
```bash
pip install google-generativeai
GEMINI_API_KEY="ta-clé-ici" LLM_PROVIDER="gemini" python3 -m uvicorn main:app --reload --port 8000
```

---

## 📊 Technologies utilisées

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| Backend | Python 3.13 + FastAPI | API REST, orchestration |
| Extraction PDF | PyMuPDF (fitz) | Lire le PDF |
| Embeddings | sentence-transformers | Transformer le texte en vecteurs |
| Base vectorielle | ChromaDB | Stocker et chercher les vecteurs |
| Frontend | HTML/CSS/JS pur | Interface chatbot |
| LLM (optionnel) | OpenAI / Gemini | Synthétiser les réponses |

---

## 🎓 Projet RAG – ISI 2025–2026 | M. Assane BA
