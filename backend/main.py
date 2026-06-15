"""
Backend FastAPI — Orchestration des 6 services RAG
Point d'entrée de l'API REST pour le chatbot juridique.
"""

import os
import json
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from services.extraction import ExtractionService
from services.segmentation import SegmentationService
from services.vectorisation import VectorisationService
from services.indexation import IndexationService
from services.recherche import RechercheService
from services.reponse import ReponseService

# --- Config ---
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
PDF_PATH = BASE_DIR.parent / "CODE-DE-LA-FAMILLE.pdf"
FRONTEND_DIR = BASE_DIR.parent / "frontend"
CHROMA_DIR = str(DATA_DIR / "chroma_db")
ARTICLES_JSON = DATA_DIR / "articles_extraits.json"

# Charge .env à la racine du projet (parent de backend/) si présent.
load_dotenv(BASE_DIR.parent / ".env")

# Services globaux (initialisés au démarrage)
vectorisation_svc = None
indexation_svc = None
recherche_svc = None
reponse_svc = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise les services au démarrage."""
    global vectorisation_svc, indexation_svc, recherche_svc, reponse_svc

    print("=" * 60)
    print("🚀 Démarrage du serveur RAG - Chatbot Juridique")
    print("=" * 60)

    # Charger les services nécessaires pour l'inférence
    vectorisation_svc = VectorisationService()
    indexation_svc = IndexationService(persist_dir=CHROMA_DIR)

    # Vérifier si la base est déjà indexée
    try:
        indexation_svc.charger_collection()
        print(f"✅ Base vectorielle chargée: {indexation_svc.collection.count()} chunks")
    except Exception:
        print("⚠️  Base vectorielle vide. Utilisez POST /api/ingest pour indexer le PDF.")

    recherche_svc = RechercheService(vectorisation_svc, indexation_svc)

    # Service de réponse LLM
    llm_provider = os.environ.get("LLM_PROVIDER", "local")
    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    reponse_svc = ReponseService(provider=llm_provider, api_key=api_key)

    print("=" * 60)
    print("✅ Serveur prêt!")
    print("=" * 60)

    yield

    print("Arrêt du serveur.")


app = FastAPI(
    title="RAG Chatbot Juridique – Code de la Famille du Sénégal",
    description="Système RAG à 6 services pour interroger le Code de la Famille sénégalais",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS pour le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir le PDF statiquement pour la visionneuse
if PDF_PATH.exists():
    app.mount("/pdf", StaticFiles(directory=str(PDF_PATH.parent)), name="pdf")


# --- Modèles Pydantic ---
class QuestionRequest(BaseModel):
    question: str
    top_k: int = 4


class ChatResponse(BaseModel):
    question: str
    reponse: str
    sources: list
    provider: str


# --- Endpoints ---

@app.post("/api/extract")
async def extraire():
    """Service 1: Extraction du PDF."""
    if not PDF_PATH.exists():
        raise HTTPException(status_code=404, detail="PDF non trouvé")

    service = ExtractionService(str(PDF_PATH))
    articles = service.extraire()
    service.sauvegarder_json(str(DATA_DIR / "articles_extraits.json"))

    return {
        "status": "ok",
        "nb_articles": len(articles),
        "articles": articles[:3],  # Aperçu
    }


@app.post("/api/segment")
async def segmenter():
    """Service 2: Segmentation des articles en chunks."""
    articles_path = DATA_DIR / "articles_extraits.json"
    if not articles_path.exists():
        raise HTTPException(status_code=400, detail="Exécutez d'abord /api/extract")

    with open(articles_path, "r", encoding="utf-8") as f:
        articles = json.load(f)

    service = SegmentationService()
    chunks = service.segmenter(articles)
    service.sauvegarder_json(chunks, str(DATA_DIR / "chunks.json"))

    return {
        "status": "ok",
        "nb_chunks": len(chunks),
        "chunks": chunks[:3],  # Aperçu
    }


@app.post("/api/vectorize")
async def vectoriser():
    """Service 3: Vectorisation des chunks."""
    chunks_path = DATA_DIR / "chunks.json"
    if not chunks_path.exists():
        raise HTTPException(status_code=400, detail="Exécutez d'abord /api/segment")

    with open(chunks_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    chunks = vectorisation_svc.vectoriser(chunks)

    # Sauvegarder avec embeddings
    with open(DATA_DIR / "chunks_vectorises.json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False)

    return {
        "status": "ok",
        "nb_chunks": len(chunks),
        "dimension": len(chunks[0]["embedding"]) if chunks else 0,
    }


@app.post("/api/index")
async def indexer():
    """Service 4: Indexation dans ChromaDB."""
    chunks_path = DATA_DIR / "chunks_vectorises.json"
    if not chunks_path.exists():
        raise HTTPException(status_code=400, detail="Exécutez d'abord /api/vectorize")

    with open(chunks_path, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    indexation_svc.creer_collection()
    indexation_svc.indexer(chunks)

    return {
        "status": "ok",
        "nb_indexed": indexation_svc.collection.count(),
    }


@app.post("/api/search")
async def rechercher(req: QuestionRequest):
    """Service 5: Recherche sémantique."""
    resultats = recherche_svc.rechercher(req.question, top_k=req.top_k)
    return {
        "question": req.question,
        "resultats": resultats,
    }


@app.post("/api/chat")
async def chat(req: QuestionRequest):
    """Service 6: Réponse complète (recherche + LLM)."""
    # Étape 1: Rechercher les articles pertinents
    articles = recherche_svc.rechercher(req.question, top_k=req.top_k)

    # Étape 2: Générer la réponse
    reponse = reponse_svc.generer_reponse(req.question, articles)

    return reponse


@app.post("/api/ingest")
async def ingestion_complete():
    """Pipeline complet: Extraction → Segmentation → Vectorisation → Indexation."""
    if not PDF_PATH.exists():
        raise HTTPException(status_code=404, detail="PDF non trouvé")

    # Service 1: Extraction
    extraction = ExtractionService(str(PDF_PATH))
    articles = extraction.extraire()
    extraction.sauvegarder_json(str(DATA_DIR / "articles_extraits.json"))

    # Service 2: Segmentation
    segmentation = SegmentationService()
    chunks = segmentation.segmenter(articles)
    segmentation.sauvegarder_json(chunks, str(DATA_DIR / "chunks.json"))

    # Service 3: Vectorisation
    chunks = vectorisation_svc.vectoriser(chunks)

    # Service 4: Indexation
    indexation_svc.creer_collection()
    indexation_svc.indexer(chunks)

    return {
        "status": "ok",
        "nb_articles": len(articles),
        "nb_chunks": len(chunks),
        "nb_indexed": indexation_svc.collection.count(),
        "message": "Pipeline d'ingestion terminé avec succès!",
    }


@app.get("/api/stats")
async def stats():
    """Retourne les statistiques de la base."""
    try:
        count = indexation_svc.collection.count()
    except Exception:
        count = 0
    return {
        "nb_chunks_indexes": count,
        "pdf_present": PDF_PATH.exists(),
        "llm_provider": reponse_svc.provider if reponse_svc else "N/A",
    }


@app.get("/api/articles/{id_article}")
async def article_complet(id_article: str):
    """Retourne le texte complet d'un article avec ses métadonnées hiérarchiques.
    Utilisé par le frontend pour afficher l'article cité avant d'ouvrir le PDF."""
    if not ARTICLES_JSON.exists():
        raise HTTPException(
            status_code=404,
            detail="Articles non extraits. Exécutez POST /api/ingest d'abord.",
        )
    with open(ARTICLES_JSON, "r", encoding="utf-8") as f:
        articles = json.load(f)
    for art in articles:
        if str(art.get("id_article")) == str(id_article):
            return art
    raise HTTPException(status_code=404, detail=f"Article {id_article} introuvable.")


# --- Frontend (SPA statique) ---
# Sert frontend/index.html sur "/" et tous les assets (app.js, index.css).
# Ce mount DOIT rester en dernier — il intercepte toutes les routes non-API.
# Avantage : pas besoin d'ouvrir index.html en file:// (qui pose des soucis
# de CORS/fetch sur certains navigateurs).
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
