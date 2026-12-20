# One image for the app (all three versions) and the model stub; the compose stacks pick the command.
# Build context: the world folder (src/world). Dependencies: exactly the uv lock's, with hashes (app/requirements.txt,
# made by: uv export --frozen --no-dev --no-default-groups --no-emit-project -o app/requirements.txt).
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14
WORKDIR /srv
COPY app/requirements.txt .
RUN pip install --no-cache-dir -q --require-hashes -r requirements.txt
COPY app/schema.sql app/seed.sql ./
COPY app/v1_memory ./v1_memory
COPY app/v2_postgres ./v2_postgres
COPY app/v3/chatapp ./v3/chatapp
COPY model_stub/stub.py ./stub/stub.py
WORKDIR /srv/v3
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
# --timeout-graceful-shutdown: on SIGTERM, stop accepting, let requests in flight finish for up to 30 s (lesson 1).
CMD ["uvicorn", "chatapp.main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "warning", "--timeout-graceful-shutdown", "30"]
