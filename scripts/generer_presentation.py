"""
Génère une présentation PowerPoint académique du TP « Chatbot RAG –
Code de la famille sénégalais ».

Usage :
    python scripts/generer_presentation.py
"""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# --- Identité visuelle ---
COLOR_PRIMARY = RGBColor(0x1E, 0x3A, 0x8A)   # bleu marine académique
COLOR_ACCENT  = RGBColor(0x6C, 0x63, 0xFF)   # violet (cohérent frontend)
COLOR_DARK    = RGBColor(0x1F, 0x29, 0x37)
COLOR_LIGHT   = RGBColor(0xF3, 0xF4, 0xF6)
COLOR_TEXT    = RGBColor(0x11, 0x18, 0x27)
COLOR_MUTED   = RGBColor(0x6B, 0x72, 0x80)
COLOR_GREEN   = RGBColor(0x05, 0x96, 0x69)

FONT_TITLE = "Calibri"
FONT_BODY  = "Calibri"


# --------------- Helpers ---------------

def add_textbox(slide, left, top, width, height, text, *,
                font_size=18, bold=False, color=COLOR_TEXT, font=FONT_BODY,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, *, font_size=18,
                color=COLOR_TEXT, line_spacing=1.15):
    """Items = liste de str OU de (str, str) pour titre/sous-titre."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = line_spacing
        if isinstance(item, tuple):
            head, tail = item
            run = p.add_run()
            run.text = "• " + head + " "
            run.font.name = FONT_BODY
            run.font.size = Pt(font_size)
            run.font.bold = True
            run.font.color.rgb = COLOR_PRIMARY
            run2 = p.add_run()
            run2.text = tail
            run2.font.name = FONT_BODY
            run2.font.size = Pt(font_size)
            run2.font.color.rgb = color
        else:
            run = p.add_run()
            run.text = "• " + item
            run.font.name = FONT_BODY
            run.font.size = Pt(font_size)
            run.font.color.rgb = color
    return tb


def add_band(slide, color, top_in=0.0, height_in=0.6):
    """Bandeau horizontal coloré (header)."""
    band = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, Inches(top_in), slide_w, Inches(height_in)
    )
    band.fill.solid()
    band.fill.fore_color.rgb = color
    band.line.fill.background()
    return band


def add_footer(slide, page_num, total):
    """Bandeau de pied : titre court à gauche, numéro à droite."""
    line = slide.shapes.add_connector(1, Inches(0.5), Inches(7.0), Inches(12.83), Inches(7.0))
    line.line.color.rgb = COLOR_MUTED
    line.line.width = Pt(0.5)
    add_textbox(slide, Inches(0.5), Inches(7.05), Inches(8), Inches(0.3),
                "Chatbot RAG – Code de la famille sénégalais",
                font_size=10, color=COLOR_MUTED)
    add_textbox(slide, Inches(11.5), Inches(7.05), Inches(1.5), Inches(0.3),
                f"{page_num} / {total}", font_size=10, color=COLOR_MUTED,
                align=PP_ALIGN.RIGHT)


def add_title(slide, text, *, accent=False):
    """Titre principal en haut, avec barre d'accent à gauche."""
    add_band(slide, COLOR_PRIMARY if not accent else COLOR_ACCENT,
             top_in=0.0, height_in=0.05)
    # barre verticale
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.45), Inches(0.08), Inches(0.55)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = COLOR_ACCENT
    bar.line.fill.background()

    add_textbox(slide, Inches(0.75), Inches(0.4), Inches(12), Inches(0.7),
                text, font_size=30, bold=True, color=COLOR_PRIMARY,
                font=FONT_TITLE)


def add_section_label(slide, label):
    """Petite étiquette de section (au-dessus du titre)."""
    add_textbox(slide, Inches(0.75), Inches(0.15), Inches(8), Inches(0.3),
                label.upper(), font_size=11, bold=True, color=COLOR_ACCENT,
                font=FONT_TITLE)


def add_kpi_box(slide, left, top, w, h, value, label, color=COLOR_ACCENT):
    """Carte KPI avec une grosse valeur + libellé."""
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, w, h)
    box.fill.solid()
    box.fill.fore_color.rgb = COLOR_LIGHT
    box.line.color.rgb = color
    box.line.width = Pt(1.25)

    # Valeur
    tf = box.text_frame
    tf.margin_left = Inches(0.15)
    tf.margin_right = Inches(0.15)
    tf.margin_top = Inches(0.15)
    tf.margin_bottom = Inches(0.05)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = value
    r.font.size = Pt(34)
    r.font.bold = True
    r.font.color.rgb = color

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = label
    r2.font.size = Pt(11)
    r2.font.color.rgb = COLOR_DARK


# --------------- Construction ---------------

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
slide_w = prs.slide_width
slide_h = prs.slide_height

blank = prs.slide_layouts[6]


# --- Slide 1 : Page de garde ---
def build_cover():
    s = prs.slides.add_slide(blank)
    # Fond bleu marine plein
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, slide_w, slide_h)
    bg.fill.solid(); bg.fill.fore_color.rgb = COLOR_PRIMARY
    bg.line.fill.background()

    # Bande accent en bas
    accent = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                0, Inches(6.5), slide_w, Inches(1.0))
    accent.fill.solid(); accent.fill.fore_color.rgb = COLOR_ACCENT
    accent.line.fill.background()

    # Etiquette
    add_textbox(s, Inches(1), Inches(1.0), Inches(11), Inches(0.5),
                "TP DE FIN DE MODULE — INTELLIGENCE ARTIFICIELLE",
                font_size=14, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF),
                font=FONT_TITLE)

    # Titre
    add_textbox(s, Inches(1), Inches(2.0), Inches(11.3), Inches(1.5),
                "Chatbot juridique RAG",
                font_size=54, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF),
                font=FONT_TITLE)
    add_textbox(s, Inches(1), Inches(3.3), Inches(11.3), Inches(1.0),
                "sur le Code de la famille du Sénégal",
                font_size=28, color=RGBColor(0xCB, 0xD5, 0xE1),
                font=FONT_TITLE)

    # Sous-bloc infos
    add_textbox(s, Inches(1), Inches(4.7), Inches(11), Inches(0.4),
                "Pipeline 6 services — Extraction · Segmentation · Vectorisation · Indexation · Recherche · Génération",
                font_size=14, color=RGBColor(0xCB, 0xD5, 0xE1))

    # Bandeau bas
    add_textbox(s, Inches(1), Inches(6.7), Inches(11), Inches(0.6),
                "DITI5 — Année académique 2025–2026   |   Enseignant : M. Assane BA",
                font_size=14, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))


# --- Slide générique avec titre + contenu (helper) ---
def new_slide(title, section=None):
    s = prs.slides.add_slide(blank)
    if section:
        add_section_label(s, section)
    add_title(s, title)
    return s


# --- Slide 2 : Plan ---
def build_plan():
    s = new_slide("Plan de la présentation", section="Sommaire")
    items = [
        ("1.", "Contexte et problématique"),
        ("2.", "Qu'est-ce que le RAG ?"),
        ("3.", "Architecture globale en 6 services"),
        ("4.", "Phase d'ingestion (services 1 → 4)"),
        ("5.", "Phase d'inférence (services 5 → 6)"),
        ("6.", "Stack technique et choix d'implémentation"),
        ("7.", "Interface utilisateur et expérience"),
        ("8.", "Résultats, sécurité, traçabilité"),
        ("9.", "Difficultés rencontrées et solutions"),
        ("10.", "Perspectives et conclusion"),
    ]
    # 2 colonnes
    for i, (num, label) in enumerate(items[:5]):
        top = Inches(1.5 + i * 0.8)
        add_textbox(s, Inches(1.0), top, Inches(0.6), Inches(0.6),
                    num, font_size=24, bold=True, color=COLOR_ACCENT)
        add_textbox(s, Inches(1.6), top + Inches(0.07), Inches(5), Inches(0.6),
                    label, font_size=18, color=COLOR_TEXT)
    for i, (num, label) in enumerate(items[5:]):
        top = Inches(1.5 + i * 0.8)
        add_textbox(s, Inches(7.0), top, Inches(0.7), Inches(0.6),
                    num, font_size=24, bold=True, color=COLOR_ACCENT)
        add_textbox(s, Inches(7.7), top + Inches(0.07), Inches(5), Inches(0.6),
                    label, font_size=18, color=COLOR_TEXT)


# --- Slide 3 : Contexte ---
def build_contexte():
    s = new_slide("Contexte et problématique", section="1 — Introduction")

    add_textbox(s, Inches(0.75), Inches(1.4), Inches(11.8), Inches(0.5),
                "Le Code de la famille sénégalais : un document juridique dense, peu accessible",
                font_size=18, bold=True, color=COLOR_DARK)
    add_bullets(s, Inches(1.0), Inches(2.0), Inches(11.5), Inches(1.5), [
        "109 pages, 854 articles, organisés en Livres / Titres / Chapitres / Sections",
        "Recherche manuelle longue et imprécise pour un citoyen ou un praticien non-expert",
        "Le moteur de recherche du PDF (Ctrl-F) cherche par mots-clés, pas par intention",
    ], font_size=15)

    add_textbox(s, Inches(0.75), Inches(4.0), Inches(11.8), Inches(0.5),
                "Question de recherche",
                font_size=18, bold=True, color=COLOR_DARK)
    add_textbox(s, Inches(1.0), Inches(4.55), Inches(11.5), Inches(1.5),
                "Comment construire un assistant conversationnel qui réponde à une question "
                "en langage naturel à partir du Code, en citant systématiquement la source "
                "(numéro d'article + page) et en permettant la vérification dans le PDF ?",
                font_size=15, color=COLOR_TEXT)

    add_textbox(s, Inches(0.75), Inches(6.1), Inches(11.8), Inches(0.5),
                "→ Réponse : un pipeline RAG (Retrieval-Augmented Generation) en 6 services.",
                font_size=15, bold=True, color=COLOR_ACCENT)


# --- Slide 4 : RAG c'est quoi ---
def build_rag():
    s = new_slide("Qu'est-ce que le RAG ?", section="2 — Notion clé")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Retrieval-Augmented Generation",
                font_size=20, bold=True, color=COLOR_DARK)
    add_textbox(s, Inches(0.75), Inches(1.85), Inches(11.8), Inches(0.5),
                "Combiner recherche d'information et génération naturelle pour répondre à partir d'un corpus contrôlé.",
                font_size=14, color=COLOR_MUTED)

    # 3 cartes : sans RAG / avec RAG / bénéfice
    cards = [
        ("LLM seul",
         "Peut halluciner.\nConnaissances figées.\nAucune source vérifiable.",
         RGBColor(0xEF, 0x44, 0x44)),
        ("RAG",
         "Récupère les passages pertinents AVANT de répondre.\nLe LLM travaille sur du contexte fourni.",
         COLOR_ACCENT),
        ("Bénéfice juridique",
         "Citation traçable obligatoire.\nMise à jour possible sans réentraîner.\nMode 100% local possible.",
         COLOR_GREEN),
    ]
    for i, (head, body, color) in enumerate(cards):
        left = Inches(0.75 + i * 4.2)
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  left, Inches(2.7), Inches(4.0), Inches(3.5))
        card.fill.solid(); card.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        card.line.color.rgb = color; card.line.width = Pt(1.5)
        tf = card.text_frame
        tf.margin_left = Inches(0.25); tf.margin_right = Inches(0.25)
        tf.margin_top = Inches(0.25)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = head
        r.font.size = Pt(20); r.font.bold = True; r.font.color.rgb = color
        for line in body.split("\n"):
            p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.LEFT
            p2.space_before = Pt(6)
            r2 = p2.add_run(); r2.text = "  " + line
            r2.font.size = Pt(13); r2.font.color.rgb = COLOR_TEXT


# --- Slide 5 : Architecture 6 services ---
def build_architecture():
    s = new_slide("Architecture en 6 services", section="3 — Vue d'ensemble")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Deux phases distinctes : ingestion (offline) et inférence (par question)",
                font_size=15, color=COLOR_MUTED)

    # Bandeau Phase 1
    band1 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(2.0),
                               Inches(11.8), Inches(0.4))
    band1.fill.solid(); band1.fill.fore_color.rgb = COLOR_PRIMARY
    band1.line.fill.background()
    add_textbox(s, Inches(1.0), Inches(2.03), Inches(11), Inches(0.35),
                "PHASE 1 — Ingestion (une seule fois)",
                font_size=13, bold=True, color=RGBColor(255, 255, 255))

    s1 = [("1", "Extraction", "PDF → articles\n+ hiérarchie"),
          ("2", "Segmentation", "Articles\n→ chunks"),
          ("3", "Vectorisation", "Chunks\n→ embeddings"),
          ("4", "Indexation", "Chunks vectorisés\n→ ChromaDB")]
    for i, (num, name, desc) in enumerate(s1):
        left = Inches(0.75 + i * 3.0)
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  left, Inches(2.55), Inches(2.7), Inches(1.5))
        card.fill.solid(); card.fill.fore_color.rgb = COLOR_LIGHT
        card.line.color.rgb = COLOR_PRIMARY; card.line.width = Pt(1)
        tf = card.text_frame; tf.margin_left = Inches(0.15); tf.margin_top = Inches(0.1)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = f"Service {num}"
        r.font.size = Pt(10); r.font.bold = True; r.font.color.rgb = COLOR_ACCENT
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.LEFT
        r2 = p2.add_run(); r2.text = name
        r2.font.size = Pt(15); r2.font.bold = True; r2.font.color.rgb = COLOR_PRIMARY
        for line in desc.split("\n"):
            p3 = tf.add_paragraph(); p3.alignment = PP_ALIGN.LEFT
            r3 = p3.add_run(); r3.text = line
            r3.font.size = Pt(10); r3.font.color.rgb = COLOR_TEXT

    # Bandeau Phase 2
    band2 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(4.5),
                               Inches(11.8), Inches(0.4))
    band2.fill.solid(); band2.fill.fore_color.rgb = COLOR_ACCENT
    band2.line.fill.background()
    add_textbox(s, Inches(1.0), Inches(4.53), Inches(11), Inches(0.35),
                "PHASE 2 — Inférence (à chaque question)",
                font_size=13, bold=True, color=RGBColor(255, 255, 255))

    s2 = [("5", "Recherche", "Question → top-k\narticles pertinents"),
          ("6", "Génération", "Articles → réponse\nsynthétisée + sources")]
    for i, (num, name, desc) in enumerate(s2):
        left = Inches(2.0 + i * 5.0)
        card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  left, Inches(5.05), Inches(4.3), Inches(1.5))
        card.fill.solid(); card.fill.fore_color.rgb = COLOR_LIGHT
        card.line.color.rgb = COLOR_ACCENT; card.line.width = Pt(1)
        tf = card.text_frame; tf.margin_left = Inches(0.15); tf.margin_top = Inches(0.1)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = f"Service {num}"
        r.font.size = Pt(10); r.font.bold = True; r.font.color.rgb = COLOR_ACCENT
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.LEFT
        r2 = p2.add_run(); r2.text = name
        r2.font.size = Pt(15); r2.font.bold = True; r2.font.color.rgb = COLOR_PRIMARY
        for line in desc.split("\n"):
            p3 = tf.add_paragraph(); p3.alignment = PP_ALIGN.LEFT
            r3 = p3.add_run(); r3.text = line
            r3.font.size = Pt(10); r3.font.color.rgb = COLOR_TEXT


# --- Slide 6 : Service 1 Extraction ---
def build_extraction():
    s = new_slide("Service 1 — Extraction du PDF", section="4 — Ingestion")

    add_bullets(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(2.0), [
        ("Entrée :", "CODE-DE-LA-FAMILLE.pdf (109 pages, 2 colonnes étroites)"),
        ("Sortie :", "articles_extraits.json — 852 articles structurés"),
        ("Outil :", "PyMuPDF (fitz) en lecture page par page, puis reconstruction d'un flux continu"),
    ], font_size=15)

    add_textbox(s, Inches(0.75), Inches(3.4), Inches(11.8), Inches(0.5),
                "Difficultés résolues",
                font_size=18, bold=True, color=COLOR_DARK)
    add_bullets(s, Inches(1.0), Inches(3.95), Inches(11.5), Inches(3), [
        ("Découpage cross-page :", "le buffer d'article courant n'est jamais réinitialisé entre pages — un article qui commence p.23 et finit p.24 reste un seul chunk."),
        ("Détection hiérarchique :", "regex sur LIVRE / TITRE / CHAPITRE / SECTION ; chaque article hérite du contexte courant comme métadonnée."),
        ("Nettoyage :", "en-têtes répétés (« Sénégalais », « CODE DE LA FAMILLE »), numéros de page isolés, césures `mot-\\nsuite` recollées."),
        ("Saut de la TDM :", "détection de la première occurrence de « Article premier » pour ignorer les pages 1–6."),
    ], font_size=13)


# --- Slide 7 : Service 2 Segmentation ---
def build_segmentation():
    s = new_slide("Service 2 — Segmentation en chunks", section="4 — Ingestion")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Stratégie : 1 article = 1 chunk, sauf si trop long",
                font_size=18, bold=True, color=COLOR_DARK)

    add_bullets(s, Inches(1.0), Inches(1.95), Inches(11.5), Inches(2.5), [
        ("Seuil :", "500 mots maximum par chunk (≈ taille d'attention confortable pour un embedder MiniLM)."),
        ("Découpe :", "aux frontières de phrases (regex (?<=[.;])\\s+) — jamais au milieu d'un mot."),
        ("Recouvrement :", "75 mots d'overlap entre sous-chunks → préserve le sens aux jointures."),
        ("Héritage métadonnées :", "chaque chunk porte id_article, titre, livre, chapitre, section, page_debut, page_fin."),
    ], font_size=14)

    # KPI sur la sortie
    add_textbox(s, Inches(0.75), Inches(5.0), Inches(11.8), Inches(0.5),
                "Sortie sur notre PDF",
                font_size=15, bold=True, color=COLOR_DARK)
    add_kpi_box(s, Inches(0.75), Inches(5.6), Inches(3.5), Inches(1.4),
                "853", "chunks générés depuis 852 articles", COLOR_ACCENT)
    add_kpi_box(s, Inches(4.5), Inches(5.6), Inches(3.5), Inches(1.4),
                "1", "seul article > 500 mots", COLOR_PRIMARY)
    add_kpi_box(s, Inches(8.25), Inches(5.6), Inches(4.3), Inches(1.4),
                "≈ 100 %", "chunks = 1 article (lisibilité maximale)", COLOR_GREEN)


# --- Slide 8 : Service 3 Vectorisation ---
def build_vectorisation():
    s = new_slide("Service 3 — Vectorisation sémantique", section="4 — Ingestion")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Modèle : paraphrase-multilingual-MiniLM-L12-v2 (sentence-transformers)",
                font_size=18, bold=True, color=COLOR_DARK)

    add_bullets(s, Inches(1.0), Inches(1.95), Inches(11.5), Inches(3.0), [
        ("Pourquoi multilingue :", "le Code cite des termes en wolof et en arabe translittéré (mariage coutumier, dot, etc.)."),
        ("Pourquoi MiniLM :", "léger (~120 Mo), 384 dimensions, suffisant pour 853 chunks — pas besoin d'un modèle massif."),
        ("Normalisation :", "produit scalaire = similarité cosinus → calcul direct, pas de norm() à chaque requête."),
        ("Calcul :", "853 chunks × 384 dimensions, en CPU, en quelques secondes après le cache du modèle."),
    ], font_size=14)

    # Encadré
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                             Inches(0.75), Inches(5.5), Inches(11.8), Inches(1.4))
    box.fill.solid(); box.fill.fore_color.rgb = COLOR_LIGHT
    box.line.color.rgb = COLOR_ACCENT
    add_textbox(s, Inches(1.0), Inches(5.65), Inches(11.4), Inches(0.5),
                "Intuition à retenir",
                font_size=13, bold=True, color=COLOR_ACCENT)
    add_textbox(s, Inches(1.0), Inches(6.05), Inches(11.4), Inches(0.8),
                "« âge du mariage » et « conditions d'âge pour se marier » ne partagent presque "
                "aucun mot mais leurs vecteurs sont quasi colinéaires — c'est ce que la recherche "
                "lexicale (Ctrl-F) est incapable de faire.",
                font_size=13, color=COLOR_TEXT)


# --- Slide 9 : Service 4 Indexation ---
def build_indexation():
    s = new_slide("Service 4 — Indexation ChromaDB", section="4 — Ingestion")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Base vectorielle embarquée, persistante sur disque",
                font_size=18, bold=True, color=COLOR_DARK)

    add_bullets(s, Inches(1.0), Inches(1.95), Inches(11.5), Inches(3.0), [
        ("ChromaDB :", "client Python, persistance dans backend/data/chroma_db (HNSW + métadonnées)."),
        ("Espace de similarité :", "hnsw:space = cosine — cohérent avec la normalisation des vecteurs en amont."),
        ("Métadonnées indexées :", "id_article, titre, livre, chapitre, section, pages — disponibles pour filtrage futur."),
        ("Pourquoi pas FAISS :", "853 vecteurs ne justifient pas la complexité ; ChromaDB offre stockage + recherche en un seul package."),
    ], font_size=14)

    add_textbox(s, Inches(0.75), Inches(5.4), Inches(11.8), Inches(0.5),
                "Pipeline complet (services 1–4) reproductible en une commande",
                font_size=15, bold=True, color=COLOR_DARK)
    code = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                              Inches(0.75), Inches(5.9), Inches(11.8), Inches(0.9))
    code.fill.solid(); code.fill.fore_color.rgb = COLOR_DARK
    code.line.fill.background()
    add_textbox(s, Inches(1.0), Inches(6.0), Inches(11.4), Inches(0.7),
                "python scripts/ingest.py     # ≈ 2 minutes la première fois (téléchargement du modèle)",
                font_size=14, color=RGBColor(0xE5, 0xE7, 0xEB), font="Consolas")


# --- Slide 10 : Service 5 Recherche ---
def build_recherche():
    s = new_slide("Service 5 — Recherche sémantique", section="5 — Inférence")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Encodage de la question puis k-NN sur la base vectorielle",
                font_size=18, bold=True, color=COLOR_DARK)

    add_bullets(s, Inches(1.0), Inches(1.95), Inches(11.5), Inches(3.0), [
        ("Encodage :", "la question utilise le MÊME modèle que les chunks — invariant non négociable."),
        ("Top-k :", "k = 4 par défaut, configurable par l'utilisateur (1 à 10)."),
        ("Score :", "similarité cosinus dans [0, 1] ; affichée en pourcentage à l'utilisateur."),
        ("Sortie :", "liste triée d'articles avec texte, métadonnées hiérarchiques et page exacte."),
    ], font_size=14)

    # Exemple
    add_textbox(s, Inches(0.75), Inches(5.3), Inches(11.8), Inches(0.5),
                "Exemple de retour",
                font_size=15, bold=True, color=COLOR_DARK)
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                             Inches(0.75), Inches(5.8), Inches(11.8), Inches(1.1))
    box.fill.solid(); box.fill.fore_color.rgb = COLOR_LIGHT
    box.line.color.rgb = COLOR_ACCENT
    tf = box.text_frame
    tf.margin_left = Inches(0.2); tf.margin_top = Inches(0.1)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = "Q : « À quel âge minimum peut-on se marier ? »"
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = COLOR_DARK
    for s_text in [
        "→ Art. 111 « Sexe et âge »            score 0.73   p. 22",
        "→ Art. 103 « Conditions de fond »      score 0.72   p. 21",
        "→ Art. 108 « Consentement des époux »  score 0.64   p. 21",
    ]:
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.LEFT
        r2 = p2.add_run(); r2.text = s_text
        r2.font.size = Pt(12); r2.font.name = "Consolas"; r2.font.color.rgb = COLOR_TEXT


# --- Slide 11 : Service 6 Génération LLM ---
def build_generation():
    s = new_slide("Service 6 — Génération de réponse", section="5 — Inférence")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Prompt contraint au contexte, support multi-provider",
                font_size=18, bold=True, color=COLOR_DARK)

    add_bullets(s, Inches(0.75), Inches(1.95), Inches(11.8), Inches(2.0), [
        ("System prompt :", "« Réponds UNIQUEMENT à partir des articles fournis. Cite-les. Si la réponse n'y est pas, dis-le. »"),
        ("Température :", "0.2 — on cherche la précision juridique, pas la créativité."),
        ("Mode local :", "fallback déterministe sans LLM → retourne les articles bruts, traçable à 100 %."),
    ], font_size=14)

    # Tableau providers
    add_textbox(s, Inches(0.75), Inches(4.05), Inches(11.8), Inches(0.5),
                "Providers supportés",
                font_size=15, bold=True, color=COLOR_DARK)
    providers = [
        ("local",  "Aucun appel externe", "Articles bruts surlignés", "Démo offline"),
        ("groq",   "Cloud gratuit",        "Llama 3.3 70B",            "Réponse synthétique rapide"),
        ("ollama", "100 % local",          "qwen / deepseek",          "Souveraineté des données"),
        ("openai", "Cloud payant",         "GPT-4",                    "Qualité maximale"),
        ("gemini", "Cloud gratuit",        "Gemini 1.5 Flash",         "Alternative à Groq"),
    ]
    headers = ["Provider", "Type", "Modèle par défaut", "Usage cible"]
    top = Inches(4.6)
    col_widths = [Inches(1.4), Inches(2.5), Inches(3.6), Inches(4.3)]
    lefts = [Inches(0.75)]
    for w in col_widths[:-1]:
        lefts.append(lefts[-1] + w)
    # header
    for i, h in enumerate(headers):
        tb = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, lefts[i], top, col_widths[i], Inches(0.4))
        tb.fill.solid(); tb.fill.fore_color.rgb = COLOR_PRIMARY
        tb.line.color.rgb = COLOR_PRIMARY
        tf = tb.text_frame
        tf.margin_left = Inches(0.1); tf.margin_top = Inches(0.05)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = h
        r.font.size = Pt(11); r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # rows
    for ri, row in enumerate(providers):
        row_top = top + Inches(0.4 + ri * 0.35)
        fill_color = COLOR_LIGHT if ri % 2 == 0 else RGBColor(0xFF, 0xFF, 0xFF)
        for i, v in enumerate(row):
            tb = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, lefts[i], row_top, col_widths[i], Inches(0.35))
            tb.fill.solid(); tb.fill.fore_color.rgb = fill_color
            tb.line.color.rgb = RGBColor(0xE5, 0xE7, 0xEB)
            tf = tb.text_frame
            tf.margin_left = Inches(0.1); tf.margin_top = Inches(0.03)
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
            r = p.add_run(); r.text = v
            r.font.size = Pt(10); r.font.color.rgb = COLOR_TEXT
            if i == 0: r.font.bold = True


# --- Slide 12 : Stack technique ---
def build_stack():
    s = new_slide("Stack technique", section="6 — Choix d'implémentation")

    stacks = [
        ("Backend",       "Python 3.12 · FastAPI · Uvicorn", COLOR_PRIMARY),
        ("Extraction",    "PyMuPDF (fitz)",                  COLOR_ACCENT),
        ("Embeddings",    "sentence-transformers MiniLM L12 (multilingue, 384 dim)", COLOR_ACCENT),
        ("Base vectorielle", "ChromaDB (HNSW persistant)",   COLOR_ACCENT),
        ("LLM",           "Groq / Ollama / OpenAI / Gemini / local", COLOR_PRIMARY),
        ("Frontend",      "HTML + CSS + JavaScript vanilla (zéro build, zéro CDN)", COLOR_PRIMARY),
        ("Conteneurisation", "Docker Compose (backend + Nginx)", COLOR_GREEN),
        ("Config",        "python-dotenv (.env, gitignored)", COLOR_GREEN),
    ]
    for i, (label, value, color) in enumerate(stacks):
        top = Inches(1.4 + i * 0.65)
        bullet = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                    Inches(0.8), top + Inches(0.15), Inches(0.2), Inches(0.2))
        bullet.fill.solid(); bullet.fill.fore_color.rgb = color
        bullet.line.fill.background()
        add_textbox(s, Inches(1.15), top + Inches(0.05), Inches(3.0), Inches(0.5),
                    label, font_size=15, bold=True, color=color)
        add_textbox(s, Inches(4.3), top + Inches(0.05), Inches(8.5), Inches(0.5),
                    value, font_size=15, color=COLOR_TEXT)


# --- Slide 13 : Interface utilisateur ---
def build_ui():
    s = new_slide("Interface utilisateur", section="7 — Expérience")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "SPA minimaliste : zone de chat, sources expandables, visionneuse PDF intégrée",
                font_size=15, color=COLOR_DARK)

    # Maquette schématique (3 zones)
    # Sidebar
    sb = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                            Inches(0.75), Inches(2.0), Inches(2.8), Inches(4.8))
    sb.fill.solid(); sb.fill.fore_color.rgb = RGBColor(0x1A, 0x1D, 0x27)
    sb.line.fill.background()
    add_textbox(s, Inches(0.95), Inches(2.15), Inches(2.5), Inches(0.4),
                "Sidebar", font_size=12, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    add_textbox(s, Inches(0.95), Inches(2.55), Inches(2.5), Inches(3.5),
                "Exemples de questions\nStatistiques (n° chunks, provider)\nNouvelle conversation",
                font_size=11, color=RGBColor(0xCB, 0xD5, 0xE1))

    # Chat
    chat = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                              Inches(3.75), Inches(2.0), Inches(5.3), Inches(4.8))
    chat.fill.solid(); chat.fill.fore_color.rgb = RGBColor(0x25, 0x28, 0x36)
    chat.line.fill.background()
    add_textbox(s, Inches(3.95), Inches(2.15), Inches(5.0), Inches(0.4),
                "Zone de chat", font_size=12, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    add_textbox(s, Inches(3.95), Inches(2.55), Inches(5.0), Inches(3.8),
                "Réponse en langage naturel\n\nSources (cartes expandables)\n  ▸ Art. N – Titre  | Page X | %\n  ▸ Texte intégral surligné\n  ▸ Bouton « Voir dans le PDF »",
                font_size=11, color=RGBColor(0xCB, 0xD5, 0xE1))

    # PDF
    pdf = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                             Inches(9.25), Inches(2.0), Inches(3.3), Inches(4.8))
    pdf.fill.solid(); pdf.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    pdf.line.color.rgb = COLOR_PRIMARY; pdf.line.width = Pt(1.5)
    add_textbox(s, Inches(9.45), Inches(2.15), Inches(3.0), Inches(0.4),
                "Visionneuse PDF", font_size=12, bold=True, color=COLOR_PRIMARY)
    add_textbox(s, Inches(9.45), Inches(2.55), Inches(3.0), Inches(3.8),
                "Ouverture directe à la\npage exacte de l'article\n(via iframe + #page=N)",
                font_size=11, color=COLOR_TEXT)


# --- Slide 14 : Démo flow ---
def build_flow():
    s = new_slide("Parcours utilisateur de bout en bout", section="7 — Expérience")

    steps = [
        ("①", "L'utilisateur tape\nune question en français"),
        ("②", "Question encodée\n+ top-4 articles"),
        ("③", "Réponse synthétisée\npar le LLM"),
        ("④", "Sources affichées\n(cartes cliquables)"),
        ("⑤", "Clic source →\ntexte + surlignage"),
        ("⑥", "Clic « Voir PDF »\n→ page exacte"),
    ]
    for i, (num, label) in enumerate(steps):
        col = i % 3
        row = i // 3
        left = Inches(0.85 + col * 4.2)
        top = Inches(1.8 + row * 2.5)
        circle = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                    left, top, Inches(0.9), Inches(0.9))
        circle.fill.solid(); circle.fill.fore_color.rgb = COLOR_ACCENT
        circle.line.fill.background()
        tf = circle.text_frame
        tf.margin_top = Inches(0.05)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = num
        r.font.size = Pt(28); r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        add_textbox(s, left + Inches(1.1), top + Inches(0.1), Inches(3.0), Inches(1.5),
                    label, font_size=13, color=COLOR_TEXT)


# --- Slide 15 : Résultats ---
def build_resultats():
    s = new_slide("Résultats quantitatifs", section="8 — Évaluation")

    kpis = [
        ("852", "articles extraits", COLOR_PRIMARY),
        ("853", "chunks indexés",    COLOR_ACCENT),
        ("384", "dim. par vecteur",  COLOR_ACCENT),
        ("≈ 2 min", "ingestion totale", COLOR_GREEN),
        ("< 200 ms", "recherche\nsémantique par requête", COLOR_GREEN),
        ("100 %", "des réponses\ncitent leurs sources", COLOR_PRIMARY),
    ]
    for i, (val, label, color) in enumerate(kpis):
        col = i % 3
        row = i // 3
        left = Inches(0.85 + col * 4.2)
        top = Inches(1.6 + row * 2.5)
        add_kpi_box(s, left, top, Inches(3.8), Inches(2.0), val, label, color)


# --- Slide 16 : Sécurité & Traçabilité ---
def build_securite():
    s = new_slide("Sécurité, traçabilité, hallucinations", section="8 — Évaluation")

    add_textbox(s, Inches(0.75), Inches(1.3), Inches(11.8), Inches(0.5),
                "Une réponse juridique n'a de valeur que si elle est vérifiable",
                font_size=18, bold=True, color=COLOR_DARK)

    add_bullets(s, Inches(0.75), Inches(2.0), Inches(11.8), Inches(4.5), [
        ("Prompt contraint :", "le LLM ne peut citer que les articles fournis par la recherche ; aucune connaissance externe injectée."),
        ("Citation obligatoire :", "chaque réponse expose les sources (id, titre, page) → l'utilisateur peut tout vérifier."),
        ("Mode local :", "si la confiance LLM est insuffisante, on bascule en mode déterministe qui retourne les articles tels quels."),
        ("Frontend DOM-safe :", "tout le contenu utilisateur passe par textContent / createElement — pas d'innerHTML sur les données."),
        ("CORS minimal :", "API et frontend servis par la même origine pour éviter l'exposition publique."),
        ("Secrets isolés :", ".env gitignored, lu par python-dotenv ; aucune clé en clair dans le code source."),
    ], font_size=13)


# --- Slide 17 : Difficultés ---
def build_difficultes():
    s = new_slide("Difficultés rencontrées et solutions", section="9 — Retour d'expérience")

    diffs = [
        ("Découpage cross-page",
         "Les articles à cheval sur deux pages se cassaient en deux chunks distincts.",
         "Buffer d'article maintenu à travers les pages, lecture flux continu."),
        ("PDF en 2 colonnes étroites",
         "L'ordre par défaut de PyMuPDF mélangeait les colonnes.",
         "Lecture page par page + reconstruction d'un flux ligne par ligne."),
        ("Modèles Groq dépréciés",
         "llama3-8b-8192 et llama3-70b-8192 retournaient 404.",
         "Bascule sur llama-3.3-70b-versatile, modèle configurable via GROQ_MODEL."),
        ("Clé API révoquée automatiquement",
         "Groq scanne les fuites publiques et révoque les clés exposées.",
         "Documentation explicite + support Ollama 100 % local en parallèle."),
        ("Encodage Windows cp1252",
         "Les print() avec emojis crashaient avec UnicodeEncodeError.",
         "PYTHONUTF8=1 / PYTHONIOENCODING=utf-8 forcés au démarrage."),
    ]
    for i, (titre, pb, sol) in enumerate(diffs):
        top = Inches(1.35 + i * 1.05)
        # bandeau titre
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 Inches(0.75), top, Inches(0.15), Inches(1.0))
        bar.fill.solid(); bar.fill.fore_color.rgb = COLOR_ACCENT
        bar.line.fill.background()
        add_textbox(s, Inches(1.0), top - Inches(0.05), Inches(11), Inches(0.4),
                    titre, font_size=13, bold=True, color=COLOR_PRIMARY)
        add_textbox(s, Inches(1.0), top + Inches(0.3), Inches(11), Inches(0.35),
                    "Problème : " + pb,
                    font_size=11, color=COLOR_MUTED)
        add_textbox(s, Inches(1.0), top + Inches(0.6), Inches(11), Inches(0.35),
                    "Solution : " + sol,
                    font_size=11, bold=True, color=COLOR_GREEN)


# --- Slide 18 : Perspectives ---
def build_perspectives():
    s = new_slide("Perspectives d'amélioration", section="10 — Conclusion")

    perspectives = [
        ("Reranking", "Ajouter un cross-encoder pour réordonner les top-20 → top-4."),
        ("Filtrage par métadonnées", "Restreindre une recherche à un Livre ou Chapitre spécifique."),
        ("Conversation multi-tours", "Mémoriser l'historique pour les questions de suivi."),
        ("Évaluation automatisée", "Jeu de Q/R de référence (RAGAS) pour mesurer la qualité dans le temps."),
        ("Surlignage in-PDF", "Ouvrir le PDF avec les passages exacts surlignés (annotations PDF)."),
        ("Mode vocal", "Whisper + TTS pour un usage accessible (illetrisme, langues vernaculaires)."),
        ("Multi-codes", "Étendre à d'autres codes juridiques (commerce, pénal) avec le même pipeline."),
    ]
    for i, (titre, desc) in enumerate(perspectives):
        top = Inches(1.4 + i * 0.7)
        bullet = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                    Inches(0.85), top + Inches(0.18), Inches(0.18), Inches(0.18))
        bullet.fill.solid(); bullet.fill.fore_color.rgb = COLOR_ACCENT
        bullet.line.fill.background()
        add_textbox(s, Inches(1.2), top + Inches(0.05), Inches(3.5), Inches(0.5),
                    titre, font_size=14, bold=True, color=COLOR_PRIMARY)
        add_textbox(s, Inches(4.7), top + Inches(0.05), Inches(8.0), Inches(0.5),
                    desc, font_size=13, color=COLOR_TEXT)


# --- Slide 19 : Conclusion ---
def build_conclusion():
    s = new_slide("Conclusion", section="10 — Conclusion")

    add_textbox(s, Inches(0.75), Inches(1.4), Inches(11.8), Inches(0.6),
                "Ce qu'on a démontré",
                font_size=22, bold=True, color=COLOR_DARK)

    add_bullets(s, Inches(0.75), Inches(2.1), Inches(11.8), Inches(2.5), [
        "Un pipeline RAG complet en 6 services modulaires, reproductible en 2 minutes",
        "Une extraction qui respecte la structure hiérarchique du Code (et pas seulement le texte)",
        "Une interface utilisateur traçable : chaque réponse est cliquable jusqu'au PDF",
        "Une architecture multi-provider qui passe de Groq cloud à Ollama local sans toucher au code",
    ], font_size=15)

    # Encadré final
    box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                             Inches(0.75), Inches(5.2), Inches(11.8), Inches(1.6))
    box.fill.solid(); box.fill.fore_color.rgb = COLOR_PRIMARY
    box.line.fill.background()
    add_textbox(s, Inches(1.0), Inches(5.45), Inches(11.4), Inches(0.6),
                "À retenir",
                font_size=14, bold=True, color=RGBColor(0xCB, 0xD5, 0xE1))
    add_textbox(s, Inches(1.0), Inches(5.85), Inches(11.4), Inches(0.9),
                "Le RAG transforme un document figé en interface conversationnelle "
                "vérifiable — l'IA ne remplace pas le texte juridique, elle en facilite l'accès.",
                font_size=16, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))


# --- Slide 20 : Merci ---
def build_thanks():
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, slide_w, slide_h)
    bg.fill.solid(); bg.fill.fore_color.rgb = COLOR_PRIMARY
    bg.line.fill.background()

    accent = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                0, Inches(6.5), slide_w, Inches(1.0))
    accent.fill.solid(); accent.fill.fore_color.rgb = COLOR_ACCENT
    accent.line.fill.background()

    add_textbox(s, Inches(1), Inches(2.5), Inches(11.3), Inches(1.5),
                "Merci pour votre attention",
                font_size=56, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF),
                align=PP_ALIGN.CENTER)
    add_textbox(s, Inches(1), Inches(4.0), Inches(11.3), Inches(0.7),
                "Questions et discussion",
                font_size=22, color=RGBColor(0xCB, 0xD5, 0xE1),
                align=PP_ALIGN.CENTER)

    add_textbox(s, Inches(1), Inches(6.7), Inches(11.3), Inches(0.6),
                "DITI5 — Année académique 2025–2026   |   Enseignant : M. Assane BA",
                font_size=13, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF),
                align=PP_ALIGN.CENTER)


# --- Construction de la présentation ---
build_cover()
build_plan()
build_contexte()
build_rag()
build_architecture()
build_extraction()
build_segmentation()
build_vectorisation()
build_indexation()
build_recherche()
build_generation()
build_stack()
build_ui()
build_flow()
build_resultats()
build_securite()
build_difficultes()
build_perspectives()
build_conclusion()
build_thanks()

# Footers (sauf page de garde et page de fin)
total = len(prs.slides)
for i, sl in enumerate(prs.slides):
    if i in (0, total - 1):
        continue
    add_footer(sl, i + 1, total)


# --- Sauvegarde ---
output = Path(__file__).resolve().parent.parent / "presentation_tp_chatbot.pptx"
prs.save(output)
print(f"OK : {output} ({len(prs.slides)} slides)")
