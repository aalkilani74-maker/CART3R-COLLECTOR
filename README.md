
# CART3R COLLECTOR

A simple, consent-based data collection application with a black and red interface.

## Features

- User submission form.
- Collects name, email, phone number, and message.
- Optional username or account link.
- SQLite database storage.
- Admin dashboard protected by HTTP Basic Authentication.
- Rate limiting to reduce spam.
- Arabic interface.

## Requirements

- Python 3.10 or newer.
- pip.

## Installation

Clone the repository:

```bash
git clone https://github.com/aalkilani74-maker/CART3R-COLLECTOR.git
cd CART3R-COLLECTOR
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Configure these variables:

- ADMIN_USERNAME: Admin dashboard username.
- ADMIN_PASSWORD: Admin dashboard password.
- DATABASE_URL: Database connection URL.

## Run Locally

```bash
uvicorn app.main:app --reload
```

Open:

http://127.0.0.1:8000

## Routes

- `/` - Public submission form.
- `/submit` - Submit information.
- `/admin` - Admin dashboard.
- `/health` - Health check.

## Privacy and Security

- Submissions must be voluntary and based on informed consent.
- Never request passwords, verification codes, or payment information.
- Protect administrator credentials.
- Use HTTPS when deployed publicly.
- Collect only information that is necessary.

## Deployment

The project includes a `render.yaml` configuration for Render deployment.

Review the deployment settings and environment variables before publishing.

## License

Educational project.
