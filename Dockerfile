FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd --gid 10001 smoke \
    && useradd --uid 10001 --gid smoke --no-create-home --shell /usr/sbin/nologin smoke \
    && install -d -o smoke -g smoke -m 0750 /app/data
COPY main.py .

USER 10001:10001
EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn main:app --host 0.0.0.0 --port \"${PORT:-8000}\" --workers 1 --no-proxy-headers --no-access-log"]
