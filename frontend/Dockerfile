# Build from the repository root: the pages show numbers from evals/
FROM node:22-slim AS build
WORKDIR /srv/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend ./
COPY evals /srv/evals
RUN npm run build

FROM node:22-slim
ENV NODE_ENV=production HOSTNAME=0.0.0.0
COPY --from=build /srv/frontend/.next/standalone /srv
COPY --from=build /srv/frontend/.next/static /srv/frontend/.next/static
COPY --from=build /srv/evals /srv/evals
WORKDIR /srv/frontend
USER node
EXPOSE 3000
CMD ["node", "server.js"]
