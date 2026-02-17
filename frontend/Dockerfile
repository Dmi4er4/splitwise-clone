FROM node:18-alpine AS build

WORKDIR /app

# Copy client-lib first and build it
COPY client-lib/package*.json ./client-lib/
RUN cd client-lib && npm install

COPY client-lib/ ./client-lib/
RUN cd client-lib && npm run build

# Install frontend dependencies
COPY frontend/package*.json ./frontend/
RUN cd frontend && npm install

# Copy frontend source and build
COPY frontend/ ./frontend/
RUN cd frontend && npm run build

# Production stage
FROM nginx:alpine

COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/frontend/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
