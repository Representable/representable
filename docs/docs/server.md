---
id: server
title: Running the Server
---

### 1. Check that your virtual environment is activated

:::note
If you haven't created your virtual environment, please return to the [previous docs page](/docs/doc1).
:::

Activate the virtual environment that `uv sync` created:

```
. .venv/bin/activate
```

### 2. Check that you've installed requirements

Run this again whenever dependencies change:

```
uv sync
```

### 3. Build the map pages

The map pages are Vue components and MapLibre code in `frontend/`, compiled by
Vite into `main/static/main/dist` (which is not committed). With Node 22 or newer:

```
npm ci
npm run build
```

Use `npm run build -- --watch` while editing. With Docker Compose, the
`frontend` service does this for you.

Deployments must run the same build before `collectstatic`. On Heroku, add the
Node buildpack ahead of the Python one:

```
heroku buildpacks:add --index 1 heroku/nodejs
```

### 4. Run migrations

This will update your database with the latest model changes.

```
python manage.py migrate
```

### 5. Start the server

```
python manage.py runserver
```

### 6. Open the local server

Visit your browser at http://127.0.0.1:8000/ to see the website! Now you're all set to start contributing.
