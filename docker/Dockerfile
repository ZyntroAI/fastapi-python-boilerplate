FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 
PYTHONUNBUFFERED=1 
PIP_NO_CACHE_DIR=1 
PIP_DISABLE_PIP_VERSION_CHECK=1 
PORT=8080

WORKDIR /app

Install runtime system dependencies.

RUN apt-get update 
&& apt-get install -y --no-install-recommends 
curl 
&& rm -rf /var/lib/apt/lists/*

Install Python dependencies from repository root.

COPY requirements.txt /app/requirements.txt

RUN python -m pip install --upgrade pip 
&& python -m pip install -r /app/requirements.txt

Copy Docker-specific FastAPI application.

COPY docker/app/ /app/app/

Create an unprivileged runtime user.

RUN groupadd --system app 
&& useradd --system 
--gid app 
--home-dir /app 
--no-create-home 
app 
&& chown -R app:app /app

USER app

EXPOSE 8080

Application health endpoint.

HEALTHCHECK --interval=30s 
--timeout=5s 
--start-period=20s 
--retries=3 
CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=3)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "2"]
