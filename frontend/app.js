/**
 * Chatbot Juridique – Frontend Logic
 * Gère la communication avec le backend FastAPI et l'interface utilisateur.
 */

// URL relative : on est servi par le même backend FastAPI, donc pas de
// problème CORS ni de file://. Tu peux toujours mettre "http://localhost:8000"
// si tu préfères ouvrir frontend/index.html en file:// pendant le dev.
const API_BASE = "";
const PDF_URL = `/pdf/CODE-DE-LA-FAMILLE.pdf`;

// --- État ---
let conversationHistory = [];
let pdfOpen = false;
let derniereQuestion = "";

// Stopwords pour le surlignage (à exclure des termes mis en évidence)
const STOPWORDS_FR = new Set([
    "quels", "quelles", "quel", "quelle", "comment", "pourquoi", "lorsque",
    "lorsqu", "dans", "pour", "avec", "sans", "leur", "leurs", "leurs",
    "cette", "celui", "celle", "ceux", "celles", "ainsi", "alors",
    "peut", "peuvent", "doit", "doivent", "être", "avoir", "ayant", "etant",
    "les", "des", "une", "que", "qui", "est", "sont", "aux", "sur", "par",
    "ses", "son", "ces", "fait", "faire", "tout", "tous", "toutes", "toute",
    "plus", "moins", "très", "selon", "lequel", "laquelle", "lesquels",
]);

// --- Initialisation ---
document.addEventListener("DOMContentLoaded", () => {
    chargerStats();
    document.getElementById("question-input").focus();
});

// --- Stats ---
async function chargerStats() {
    try {
        const res = await fetch(`${API_BASE}/api/stats`);
        const data = await res.json();
        document.getElementById("stat-chunks").textContent = data.nb_chunks_indexes || 0;
        document.getElementById("stat-llm").textContent = data.llm_provider || "local";
    } catch (err) {
        console.log("Backend non disponible:", err.message);
    }
}

// --- Envoi de question ---
async function envoyerQuestion() {
    const input = document.getElementById("question-input");
    const question = input.value.trim();
    if (!question) return;

    // Mémoriser la question pour le surlignage des sources
    derniereQuestion = question;

    // Afficher le message utilisateur
    ajouterMessage(question, "user");
    input.value = "";
    autoResize(input);

    // Désactiver le bouton
    const btn = document.getElementById("btn-send");
    btn.disabled = true;

    // Afficher l'indicateur de frappe
    const typingId = afficherTyping();

    try {
        const res = await fetch(`${API_BASE}/api/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question, top_k: 4 }),
        });

        if (!res.ok) throw new Error(`Erreur ${res.status}`);

        const data = await res.json();

        // Supprimer l'indicateur
        supprimerTyping(typingId);

        // Afficher la réponse du bot
        ajouterReponseBot(data);

        // Sauvegarder dans l'historique
        conversationHistory.push({ question, reponse: data });

    } catch (err) {
        supprimerTyping(typingId);
        ajouterMessage(
            `❌ Erreur de connexion au serveur. Vérifiez que le backend est lancé sur ${API_BASE}.\n\nDétail: ${err.message}`,
            "bot"
        );
    }

    btn.disabled = false;
    input.focus();
}

// --- Poser une question pré-définie ---
function poserQuestion(text) {
    document.getElementById("question-input").value = text;
    envoyerQuestion();
}

// --- Affichage des messages ---
function ajouterMessage(texte, type) {
    const messages = document.getElementById("messages");
    const div = document.createElement("div");
    div.className = `message ${type === "user" ? "user-message" : "bot-message"}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = type === "user" ? "👤" : "⚖️";

    const content = document.createElement("div");
    content.className = "message-content";
    content.innerHTML = formaterTexte(texte);

    div.appendChild(avatar);
    div.appendChild(content);
    messages.appendChild(div);
    scrollToBottom();
}

function ajouterReponseBot(data) {
    const messages = document.getElementById("messages");
    const div = document.createElement("div");
    div.className = "message bot-message";

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "⚖️";

    const content = document.createElement("div");
    content.className = "message-content";
    content.innerHTML = formaterTexte(data.reponse);

    // Ajouter les sources cliquables (cartes expandables)
    if (data.sources && data.sources.length > 0) {
        const sourcesDiv = document.createElement("div");
        sourcesDiv.className = "sources";

        const title = document.createElement("div");
        title.className = "sources-title";
        title.textContent = "Sources utilisées – cliquez pour développer";
        sourcesDiv.appendChild(title);

        data.sources.forEach((src) => {
            sourcesDiv.appendChild(creerCarteSource(src, derniereQuestion));
        });

        content.appendChild(sourcesDiv);
    }

    div.appendChild(avatar);
    div.appendChild(content);
    messages.appendChild(div);
    scrollToBottom();
}

// --- Carte de source expandable ---
function creerCarteSource(src, question) {
    const card = document.createElement("div");
    card.className = "source-card";
    card.dataset.idArticle = src.id_article;

    // En-tête cliquable
    const header = document.createElement("button");
    header.type = "button";
    header.className = "source-card-header";
    header.onclick = () => toggleSourceCard(card, src.id_article, question);

    const chevron = document.createElement("span");
    chevron.className = "source-chevron";
    chevron.textContent = "▸";

    const info = document.createElement("div");
    info.className = "source-info";

    const nom = document.createElement("div");
    nom.className = "source-name";
    nom.textContent = `Art. ${src.id_article}${src.titre_article ? " – " + src.titre_article : ""}`;

    const detail = document.createElement("div");
    detail.className = "source-detail";
    detail.textContent = `Page ${src.page}${src.livre ? " • " + src.livre : ""}`;

    info.appendChild(nom);
    info.appendChild(detail);

    const score = document.createElement("span");
    score.className = "source-score";
    score.textContent = `${(src.score * 100).toFixed(0)}%`;

    header.appendChild(chevron);
    header.appendChild(info);
    header.appendChild(score);

    // Corps repliable (vide par défaut, rempli au premier clic)
    const body = document.createElement("div");
    body.className = "source-card-body";

    card.appendChild(header);
    card.appendChild(body);
    return card;
}

async function toggleSourceCard(card, idArticle, question) {
    const body = card.querySelector(".source-card-body");
    const isExpanded = card.classList.toggle("expanded");

    if (!isExpanded) return;

    // Lazy load : ne fetch qu'au premier déploiement
    if (body.dataset.loaded === "1") return;

    body.replaceChildren(creerMessageSimple("Chargement de l'article…", "source-loading"));

    try {
        const res = await fetch(`${API_BASE}/api/articles/${encodeURIComponent(idArticle)}`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const art = await res.json();
        body.replaceChildren(creerArticleComplet(art, question));
        body.dataset.loaded = "1";
    } catch (err) {
        body.replaceChildren(creerMessageSimple(
            `⚠️ Impossible de charger l'article: ${err.message}`,
            "source-error"
        ));
    }
}

function creerMessageSimple(texte, className) {
    const el = document.createElement("div");
    el.className = className;
    el.textContent = texte;
    return el;
}

function creerArticleComplet(art, question) {
    const frag = document.createDocumentFragment();

    // Bandeau de métadonnées hiérarchiques
    const meta = document.createElement("div");
    meta.className = "article-meta";
    [art.livre, art.titre, art.chapitre, art.section]
        .filter(Boolean)
        .forEach((v) => {
            const span = document.createElement("span");
            span.className = "article-meta-item";
            span.textContent = v;
            meta.appendChild(span);
        });
    if (meta.childNodes.length > 0) frag.appendChild(meta);

    // Corps de l'article avec surlignage DOM-safe
    const texte = document.createElement("div");
    texte.className = "article-text";
    remplirTexteAvecSurlignage(texte, art.texte || "", question);
    frag.appendChild(texte);

    // Actions : info page + bouton voir PDF
    const actions = document.createElement("div");
    actions.className = "article-actions";

    const pageInfo = document.createElement("span");
    pageInfo.className = "article-page-info";
    pageInfo.textContent = art.page_debut === art.page_fin
        ? `📄 Page ${art.page_debut}`
        : `📄 Pages ${art.page_debut}–${art.page_fin}`;
    actions.appendChild(pageInfo);

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn-open-pdf";
    btn.textContent = "Voir dans le PDF";
    btn.addEventListener("click", () => ouvrirPdfPage(art.page_debut));
    actions.appendChild(btn);

    frag.appendChild(actions);
    return frag;
}

// Insère le texte de l'article ligne par ligne dans `container`, en wrappant
// chaque occurrence d'un terme de la question dans un <mark>. Tout passe par
// des text nodes / createElement — aucune utilisation d'innerHTML.
function remplirTexteAvecSurlignage(container, texte, question) {
    const regex = construireRegexSurlignage(question);
    const lignes = texte.split("\n");

    lignes.forEach((ligne, idx) => {
        if (idx > 0) container.appendChild(document.createElement("br"));
        if (!regex) {
            container.appendChild(document.createTextNode(ligne));
            return;
        }
        let dernier = 0;
        let m;
        regex.lastIndex = 0;
        while ((m = regex.exec(ligne)) !== null) {
            if (m.index > dernier) {
                container.appendChild(document.createTextNode(ligne.slice(dernier, m.index)));
            }
            const mark = document.createElement("mark");
            mark.textContent = m[0];
            container.appendChild(mark);
            dernier = m.index + m[0].length;
            if (m[0].length === 0) regex.lastIndex++; // garde-fou
        }
        if (dernier < ligne.length) {
            container.appendChild(document.createTextNode(ligne.slice(dernier)));
        }
    });
}

function construireRegexSurlignage(question) {
    if (!question) return null;
    const mots = question
        .toLowerCase()
        .replace(/[.,;:!?'"()\[\]\-–…]/g, " ")
        .split(/\s+/)
        .filter((m) => m.length > 3 && !STOPWORDS_FR.has(m));

    if (mots.length === 0) return null;

    const motsUniques = [...new Set(mots)];
    // Tri par longueur décroissante : "mariage" doit matcher avant "marie".
    motsUniques.sort((a, b) => b.length - a.length);

    const pattern = motsUniques
        .map((m) => m.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"))
        .map((m) => `${m}[a-zàâçéèêëîïôûùüÿñæœ]*`)
        .join("|");
    return new RegExp(`\\b(${pattern})\\b`, "gi");
}

// --- Typing Indicator ---
function afficherTyping() {
    const messages = document.getElementById("messages");
    const id = "typing-" + Date.now();
    const div = document.createElement("div");
    div.className = "message bot-message";
    div.id = id;
    div.innerHTML = `
        <div class="message-avatar">⚖️</div>
        <div class="message-content">
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        </div>
    `;
    messages.appendChild(div);
    scrollToBottom();
    return id;
}

function supprimerTyping(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

// --- Formatage du texte ---
function formaterTexte(texte) {
    if (!texte) return "";
    // Markdown basique
    return texte
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(.*?)\*/g, "<em>$1</em>")
        .replace(/_(.*?)_/g, "<em>$1</em>")
        .replace(/\n/g, "<br>");
}

// --- PDF Viewer ---
function togglePdfViewer() {
    const panel = document.getElementById("pdf-panel");
    pdfOpen = !pdfOpen;

    if (pdfOpen) {
        panel.classList.add("open");
        document.getElementById("pdf-viewer").src = PDF_URL;
    } else {
        panel.classList.remove("open");
    }
}

function ouvrirPdfPage(page) {
    const panel = document.getElementById("pdf-panel");
    if (!pdfOpen) {
        panel.classList.add("open");
        pdfOpen = true;
    }
    // Ouvrir le PDF à la page exacte
    document.getElementById("pdf-viewer").src = `${PDF_URL}#page=${page}`;
}

// --- Sidebar ---
function toggleSidebar() {
    const sidebar = document.getElementById("sidebar");
    sidebar.classList.toggle("collapsed");
    sidebar.classList.toggle("open");
}

// --- Reset ---
function resetConversation() {
    const messages = document.getElementById("messages");
    // Garder seulement le message de bienvenue
    const welcome = messages.querySelector(".welcome-message");
    messages.innerHTML = "";
    if (welcome) messages.appendChild(welcome);
    conversationHistory = [];
    document.getElementById("question-input").value = "";
    document.getElementById("question-input").focus();
}

// --- Ingestion ---
async function lancerIngestion() {
    const overlay = document.getElementById("loading-overlay");
    const loadingText = document.getElementById("loading-text");

    overlay.classList.add("active");
    loadingText.textContent = "Indexation du PDF en cours... (peut prendre 1-2 minutes)";

    try {
        const res = await fetch(`${API_BASE}/api/ingest`, { method: "POST" });
        const data = await res.json();

        overlay.classList.remove("active");

        if (data.status === "ok") {
            ajouterMessage(
                `✅ **Indexation terminée !**\n\n` +
                `• ${data.nb_articles} articles extraits\n` +
                `• ${data.nb_chunks} chunks créés\n` +
                `• ${data.nb_indexed} chunks indexés\n\n` +
                `Vous pouvez maintenant poser vos questions !`,
                "bot"
            );
            chargerStats();
        } else {
            ajouterMessage(`❌ Erreur lors de l'indexation.`, "bot");
        }
    } catch (err) {
        overlay.classList.remove("active");
        ajouterMessage(
            `❌ Erreur: ${err.message}\n\nVérifiez que le backend est lancé.`,
            "bot"
        );
    }
}

// --- Utilitaires ---
function scrollToBottom() {
    const messages = document.getElementById("messages");
    messages.scrollTop = messages.scrollHeight;
}

function autoResize(textarea) {
    textarea.style.height = "auto";
    textarea.style.height = Math.min(textarea.scrollHeight, 120) + "px";
}

function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        envoyerQuestion();
    }
}
