# Sprint Framework

A Python-based end-to-end test automation framework covering UI, REST API, and integration layers for the [Notes practice app](https://practice.expandtesting.com/notes/app).

Built during the Capgemini Left Shift Training Program.

---

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.12 |
| UI automation | Selenium 4 (Selenium Manager — no manual driver setup) |
| Test runner | pytest + pytest-order + pytest-xdist |
| API testing | requests (via custom APIClient) |
| Reporting | Allure |
| Config | YAML + python-dotenv |
| Logging | Python logging with RotatingFileHandler |

---

## Project structure

```
Sprint_Framework/
├── api/
│   ├── api_client.py          # Base HTTP client (requests.Session wrapper)
│   ├── auth_api.py            # /users/login endpoint
│   └── notes_api.py           # Notes CRUD endpoints
├── config/
│   ├── env.py                 # ConfigReader — loads YAML + .env substitution
│   └── env.yaml               # URLs and test data (no secrets)
├── fixtures/
│   ├── browser_fixtures.py    # WebDriver setup/teardown (function scope)
│   └── api_fixture.py         # Authenticated API session (session scope)
├── pages/                     # Page Object Model
│   ├── base_page.py           # Reusable actions: click, enter_text, scroll, dismiss_ads
│   ├── login_page.py
│   ├── create_note_page.py
│   ├── edit_page.py
│   └── delete_page.py
├── tests/
│   ├── ui/                    # Selenium UI tests  (order 1–7)
│   ├── api/                   # REST API tests     (order 8–14)
│   └── integration/           # Cross-layer tests  (order 15–16)
├── utils/
│   ├── loggers.py             # Rotating console + file logger
│   ├── screenshot.py          # Screenshot helper (called on assertion failure)
│   └── performance.py         # Navigation Timing API wrapper
├── reports/
│   └── allure-results/        # Generated — gitignored
├── screenshots/               # Generated — gitignored
├── conftest.py                # Imports fixtures for global availability
├── pytest.ini                 # Markers, ordering, Allure output path
├── requirements.txt
├── .env.example               # Template — copy to .env and fill in credentials
└── .gitignore
```

---

## Setup

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/<your-username>/Sprint_Framework.git
cd Sprint_Framework
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> Selenium 4.6+ includes Selenium Manager, which automatically downloads the correct ChromeDriver. No manual setup required.

### 3. Configure credentials

```bash
cp .env.example .env
```

Open `.env` and fill in your registered account credentials for the practice site:

```
TEST_EMAIL=your_email@example.com
TEST_PASSWORD=YourPassword123
```

The `.env` file is gitignored and never committed. The `config/env.yaml` only contains non-sensitive test data (URLs, note titles, categories) and references credentials as `${TEST_EMAIL}` placeholders that `ConfigReader` substitutes at runtime.

---

## Running tests

### Run the full suite (all 16 tests in order)

```bash
pytest
```

### Run by layer

```bash
pytest -m ui               # UI tests only          (7 tests, orders 1–7)
pytest -m api              # API tests only          (3 tests, orders 8–10)
pytest -m negative_api     # Negative API tests      (4 tests, orders 11–14)
pytest -m integration      # Integration tests       (2 tests, orders 15–16)
```

### Run a specific test file

```bash
pytest tests/ui/test_login.py
pytest tests/api/test_create_note_api.py
```

### Run in parallel (requires pytest-xdist)

```bash
pytest -n 4
```

> Note: parallel execution is safe for API tests. UI tests share browser state (login session flows into note creation), so run them ordered (`pytest -m ui`) rather than in parallel.

---

## Test coverage

| Order | Test | Layer | What it verifies |
|---|---|---|---|
| 1 | `test_invalid_login` | UI | Invalid credentials stay on login page |
| 2 | `test_valid_login` | UI | Valid credentials land on notes dashboard |
| 3 | `test_valid_note` | UI | Note created with correct title + description |
| 4 | `test_invalid_note` | UI | Empty title triggers validation error |
| 5 | `test_valid_edit_note_ui` | UI | Note title updates correctly |
| 6 | `test_invalid_edit_note_ui` | UI | Short title / empty description blocked |
| 7 | `test_delete_note_ui` | UI | Note count decreases by 1 after deletion |
| 8 | `test_create_note` | API | POST /notes returns 200 with correct data |
| 9 | `test_edit_note` | API | PUT /notes/{id} returns updated fields |
| 10 | `test_get_all_notes` | API | GET /notes returns list, response < 2 s |
| 11 | `test_login_invalid_password` | API (negative) | Wrong credentials return 401 |
| 12 | `test_get_notes_without_token` | API (negative) | Missing token returns 401 |
| 13 | `test_create_note_missing_title` | API (negative) | Empty title returns 400 |
| 14 | `test_delete_nonexistent_note` | API (negative) | Fake note ID returns 400/404 |
| 15 | `test_validate_note` | Integration | Note created via UI appears in API response |
| 16 | `test_delete_and_validate` | Integration | Note deleted via API disappears from UI |

---

## Allure reporting

### Generate and open the report

```bash
# Run tests (results land in reports/allure-results/)
pytest

# Serve the report locally (requires Allure CLI)
allure serve reports/allure-results
```

### Install Allure CLI

```bash
# macOS
brew install allure

# Windows (Scoop)
scoop install allure

# Or download from https://github.com/allure-framework/allure2/releases
```

---

## Logging

Test logs are written to `reports/logs/test_log.log` (rotating, max 3 MB × 3 backups) and mirrored to the console. The log directory is created automatically on first run. Log files are gitignored.

Format: `2026-06-13 10:22:01,345 - root - [INFO] - Starting test_valid_login`

---

## Architecture notes

**BasePage** centralises all Selenium interactions. Key design decisions:

- `click()` scrolls the target into view, calls `dismiss_ads()` to remove any ad iframes that intercept clicks, then falls back to a JavaScript click if the normal click raises an exception.
- `dismiss_ads()` removes Google Ad iframes (`aswift_*`) and Chrome DevTools panel overlays (`grippy-host`) via `execute_script` — necessary because the practice site serves ads that block interaction.
- All waits use `WebDriverWait` with explicit `expected_conditions`. `sleep()` calls remain in a small number of places as a short-term workaround; replacing them with `EC.url_to_be()` or `EC.staleness_of()` is the planned next step.

**APIClient** wraps `requests.Session` with a base URL and uniform `verify=False` — intentional for the practice site which uses a self-signed certificate in some environments.

**Fixture scopes** are set deliberately: `setup_and_teardown` is `function`-scoped (fresh browser per test), while `api_client` is `session`-scoped (one login + token reused across all API tests, avoiding redundant auth calls).

---

## Contributing

1. Fork the repo and create a branch: `git checkout -b feat/your-feature`
2. Copy `.env.example` → `.env` and fill in credentials
3. Run `pytest` to confirm all 16 tests pass
4. Open a pull request

---

## License

MIT
