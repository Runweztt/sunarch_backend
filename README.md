# SunArch Group — Backend API

Flask API for the SunArch Group website. Handles contact form submissions and appointment booking. Designed for deployment on Vercel.

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/contact` | Contact form submission |
| POST | `/api/appointment` | Appointment booking |

---

## Local Development

### 1. Create and activate virtual environment
```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment variables
```bash
cp .env.example .env
# Edit .env with your values
```

### 4. Run the development server
```bash
python app.py
```
The API will be available at `http://localhost:5000`.

---

## Deployment on Vercel

### Prerequisites
- Vercel CLI installed: `npm i -g vercel`
- Vercel account

### Deploy
```bash
cd backend
vercel
```

Follow the prompts. On first deploy, Vercel will detect the `vercel.json` configuration.

### Set Environment Variables on Vercel
```bash
vercel env add SECRET_KEY
vercel env add ALLOWED_ORIGINS
vercel env add NOTIFICATION_EMAIL
# Add SMTP variables if using email sending
```

Or set them via the Vercel dashboard under **Settings → Environment Variables**.

---

## Connecting the Frontend

In the frontend `.env` (or `.env.local`):
```
VITE_API_URL=https://your-backend.vercel.app
```

The frontend forms use this variable to call:
- `POST ${VITE_API_URL}/api/contact`
- `POST ${VITE_API_URL}/api/appointment`

---

## Adding Email Sending

1. Set the `SMTP_*` environment variables in your `.env`
2. The `services/email_service.py` will automatically switch from console logging to real SMTP delivery

Supported SMTP providers:
- Gmail (use an App Password)
- Outlook / Office 365
- SendGrid SMTP
- Mailgun SMTP

---

## Adding a Database

The current implementation stores submissions in memory (reset on each cold start).

To add persistent storage:

1. Install your preferred ORM: `pip install sqlalchemy flask-sqlalchemy`
2. Add `DATABASE_URL` to environment variables
3. Replace the `_contact_submissions` and `_appointments` lists in the routes with database models
4. Run migrations on deploy

---

## Project Structure

```
backend/
├── app.py                  # Flask application factory
├── requirements.txt        # Python dependencies
├── vercel.json             # Vercel deployment config
├── .env.example            # Environment variable template
├── routes/
│   ├── health.py           # GET /api/health
│   ├── contact.py          # POST /api/contact
│   └── appointment.py      # POST /api/appointment
├── services/
│   └── email_service.py    # Email notification (SMTP + mock)
└── utils/
    └── validators.py       # Input validation and sanitization
```
