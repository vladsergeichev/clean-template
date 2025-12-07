# Clean Template

Базовый шаблон проекта на FastAPI с чистой архитектурой и аутентификацией. Используется как стартовая точка для новых сервисов.

## Что внутри

Система аутентификации с JWT токенами: регистрация, вход, обновление токенов и выход. Refresh токены в HTTP-only cookies, access токены в заголовке Authorization.

Архитектура разделена на слои: API (роутеры), Core (бизнес-логика), Storages (БД). Dependency injection через dishka.

## Быстрый старт

```bash
poetry install
cp .env.example .env
# Заполните настройки БД и SECURITY_SECRET_KEY в .env

make migrate
make run
```

## API

- `POST /auth/register` - регистрация
- `POST /auth/login` - вход
- `POST /auth/refresh` - обновление access токена
- `POST /auth/logout` - выход

После регистрации или входа refresh токен устанавливается в cookie, access токен возвращается в ответе.

## Структура

```
src/
├── api/        # HTTP слой
├── core/       # Бизнес-логика
├── storages/   # Работа с БД
├── config/     # Настройки
└── di/         # Dependency injection
```