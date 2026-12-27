# Build the frontend into plain HTML, JavaScript and CSS files.
FROM oven/bun:1.5-slim AS build

WORKDIR /app

COPY package.json bun.lock ./
RUN bun ci

COPY . .
RUN bun run build

# The final image has only nginx and those files, without Bun.
FROM nginx:stable-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
