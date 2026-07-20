FROM node:20-alpine
WORKDIR /rhino
COPY package.json tsconfig.json ./
RUN npm install
COPY src ./src
RUN npm run build
CMD ["node", "dist/index.js"]
