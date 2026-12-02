# Imagen para publicar la demo (Coolify u otro servidor con Docker). Funciona en ARM y x86.
# Un solo contenedor: la API GraphQL (puerto 4000, interna) y el servidor SSR (puerto 3000, público).
FROM node:22-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 make g++ && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY package*.json ./
COPY api/package.json api/
COPY web/package.json web/
RUN npm ci
COPY . .
RUN npm run build
ENV NODE_ENV=production PULSO_DB=/app/data/pulso.db API_URL=http://localhost:4000
EXPOSE 3000
CMD ["sh", "-c", "PORT=4000 node api/dist/index.js & cd web && PORT=3000 node dist/server.js"]
