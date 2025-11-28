# ---------- Etapa 1: Construcción ----------
FROM node:18-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

# Recibir variable desde build-arg
ARG VITE_API_URL
ENV VITE_API_URL=${VITE_API_URL}

# Construir con la variable incluida
RUN npm run build


# ---------- Etapa 2: Servir con Nginx ----------
FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html

# Exponer el puerto correcto (80)
EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
