FROM node:20-alpine

WORKDIR /app

# Copy dependencies first for layer caching
COPY package*.json ./
RUN npm ci

COPY . .

EXPOSE 5173

# --host makes Vite accessible from outside container
CMD ["npm", "run", "dev", "--", "--host"]
