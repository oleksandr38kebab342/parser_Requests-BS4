# Запуск PostgreSQL з Docker

## Команда для запуску контейнера

```bash
docker run --name my-postgres \
  -e POSTGRES_USER=admin \
  -e POSTGRES_PASSWORD=123456 \
  -p 5432:5432 \
  -d postgres
```

## Перевірка статусу контейнера

```bash
docker ps
```

## Як зупинити контейнер

```bash
docker stop my-postgres
```

## Як запустити контейнер знову

```bash
docker start my-postgres
```

## Як видалити контейнер

```bash
docker rm my-postgres
```

## Підключення до бази даних

```bash
docker exec -it my-postgres psql -U admin -d postgres
```

## Налаштування Django

Переконайтеся, що файл `.env` містить наступні параметри:

```
POSTGRES_DB=parser_db
POSTGRES_USER=admin
POSTGRES_PASSWORD=123456
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

## Запуск міграцій Django

```bash
python manage.py migrate
```

## Збирання статичних файлів

```bash
python manage.py collectstatic --noinput
```
