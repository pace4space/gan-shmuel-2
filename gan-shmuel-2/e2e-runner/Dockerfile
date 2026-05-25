FROM mcr.microsoft.com/playwright:v1.45.0-jammy

WORKDIR /app

COPY package.json ./
RUN npm install

COPY playwright.config.js streaming-reporter.cjs server.js ./
COPY tests/ ./tests/

EXPOSE 5005
CMD ["node", "server.js"]
