# Deutsch Lernen

A free website to learn German, made during semester 3 of the Bachelor in Computer Engineering at Université Moulay Ismail (Meknès).

Learners practise four skills and earn points:

- **Grammatik**: short lessons and multiple-choice exercises.
- **Lesen**: read a text and answer questions about it.
- **Hören**: listen to audio tracks and pass model tests.
- **Schreiben**: write a text, correct another learner's text, and get your own correction by email.

There is also a forum, a profile page and practical information about Germany and Austria.

![Home page](docs/screenshots/home.jpg)

## Start it (one command)

You only need [Docker](https://docs.docker.com/get-docker/).

```sh
docker compose up --build
```

Then open:

| What | Where |
| --- | --- |
| The website | http://localhost:8000 |
| E-mails sent by the site (sign-up codes, corrections) | http://localhost:8025 |
| Admin panel | http://localhost:8000/admin |

The database, the exercises and two accounts are created on the first start:

| Account | Login | Password |
| --- | --- | --- |
| Demo learner | `demo@deutsch.lernen` | `Deutsch2024!` |
| Admin | `admin` (or `admin@deutsch.lernen`) | `admin` |

The admin logs in at http://localhost:8000/admin. Typing the admin login on the site's normal sign-in page also works and opens the admin panel. Learners always sign in with their email.

Stop with `Ctrl+C`. To start again from an empty database: `docker compose down -v`.

To change ports, passwords or use a real mail server, copy `.env.example` to `.env` and edit it.

## Project structure

```
config/            Django settings and root URLs (everything comes from environment variables)
apps/
  core/            shared code: session login, points, e-mail, seed data and the `seed` command
  accounts/        sign up (2 steps + e-mail code), sign in, password recovery
  home/            landing page, dashboard, forum, profile, practical info
  grammar/         lessons + the multiple-choice engine (quiz.py)
  lesen/           reading exercises
  horen/           listening model tests and podcasts
  schreiben/       writing exercises and peer correction
templates/         shared layouts and partials (navbar, footer, question list)
static/            design system (css/app.css), JavaScript, images, vendored Bootstrap 5
media/             audio tracks, PDFs and profile pictures
docker/            container start script
```

Dependencies are listed in `pyproject.toml`.

## Run without Docker (optional)

```sh
python -m venv .venv && source .venv/bin/activate
pip install .
python manage.py migrate
python manage.py seed
python manage.py runserver
```

Without `DATABASE_HOST` the app uses a local SQLite file, and e-mails are printed in the terminal.

## Tests

```sh
python manage.py test
```

## Team

Ziad Bougrine, Ayman Abouhali, Yasser Belaizi, Ahmed Amine Bouchakur, Selwa El Moutaqi. Supervised by M. Bekri Ali.
