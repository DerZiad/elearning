# Deutsch Lernen

A free website to learn German, made during semester 3 of the Bachelor in Computer Engineering at Université Moulay Ismail (Meknès).

Learners practise four skills and earn points:

- **Grammatik**: short lessons and multiple-choice exercises.
- **Lesen**: read a text and answer questions about it.
- **Hören**: listen to audio tracks and pass model tests.
- **Schreiben**: write a text, correct another learner's text, and get your own correction by email.

There is also a forum, a profile page and practical information about Germany and Austria.

The whole website (pages, messages, e-mails and the admin panel) is in German. This README is in English.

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

### Test data

The first start also fills the site with fictional data, so every page has something to show:

- 5 learners with progress in grammar, reading and listening: `yasmine`, `karim`, `sofia`, `lukas` and `nadia`, all `@deutsch.lernen`, password `Deutsch2024!` (for example `lukas@deutsch.lernen`)
- 1 learner who has not confirmed the e-mail yet (`omar@deutsch.lernen`), visible in the admin panel
- forum posts, written texts with peer corrections, and texts still waiting for a correction
- 24 more grammar questions, 2 more reading texts and 3 more writing topics

For an empty site, set `SEED_TEST_DATA=false` in `.env` and run `docker compose down -v` then `docker compose up`.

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
