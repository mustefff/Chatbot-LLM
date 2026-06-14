"""
Script d'ingestion complète
Exécute les Services 1→4 pour indexer le PDF en base vectorielle.
Usage : python3 ingest.py
"""

import sys
import os
import time

# Ajouter le dossier parent au path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from services.extraction import ExtractionService
from services.segmentation import SegmentationService
from services.vectorisation import VectorisationService
from services.indexation import IndexationService

# Chemins
PDF_PATH = os.path.join(os.path.dirname(__file__), "..", "CODE-DE-LA-FAMILLE.pdf")
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "backend", "data")


def main():
    print("=" * 60)
    print("🚀 PIPELINE D'INGESTION RAG")
    print("   Code de la Famille du Sénégal")
    print("=" * 60)

    start = time.time()

    # Service 1: Extraction
    print("\n📄 [1/4] EXTRACTION...")
    extraction = ExtractionService(PDF_PATH)
    articles = extraction.extraire()
    extraction.sauvegarder_json(os.path.join(DATA_DIR, "articles_extraits.json"))

    # Service 2: Segmentation
    print("\n✂️  [2/4] SEGMENTATION...")
    segmentation = SegmentationService(taille_max=500, overlap=75)
    chunks = segmentation.segmenter(articles)
    segmentation.sauvegarder_json(chunks, os.path.join(DATA_DIR, "chunks.json"))

    # Service 3: Vectorisation
    print("\n🧮 [3/4] VECTORISATION...")
    vectorisation = VectorisationService()
    chunks = vectorisation.vectoriser(chunks)

    # Service 4: Indexation
    print("\n📦 [4/4] INDEXATION...")
    indexation = IndexationService(persist_dir=os.path.join(DATA_DIR, "chroma_db"))
    indexation.creer_collection()
    indexation.indexer(chunks)

    elapsed = time.time() - start
    print("\n" + "=" * 60)
    print(f"✅ INGESTION TERMINÉE en {elapsed:.1f}s")
    print(f"   • {len(articles)} articles extraits")
    print(f"   • {len(chunks)} chunks créés")
    print(f"   • {indexation.collection.count()} chunks indexés")
    print("=" * 60)
    print("\nVous pouvez maintenant lancer le serveur :")
    print("  cd backend && python3 -m uvicorn main:app --reload --port 8000")


if __name__ == "__main__":
    main()
