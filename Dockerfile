FROM python:3.12-slim

WORKDIR /opt/project
ENV PYTHONPATH=.

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN pip install poetry==2.0.0
COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false && \
    poetry install --no-interaction --no-cache --no-ansi

COPY ./src /opt/project/src

CMD ["python", "src/main.py"]
