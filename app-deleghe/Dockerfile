FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py parser.py ./
COPY templates ./templates
ENV DELEGHE_DATI=/dati PYTHONUNBUFFERED=1
VOLUME /dati
EXPOSE 8000
# un solo processo: il blocco dei tentativi di accesso è tenuto in memoria
CMD ["gunicorn", "-w", "1", "--threads", "8", "-b", "0.0.0.0:8000", "--timeout", "120", "--forwarded-allow-ips", "*", "app:app"]
