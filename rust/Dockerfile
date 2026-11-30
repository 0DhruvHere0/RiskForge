FROM rust:1.88-slim AS builder
WORKDIR /app
COPY Cargo.toml Cargo.lock ./
COPY src ./src
COPY tests ./tests
RUN cargo build --release
FROM debian:bookworm-slim
WORKDIR /app
COPY --from=builder /app/target/release/riskforge-service /usr/local/bin/riskforge-service
ENV RISKFORGE_HOST=0.0.0.0
ENV RISKFORGE_PORT=9000
ENV RISKFORGE_ANALYTICS_URL=http://analytics:8000
EXPOSE 9000
CMD ["riskforge-service"]