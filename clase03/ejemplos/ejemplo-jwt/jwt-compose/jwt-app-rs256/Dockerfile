FROM python:3.10.17-slim

WORKDIR /app

ENV MONGO_URI="mongodb://host.docker.internal:27017/"
ENV JWT_ALGORITHM=RS256

COPY ./ ./

RUN pip install -r requirements.txt

CMD ["uvicorn", "--host", "0.0.0.0", "main:app"]