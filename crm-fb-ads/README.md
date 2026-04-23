# CRM для управления Facebook-аккаунтами через AdsPower

## 📋 Описание

CRM-система для централизованного учета, мониторинга и управления Facebook-аккаунтами компании, которые используются через антидетект-браузер AdsPower.

## 🎯 Основная цель

Создание единого окна управления всей инфраструктурой Facebook-аккаунтов: от момента покупки аккаунта до его архивации, с прозрачной привязкой к агентству, AdsPower-профилю, прокси, расходам и истории изменений.

## 🏗️ Архитектура проекта

```
crm-fb-ads/
├── backend/                 # FastAPI бэкенд
│   ├── app/
│   │   ├── api/            # API роуты
│   │   ├── core/           # Конфигурация, безопасность
│   │   ├── db/             # База данных, сессии
│   │   ├── models/         # SQLAlchemy модели
│   │   ├── schemas/        # Pydantic схемы
│   │   ├── services/       # Бизнес-логика, интеграции
│   │   └── main.py         # Точка входа
│   ├── tests/              # Тесты
│   ├── requirements.txt    # Зависимости Python
│   └── .env.example        # Пример переменных окружения
├── frontend/               # React фронтенд
│   ├── src/
│   │   ├── components/     # UI компоненты
│   │   ├── pages/          # Страницы приложения
│   │   ├── services/       # API клиенты
│   │   ├── store/          # State management
│   │   └── App.tsx
│   ├── package.json
│   └── vite.config.ts
├── docker-compose.yml      # Docker композ
└── README.md               # Документация
```

## 📊 Основные сущности

### 1. Агентства (Agencies)
- ID, название, тип (аккаунты/прокси/универсальное)
- Комментарии, статус активности
- Даты создания/обновления

### 2. Facebook-аккаунты (Facebook Accounts)
- Внутренний ID, название, email, пароль
- Ссылка на страницу, FP ссылки
- Ad Account Name/ID, BM Name/ID, Pixel Name/ID
- Текущее агентство, AdsPower-профиль, прокси
- Статус, расход, ответственный сотрудник
- Даты: покупки, сетапа, выдачи, архивации
- Причина бана/риска/архива, комментарии

### 3. AdsPower-профили
- Internal ID, profile number/name/ID
- Remark (ремарка), текущий прокси
- Дата синхронизации, статус доступности

### 4. Прокси (Proxies)
- IP/host, порт, логин, пароль, тип
- Агентство прокси, статус, валидность
- Связанный AdsPower-профиль и FB-аккаунт

### 5. Статусы аккаунта
Покупка → Сетап → Подготовлен → Выдан в работу → Активен → Риск → Чек → Бан → Восстановление → Архив

### 6. Расходы (Expenses)
- ID, аккаунт, сумма, валюта, дата
- Источник данных, комментарий, автор

### 7. Пользователи (Users)
- ID, имя, email, роль, статус
- Дата последнего входа

### 8. Комментарии (Comments)
- ID, автор, объект, текст, дата
- Тип объекта: аккаунт/профиль/прокси/агентство

### 9. Уведомления (Notifications)
- ID, тип, объект, получатель, текст
- Статус прочтения, дата, канал

## 👥 Роли и права доступа

### Админы (Owner, Head, Account Manager)
- Полный просмотр всех сущностей
- Создание, редактирование, удаление
- Изменение статусов, назначение аккаунтов
- Управление пользователями и интеграциями
- Просмотр истории изменений

### Пользователи (Teamlead, Media Buyer)
- Только просмотр данных
- Просмотр закрепленных аккаунтов
- Добавление комментариев
- Без права редактирования/удаления

## 🔌 Интеграции

### AdsPower API
- Синхронизация профилей (список, номер, название)
- Парсинг ремарок (Ad Accounts, BM, Pixel, email, пароль)
- Получение текущего прокси профиля
- Служебная информация по профилю

### Fastmail API
- Отслеживание входящих писем на email FB-профилей
- Создание уведомлений о новых письмах
- Сохранение темы, отправителя, даты, сниппета

### Проверка прокси
- Автоматическая проверка валидности
- Уведомления о невалидных прокси
- История изменений прокси

## 🖥️ Ключевые экраны

1. **Дашборд** - статистика по статусам, агентствам, рискам, прокси
2. **Список Facebook-аккаунтов** - фильтры, колонки, быстрое управление
3. **Карточка аккаунта** - полная информация, история, комментарии
4. **Список прокси** - валидность, привязки, агентства
5. **Список AdsPower-профилей** - синхронизация, ремарки, статусы
6. **Центр уведомлений** - письма, проблемы, риски, ошибки

## 🚀 Жизненный цикл аккаунта

```
Покупка → Сетап → Подготовлен → Выдан в работу → Активен → Риск → Чек → Бан → Восстановление → Архив
```

Для каждого статуса хранится:
- Название и порядковый номер
- Описание и признак финального статуса
- История переходов с датами и авторами

## 🔐 Безопасность

- JWT аутентификация
- Ролевая модель доступа
- Логирование всех изменений
- Аудит действий пользователей

## 📦 Технологический стек

### Backend
- **FastAPI** - веб-фреймворк
- **SQLAlchemy** - ORM
- **PostgreSQL** - база данных
- **Pydantic** - валидация данных
- **Celery** - фоновые задачи
- **Redis** - кэш и брокер задач

### Frontend
- **React 18** - UI библиотека
- **TypeScript** - типизация
- **Vite** - сборщик
- **TanStack Query** - работа с API
- **Zustand** - state management
- **TailwindCSS** - стилизация
- **shadcn/ui** - UI компоненты

### DevOps
- **Docker** - контейнеризация
- **docker-compose** - оркестрация
- **Nginx** - reverse proxy

## 🛠️ Установка и запуск

### Требования
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker и Docker Compose

### Быстрый старт с Docker

```bash
# Клонировать репозиторий
git clone <repository-url>
cd crm-fb-ads

# Скопировать переменные окружения
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Запустить все сервисы
docker-compose up -d

# Применить миграции
docker-compose exec backend alembic upgrade head
```

### Локальная разработка

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # или venv\Scripts\activate на Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📝 Переменные окружения

### Backend (.env)
```env
DATABASE_URL=postgresql://user:password@localhost:5432/crm_db
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AdsPower API
ADSPOWER_API_URL=https://api.adspower.com
ADSPOWER_API_KEY=your-adspower-api-key

# Fastmail API
FASTMAIL_API_URL=https://api.fastmail.com
FASTMAIL_API_KEY=your-fastmail-api-key
FASTMAIL_EMAIL=your-email@domain.com

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000/api/v1
```

## 🧪 Тестирование

```bash
# Backend тесты
cd backend
pytest

# Frontend тесты
cd frontend
npm test
```

## 📄 Лицензия

MIT

## 🤝 Вклад в проект

1. Fork репозитория
2. Создать ветку (`git checkout -b feature/amazing-feature`)
3. Commit изменений (`git commit -m 'Add amazing feature'`)
4. Push в ветку (`git push origin feature/amazing-feature`)
5. Открыть Pull Request

## 📞 Контакты

Для вопросов и предложений обращайтесь к владельцу проекта.
