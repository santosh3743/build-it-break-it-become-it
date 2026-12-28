# The ask-my-twin endpoint. Standard library only: no pip install step.
# Build from the REPO ROOT (the capstone loads earlier labs by path):
#   docker build -f capstone/Dockerfile -t twin .
#   export TWIN_OWNER_TOKEN=$(openssl rand -hex 16)
#   docker run -d --name twin -p 8080:8080 -v twin-data:/data -e TWIN_OWNER_TOKEN twin
FROM python:3.12-slim
RUN useradd --create-home --uid 10001 twin
WORKDIR /app
COPY labs/ labs/
COPY capstone/ capstone/
RUN mkdir -p /data && chown twin /data
USER twin
WORKDIR /app/capstone
ENV PORT=8080 TWIN_MEMORY_PATH=/data/memory.json TWIN_KILL_FILE=/data/HALT PYTHONDONTWRITEBYTECODE=1
VOLUME /data
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/healthz').status==200 else 1)"
CMD ["python", "serve.py"]
