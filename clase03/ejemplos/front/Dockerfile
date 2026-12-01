FROM python:3.13.2-slim

WORKDIR /app

ENV BASE_URL="http://127.0.0.1:8000"
ENV BASE_URL_JWT="http://127.0.0.1:8001"

COPY ./ ./

RUN pip install -r requirements.txt

CMD ["uvicorn", "main:app", "--host", "0.0.0.0"]
