# Лабораторная работа №6: Интеграция модулей – расширение функционала через микросервисы

## Цель
Научиться подключать дополнительные сервисы к основной системе с использованием микросервисной архитектуры, Service Discovery (Consul), обработки ошибок (retry) и адаптации под научные задачи (генератор IoT-данных).

## Технологии
- Python 3.12, Flask, SQLAlchemy, Alembic
- PostgreSQL 15
- Consul (Service Discovery)
- Docker, Docker Compose
- Tenacity (retry-механизм)

## Архитектура

Система состоит из пяти сервисов:
- **consul** – реестр сервисов (UI на порту 8501)
- **db** – PostgreSQL для хранения показаний датчиков
- **backend** – основной REST API (Flask), регистрируется в Consul при старте
- **generator** – сервис-генератор тестовых данных, также регистрируется в Consul
- **frontend** – React-приложение (опционально, из ЛР4)

Генератор каждые 5 секунд создаёт случайные показания датчиков (температура, геолокация) и отправляет их в бэкенд через эндпоинт `/api/v1/generator/data`. При ошибках отправки используется retry-механизм (3 попытки с экспоненциальной задержкой).

## Запуск

1. Клонировать репозиторий:
   ```bash
   git clone https://github.com/bulochnikoff/Lab6.git
   cd Lab6
2.Запустить все сервисы:

bash
docker compose up --build
После запуска проверить:

Health check бэкенда → http://localhost:5000/health

Список показаний → http://localhost:5000/api/v1/sensors/readings

Swagger документация → http://localhost:5000/api/docs

Consul UI → http://localhost:8501

Фронтенд (если используется) → http://localhost:8083


Структура проекта

<img width="242" height="444" alt="image" src="https://github.com/user-attachments/assets/f60d698d-b15a-4098-abe4-f7ab21af0612" />
