FROM python:3.10.17-slim

WORKDIR /app

ENV MONGO_URI="mongodb://localhost:27017/"
ENV JWT_SECRET="fVwVt16R5VMGbmkYtE5UoGgAOonW9ukT24iamYSZBLo="
ENV JWT_ALGORITHM=HS256

COPY ./ ./

RUN pip install -r requirements.txt

CMD ["uvicorn", "--host", "0.0.0.0", "main:app"]