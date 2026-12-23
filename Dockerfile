FROM python:3.13-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY visitkit ./visitkit
RUN useradd --no-create-home web
USER web
ENV PORT=8080
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --no-control-socket app:app
