FROM python:3.13.2-slim

WORKDIR /app

COPY . .

RUN pip install flask pyjwt pymongo cryptography

CMD ["python", "app.py"]