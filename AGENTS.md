# Notes for coding agents

The README covers running the app. This file is about checking changes in a real browser.

## Before you start

```bash
docker compose up -d
```

`app` is only a shell. If nothing answers on <http://localhost:8000>, start the server in it:

```bash
docker compose exec -d app python manage.py runserver 0.0.0.0:8000
```

**Check which database you are on** first (see "Check before you touch the database" in the README). The steps below create users and records.

- After changing `vite.config.js` or `package.json`, run `docker compose restart frontend`; the watcher does not pick those up.
- `frontend/` is rebuilt by the `frontend` service into `main/static/main/dist`. After editing, wait for `built in …` in `docker compose logs --tail 5 frontend`.
- Templates, `main/static/` and Python changes are picked up without a restart.
- Maps need `DISTR_MAPBOX_KEY` and `MAPBOX_USER_NAME` in `local.env`.

## Browser checks

`scripts/browser_check.mjs` drives headless Chromium with Node 22+ and no packages. Install the browser once:

```bash
npx playwright install chromium-headless-shell
```

Load a page, print errors and failed requests, and take a screenshot:

```bash
node scripts/browser_check.mjs http://localhost:8000/faq --shot=/tmp/faq.png
```

It exits with 1 if the page throws. Look at the screenshot too: a page can be broken without any error. Check phone widths with `--width=420`.

To click through something, pass `--run=steps.js`. The file is the body of an async function that runs in the page, with `sleep(ms)` and `click(selector)` available:

```js
await click('[data-toggle="collapse"]');
return { open: document.querySelectorAll(".collapse.show").length };
```

Keep step files and screenshots out of the repository.

Things to know:

- Maps load slowly under software rendering. Use `--wait=15000` before judging a map page.
- A step cannot follow a navigation. Load the destination URL in a second run.
- `http 4xx` lines name the URL without its query, which may hold a token.
- The script cannot type trusted keystrokes. Set `input.value` and dispatch an `input` or `keydown` event.

## Signed-in pages

The entry form, dashboard and "My Communities" need a session. Create a throwaway user and session in the local database:

```bash
docker compose exec -T app python manage.py shell <<'EOF'
from django.contrib.auth import BACKEND_SESSION_KEY, HASH_SESSION_KEY, SESSION_KEY
from django.contrib.sessions.backends.db import SessionStore
from main.models import User

user, _ = User.objects.get_or_create(username="browser-check", defaults={"email": "browser-check@example.invalid"})
session = SessionStore()
session[SESSION_KEY] = str(user.pk)
session[BACKEND_SESSION_KEY] = "django.contrib.auth.backends.ModelBackend"
session[HASH_SESSION_KEY] = user.get_session_auth_hash()
session.create()
print(session.session_key)
EOF
```

```bash
node scripts/browser_check.mjs http://localhost:8000/entry/al --session=<key> --shot=/tmp/entry.png
```

Organization pages also need an `Organization`, a `Membership` with `is_org_admin=True`, and usually a `Drive` (see `main/models.py`). Delete everything you created when you are done; deleting the user removes its memberships, but not organizations:

```bash
docker compose exec -T app python manage.py shell -c 'from main.models import User; User.objects.filter(username="browser-check").delete()'
```
