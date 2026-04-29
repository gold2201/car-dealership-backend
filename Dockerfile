FROM python:3.13-slim AS build

WORKDIR /app
COPY requirements.prod.txt .
RUN pip install --no-cache-dir -r requirements.prod.txt

FROM python:3.13-slim

WORKDIR /app

COPY --from=build /usr/local/lib/python3.13/site-packages /usr/local/lib/python3.13/site-packages
COPY --from=build /usr/local/bin /usr/local/bin

COPY . .

CMD ["python", "src/manage.py", "runserver", "0.0.0.0:8000"]
