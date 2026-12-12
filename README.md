# Description
Telegram Bot to track real-time stats of Genshin Impact:
- Resin, teapot, expeditions and daily notes (including meeting points and
  archon quest). The notes show the time remaining and the estimated end time, in
  the `timezone` set in the configuration.
- Diary, spiral abyss and gift code redemption.
- Profile and statistics.
- Characters: paginated list and detail view.
- Imaginary Theater: current and previous season.
- Stygian Onslaught: current season only.
- Calendar: banners, events and challenges.
- Daily check-in: manual claim and status, plus automatic claim.
- Notifications: the Notifications menu has Daily Check-in and Mimo toggles.
  They only silence the notice; the action still runs.
- Official announcements.
- Traveler's Mimo: optional automatic tasks and points claim.

# Requirements
- Python 3.12 or newer.
- [uv](https://docs.astral.sh/uv/) to manage dependencies.
- Optional: Docker with Compose, to run the bot in a container.

# BotFather set up
Create a bot with [@BotFather](https://t.me/BotFather). The bot publishes its commands automatically on startup and removes them on shutdown, so there is no need to set them manually. The list below is kept as a reference:
```
help - List of commands.
menu - Interact with me using UI.
redeem - Redeem the gift code.
checkin - Claim the daily check-in reward and show its status
set - Set resin/teapot/updates values.
get - Get resin/teapot/updates values.
autodeletenotification - Auto-delete bot notifications after N hours.
```

# Install
Install the dependencies (creates `.venv` from `uv.lock`):

    uv sync

# Configuration
The bot reads a TOML file, by default `config/config.toml`. Create it from
the template and replace the dummy values:

    cp config/config.template.toml config/config.toml

> **Never commit `config/config.toml`.** It contains tokens that give access
> to your HoYoLAB account. Treat every token as a secret.

The file has three sections plus one table per account.

### `[bot-settings]`
- **log-level**: Logging verbosity (`INFO`, `DEBUG`, ...).
- **use-webhooks**: `true` to receive updates through webhooks, `false` to
  use polling.
- **webhook-url**: Public URL Telegram sends updates to. Required when
  `use-webhooks = true`.
- **webhook-listen**: Local address the webhook server binds to.
- **webhook-port**: Local port of the webhook server. Telegram only accepts
  443, 80, 88 or 8443 for the public URL.
- **webhook-url-path**: Optional path appended to the webhook URL.
- **webhook-secret-token**: Optional secret checked on every update.
- **webhook-cert**: Optional path to your certificate (can be self-signed).
- **timezone**: Your timezone as a
  [TZ database name](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones#List),
  e.g. `Europe/Madrid`.
- **daily-checkin**: `true` to claim the HoYoLAB daily reward automatically.
- **daily-checkin-hour** / **daily-checkin-minute**: Time of the daily
  check-in, in the timezone used by HoYoLAB daily reset (Asia/Shanghai,
  UTC+8). Defaults: `0` and `10`.
- **mimo-auto**: `false` by default. If `true`, the bot completes the
  completable Traveler's Mimo tasks and claims its points every day, 30
  minutes after the check-in time. It writes to the account; it never buys
  or draws anything.

### `[telegram-settings]`
- **token**: Bot token from [@BotFather](https://t.me/BotFather).

### `[paths-settings]` (optional)
- **data-dir**: Directory for the bot data. Default `data`.
- **database**: Optional path to the SQLite file. Default `data/paimon.db`.

### `[genshin-accounts.<telegram-chat-id>]`
One table per user. The key is your Telegram chat id, which you can get
from bots like [@getmyid_bot](https://t.me/getmyid_bot).

```toml
[genshin-accounts.123456789]
alias = "My account"
uid = 700000000
login-uid = 123456789
login-token = "REPLACE"
cookie-token = "REPLACE"
# stoken = "REPLACE"
```

- **alias**: Human-readable name of the account.
- **uid**: In-game UID of the account.
- **login-uid**: HoYoLAB account id. Its value is the `ltuid` cookie.
- **login-token**: HoYoLAB login token. Its value is the `ltoken` cookie.
  (The values are the `ltuid` and `ltoken` HoYoLAB cookies; in the TOML they are named `login-uid` and `login-token`.)
- **cookie-token**: HoYoLAB cookie token (`cookie_token` cookie).
- **stoken**: Optional. Used to renew `cookie-token` when it expires. With v2 tokens it is the `v2_...` value and requires **login-mid**; without them `/redeem` cannot renew the cookie.
- **login-mid** (optional): HoYoLAB `ltmid_v2` cookie. Needed only with v2 tokens.

The cookies can be obtained following the tutorial from
[genshin.py](https://thesadru.github.io/genshin.py/authentication/):

- **login-uid** (`ltuid`) and **login-token** (`ltoken`): from [hoyolab.com](https://www.hoyolab.com/genshin).
- **cookie-token** and **uid**: from
  [genshin.hoyoverse.com](https://genshin.hoyoverse.com/en/gift).
- **stoken**: obtained with `genshin.Client.login_with_password`
  ([example](https://thesadru.github.io/genshin.py/authentication#example)).

The values can be v2 tokens (`v2_...`) or legacy ones. The bot picks the
cookie names (`*_v2` or classic) automatically from the token prefix.

A renewed cookie is stored in the database, the configuration file is never
rewritten.

# Run
Start the bot with either entry point:

    uv run paimon-bot
    uv run python -m paimon_bot

To use another configuration file:

    uv run paimon-bot --config /path/to/config.toml

> **Note:** If you use webhooks on port 80 or 88, you may need to run the bot
> as superuser (**sudo**).

# Docker
The image is multi-stage, based on `python:3.12-alpine`, and runs as a
non-root user (uid 1000) with `read_only`, `cap_drop: ALL` and
`no-new-privileges` set in the compose file.

Before starting, make sure `config/config.toml` exists (see
[Configuration](#configuration)) and that `data/` is writable by uid 1000:

    mkdir -p data && chown 1000:1000 data

Start the bot from the repository root:

    docker compose -f docker/docker-compose.yaml up -d --build

To avoid passing `-f` every time, export the variable once:

    export COMPOSE_FILE=docker/docker-compose.yaml

Follow the logs and stop the bot:

    docker compose -f docker/docker-compose.yaml logs -f
    docker compose -f docker/docker-compose.yaml down

Mounts:
- `config/config.toml` (read-only) at `/app/config/config.toml`.
- `data/` at `/app/data`.

Webhooks: port 8443 is published only on `127.0.0.1:8443`. Put a reverse
proxy in front of it and set `webhook-listen = "0.0.0.0"` in
`[bot-settings]` so the server listens inside the container. With polling,
no port is needed.

# Migrate an old database
To import the data of the previous version (`paimon.db`) into the new
database:

    uv run python scripts/migrate_legacy_db.py --source paimon.db --target data/paimon.db

The source file is not modified.

Existing databases created by earlier versions of the bot are migrated
automatically; no manual step is needed.

# Bot commands
- `/start`, `/help` - List of commands.
- `/menu` - Interact with the bot using the UI.
- `/redeem <code>` - Redeem a gift code.
- `/set <resin|teapot|updates> <value>` - Set the value and the notification
  thresholds. Defaults: resin 150, teapot 2200, updates 240 minutes.
- `/get <resin|teapot|updates>` - Get the current value.
- `/checkin` - Claim the daily check-in reward and show its status.
- `/autodeletenotification <hours>` - Delete the notifications sent by the bot
  after N hours. Default 6, `0` disables it, maximum 48. Only bot notifications
  (alerts, check-in, Mimo) are affected, not replies to commands. Pending
  deletions are lost if the bot restarts.

> **Note:** The bot does not cache HoYoLAB responses; data is always fresh.
> The main menu has 11 entries in 2 columns.

# Contributing
- Run the quality gate before sending changes: `ruff format`, `ruff check` and
  `basedpyright` (strict mode), configured in `pyproject.toml`.
- Dependencies are managed with `uv add` / `uv remove`.

# License
    Copyright (c) 2021-2026 scmanjarrez. All rights reserved.
    This work is licensed under the terms of the MIT license.

For a copy, see
[LICENSE](LICENSE).
