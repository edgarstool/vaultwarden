# Agent Broker Dockerfile
FROM --platform=linux/amd64 rust:1.95-slim-bookworm AS builder
WORKDIR /build
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN --mount=type=cache,target=/usr/local/cargo,sharing=locked \
    --mount=type=cache,target=/build/target,sharing=locked \
    cargo build --release --locked

# Runtime (scratch / distroless not needed — keep debian-slim for debugging)
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates && \
    rm -rf /var/lib/apt/lists/*
COPY --from=builder /build/target/release/agent-broker /usr/local/bin/
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/agent-broker"]
