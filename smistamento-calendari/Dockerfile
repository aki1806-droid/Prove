FROM python:3.12-slim
WORKDIR /app
COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ .
ENV DB_PATH=/data/smistamento.db
VOLUME /data
EXPOSE 8010
CMD ["gunicorn", "-w", "1", "--threads", "8", "-b", "0.0.0.0:8010", "app:app"]
