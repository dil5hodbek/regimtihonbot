FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Tashkent

WORKDIR /app

# Kutubxonalar alohida qatlamda: kod oʻzgarganda qayta oʻrnatilmaydi
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY bot ./bot

CMD ["python", "-m", "bot"]
