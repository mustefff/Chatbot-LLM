FROM python:3.11-slim

WORKDIR /app

# Copier uniquement le fichier des dépendances d'abord pour profiter du cache Docker
COPY backend/requirements.txt ./backend/
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copier le reste du code backend
COPY backend/ ./backend/

# Le backend cherche le PDF dans le dossier parent (BASE_DIR.parent)
# On le copie donc à la racine /app
COPY CODE-DE-LA-FAMILLE.pdf .

# On se place dans le dossier backend pour lancer uvicorn
WORKDIR /app/backend

EXPOSE 8000

# Commande de lancement (identique à celle du terminal)
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
