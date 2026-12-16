FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /opt/platinum-smoke

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd --gid 10001 smoke \
    && useradd --uid 10001 --gid smoke --no-create-home --shell /usr/sbin/nologin smoke \
    && install -d -o smoke -g smoke -m 0750 /app/data
COPY main.py .
COPY start-smoke /usr/local/bin/start-smoke

EXPOSE 8000
CMD ["sh", "/usr/local/bin/start-smoke"]
