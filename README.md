# Representable

Representable is creating maps of communities to fight for equal and impartial representation. The web app is written in Django with a Postgres/PostGIS database. The community maps are built with Vue and MapLibre (in `frontend/`, compiled by Vite), using map styles and tiles hosted on Mapbox.

[![code style: prettier](https://img.shields.io/badge/code_style-prettier-ff69b4.svg)](https://github.com/prettier/prettier) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

### Documentation
Check out our [Docs](https://docs.representable.org) site for a guide to installing Representable and contributing to various parts of the site. If you find any issues, we would love to know! Please open an issue request for any incomplete documentation.

## Running with Docker

You need [Docker](https://docs.docker.com/get-docker/) with Compose. You do not need Python or Node installed.

> [!WARNING]
> **Don't run local development against the production database.** Docker Compose reads `local.env` by default. Keep production credentials out of it. If `ENV_FILE` points at a file with production settings, such as `.env`, then `migrate`, `createsuperuser`, `loaddata` and anything you do on the site change **production data**.
>
> [Check which database you are on](#check-before-you-touch-the-database) before running commands.

#### 1. Configure

```bash
cp .env.example local.env
```

In `local.env`, set `DISTR_MAPBOX_KEY` and `MAPBOX_USER_NAME` so that the maps load. Leave `DATABASE_URL` commented out to use the Compose database; when it is set, it overrides the `DISTR_DB_*` variables.

Compose reads this file without any further setup. To use a different one, set `ENV_FILE` to its name.

#### 2. Start

```bash
docker compose up -d --build
```

This starts three services:

| Service    | What it does |
|------------|--------------|
| `app`      | A shell container with Python and the GIS libraries, on port 8000 |
| `db`       | PostGIS, also reachable from your machine on port 5433 |
| `frontend` | Builds the map pages and rebuilds them when `frontend/` changes |

The first frontend build takes a moment. Follow it with `docker compose logs -f frontend`.

#### Check before you touch the database

From your machine, once the containers are up:

```bash
docker compose exec app sh -c 'echo "$DJANGO_SETTINGS_MODULE, DATABASE_URL ${DATABASE_URL:+IS SET}"'
```

For local work it must print exactly this:

```
representable.settings.dev, DATABASE_URL 
```

If it says `settings.prod` or `IS SET`, **stop and run nothing else in the container**. Recreate the containers with your local file, then check again:

```bash
unset ENV_FILE
docker compose up -d
```

Another sign of the wrong file is **Bad Request (400)** at <http://localhost:8000>: the production settings reject `localhost`.

#### 3. Set up the database (first time only)

```bash
docker compose exec app bash
```

Then, inside the container:

```bash
python manage.py migrate
python manage.py collectstatic
```

Then add data in one of two ways. For a database filled with made-up organizations, drives and communities:

```bash
python manage.py seed_dummy_data              # about 4,000 communities
python manage.py seed_dummy_data --scale 0.1  # or a tenth of that
```

Log in as `admin@example.com` with the password `password`. The command only runs against a local database with no organizations or communities in it.

For an empty site with your own account instead:

```bash
python manage.py loaddata states.json
python manage.py createsuperuser
```

#### 4. Run the server

Inside the container:

```bash
python manage.py runserver 0:8000
```

Then open <http://localhost:8000>.

#### Everyday commands

Inside the container:

```bash
python manage.py test
python manage.py makemigrations  # after changing models
```

From your machine:

```bash
docker compose down              # stop everything; the database is kept in ./pg_data
docker compose up -d --build     # after changing pyproject.toml, uv.lock or the Dockerfile
docker compose up -d             # after changing local.env, to recreate the containers
docker compose restart frontend  # after changing package.json
```

#### Email

The app needs an email service to send address confirmations and password reset links.

Local development needs none: `representable.settings.dev` prints each message to the `runserver` console instead of sending it.

A deployment does. By default it sends through SendGrid's SMTP server, so set `SENDGRID_API_KEY`. Messages come from `no-reply@representable.org` (`DEFAULT_FROM_EMAIL`), which SendGrid must be allowed to send as. To use another service, change `MAILERS` in `representable/settings/base.py`.

### General Issue Reporting
For bug reports and general feature requests, please open a [Github issue](https://github.com/Representable/representable/issues/new/choose). We welcome all feedback and suggestions!

### Reporting Security Issues
We take security very seriously at Representable.org. Please send an email to [team@representable.org](mailto:team@representable.org) with any security issues and we'll open a private issue request with your concerns. We aim to respond to all security issues in a timely manner.

### Representable Contributors
Our core team of engineers is currently 6 members strong, though we've been supported by many others along the way. See more about our team and how we work at [representable.org/about](https://representable.org/about/)

- Somya Arora
- Kyle Barnes
- Chukwuagoziem Uzoegwu
- Jason Yuan
- Anna Eaton
- Izzy Zaller

### Founders
Representable began as a final project for Princeton University course Advanced Programming Techniques, taught by Brian Kernighan. The original project team is:

- Theodor Marcu
- Lauren Johnston
- Preeti Iyer
- Somya Arora
- Kyle Barnes

### AI-generated code
Some of the code in this repository was generated by Claude, Anthropic's AI model, using Claude Code. Review it as you would any other contribution.

### License
Representable is under the GPL-3.0 License.
