/**
 * Chatbot Juridique – Frontend Logic
 * Gère la communication avec le backend FastAPI et l'interface utilisateur.
 */

const API_BASE = "http://localhost:8000";
const PDF_URL = `${API_BASE}/pdf/CODE-DE-LA-FAMILLE.pdf`;

// --- État ---
let conversationHistory = [];
let pdfOpen = false;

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

    // Ajouter les sources cliquables
    if (data.sources && data.sources.length > 0) {
        const sourcesDiv = document.createElement("div");
        sourcesDiv.className = "sources";
        sourcesDiv.innerHTML = `<div class="sources-title">Sources utilisées</div>`;

        data.sources.forEach((src) => {
            const item = document.createElement("a");
            item.className = "source-item";
            item.href = "#";
            item.onclick = (e) => {
                e.preventDefault();
                ouvrirPdfPage(src.page);
            };

            item.innerHTML = `
                <span class="source-icon">📄</span>
                <div class="source-info">
                    <div class="source-name">Art. ${src.id_article} – ${src.titre_article}</div>
                    <div class="source-detail">Page ${src.page} • ${src.livre || ""}</div>
                </div>
                <span class="source-score">${(src.score * 100).toFixed(0)}%</span>
            `;
            sourcesDiv.appendChild(item);
        });

        content.appendChild(sourcesDiv);
    }

    div.appendChild(avatar);
    div.appendChild(content);
    messages.appendChild(div);
    scrollToBottom();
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
