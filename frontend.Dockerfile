FROM nginx:alpine

# Copier les fichiers statiques du frontend dans le dossier public par défaut de Nginx
COPY frontend /usr/share/nginx/html

EXPOSE 80
