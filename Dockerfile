# ==========================================
# Stage 1: Build & Dependency Installation
# ==========================================
FROM python:3.12-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies to wheels / system
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ==========================================
# Stage 2: Final Production Runtime
# ==========================================
FROM python:3.12-slim AS runner

WORKDIR /app

# Install runtime dependencies (libpq for postgres)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user and app data directory
RUN addgroup --system --gid 1001 appgroup && \
    adduser --system --uid 1001 --gid 1001 appuser && \
    mkdir -p /app/data && chown -R appuser:appgroup /app

# Copy installed python packages from builder
COPY --from=builder /root/.local /home/appuser/.local

# Ensure user local bin is on PATH
ENV PATH=/home/appuser/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000

# Copy application source code
COPY --chown=appuser:appgroup . .

# Set execution permission on entrypoint script
RUN chmod +x scripts/entrypoint.sh

# Switch to non-root user
USER appuser

# Expose default port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

# Launch container via entrypoint
ENTRYPOINT ["scripts/entrypoint.sh"]
