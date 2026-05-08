# Social Media API

A REST API for a social media platform built with Django REST Framework.

## Features

- Register and log in with email/password (JWT tokens)
- Create, edit and delete posts (with images and videos)
- Follow/unfollow users and see a feed of their posts
- Like posts and leave comments
- Search posts by text or hashtag (`#tag`)
- Schedule posts to be published later (Celery + Redis)
- API docs at `/api/schema/swagger-ui/`

## Tech Stack

- **Django 5.2** + **Django REST Framework**
- **SimpleJWT** for authentication
- **Celery** + **Redis** for scheduled posts
- **drf-spectacular** for API documentation

## Getting Started

1. Clone the repo and create a virtual environment:
```bash
git clone <repository-url>
cd social-media-api
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy `.env.sample` to `.env` and fill in the values:
```bash
cp .env.sample .env
```

4. Apply migrations and run the server:
```bash
python manage.py migrate
python manage.py runserver
```

## Environment Variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `True` or `False` |
| `ALLOWED_HOSTS` | Comma-separated hosts, e.g. `localhost,127.0.0.1` |
| `CELERY_BROKER_URL` | Redis URL, e.g. `redis://localhost:6379` |
| `CELERY_RESULT_BACKEND` | Same as broker URL |

## Running Celery

Required for scheduled posts. Start Redis first, then:
```bash
celery -A social_media_service worker --loglevel=info
```

## API Documentation

Start the server and open:
- **Swagger UI**: `http://127.0.0.1:8000/api/schema/swagger-ui/`
- **ReDoc**: `http://127.0.0.1:8000/api/schema/redoc/`

![Swagger UI](docs/image-1.png)

## Endpoints

All write actions require `Authorization: Bearer <access_token>`.

| Method | URL | Description | Auth |
|---|---|---|---|
| POST | `/api/user/register/` | Register | No |
| POST | `/api/user/token/` | Log in | No |
| POST | `/api/user/token/refresh/` | Refresh token | No |
| POST | `/api/user/logout/` | Log out | No |
| GET/PATCH | `/api/user/me/` | View/update own profile | Yes |
| GET | `/api/user/search/` | Search users | No |
| GET | `/api/user/{id}/` | View user profile | No |
| POST | `/api/user/{id}/follow_toggle/` | Follow/unfollow | Yes |
| GET | `/api/user/{id}/followers/` | List followers | No |
| GET | `/api/user/{id}/followings/` | List followings | No |
| GET | `/api/posts/` | Feed (followed users) | Yes |
| POST | `/api/posts/` | Create post | Yes |
| GET/PATCH/DELETE | `/api/posts/{id}/` | View/edit/delete post | Yes |
| POST | `/api/posts/{id}/like_toggle/` | Like/unlike | Yes |
| GET | `/api/posts/liked_posts/` | Posts you liked | Yes |
| GET | `/api/posts/search/` | Search posts | No |
| POST | `/api/posts/schedule_post/` | Schedule a post | Yes |
| GET | `/api/posts/{id}/comments/` | List comments | No |
| POST | `/api/posts/{id}/comments/` | Add comment | Yes |
| PATCH/DELETE | `/api/posts/{id}/comments/{id}/` | Edit/delete comment | Yes |

## Running Tests

```bash
python manage.py test user posts
```
