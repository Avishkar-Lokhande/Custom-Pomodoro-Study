# 🌸 Study Timer

A personal Pomodoro-style study timer built with Streamlit.  
Tracks every session in a Google Sheet so your history persists forever.

---

## Features

- **Custom durations** — Focus, Short Break, Long Break, or any free-form time
- **Soft bell sound** when the timer ends (Web Audio API, no extra files needed)
- **Session labels** — jot down what you're studying before you start
- **Google Sheets history** — every completed session is logged automatically
- **Stats dashboard** — today's focus, this week's focus, session count, daily bar chart, mode breakdown donut
- **Export to CSV** — download your full history any time
- **Muted lavender + cream UI** — calm, distraction-free aesthetic

---

## Quick Start (local)

```bash
# 1. Clone / open the folder
cd "pomodoro study timer"

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your secrets (see Google Sheets setup below)
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# then edit secrets.toml with your credentials

# 4. Run
streamlit run main.py
```

---

## Google Sheets Setup (one-time, ~5 min)

### Step 1 — Create a Google Cloud project

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Click **Select a project → New Project**, give it any name, click **Create**
3. Make sure that new project is selected

### Step 2 — Enable the APIs

1. In the left menu go to **APIs & Services → Library**
2. Search for **Google Sheets API** → Enable it
3. Search for **Google Drive API** → Enable it

### Step 3 — Create a Service Account

1. Go to **APIs & Services → Credentials**
2. Click **+ Create Credentials → Service Account**
3. Give it any name (e.g. `study-timer-bot`), click **Create and Continue**
4. Skip the optional role/user steps → click **Done**
5. Click on the service account you just created
6. Go to the **Keys** tab → **Add Key → Create new key → JSON**
7. A `.json` file will download — keep it safe

### Step 4 — Create the Google Sheet

1. Go to [sheets.google.com](https://sheets.google.com) and create a blank spreadsheet
2. Name it anything (e.g. `Study Timer History`)
3. Copy the **Sheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/  ←THIS_LONG_ID→  /edit
   ```
4. Share the sheet with the service account email
   (it looks like `something@your-project.iam.gserviceaccount.com`)
   — give it **Editor** access

### Step 5 — Fill in secrets.toml

Open `.streamlit/secrets.toml` and paste the values from the downloaded JSON key:

```toml
[gcp_service_account]
type                        = "service_account"
project_id                  = "..."       # from the JSON
private_key_id              = "..."
private_key                 = "-----BEGIN RSA PRIVATE KEY-----\n...\n-----END RSA PRIVATE KEY-----\n"
client_email                = "...@....iam.gserviceaccount.com"
client_id                   = "..."
auth_uri                    = "https://accounts.google.com/o/oauth2/auth"
token_uri                   = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url        = "..."

[sheets]
spreadsheet_id = "YOUR_SHEET_ID_FROM_STEP_4"
```

> **Important:** The `private_key` value must keep the literal `\n` characters exactly as they appear in the JSON file.

---

## Deploy on Streamlit Community Cloud

1. Push this repo to **GitHub** (make sure `secrets.toml` is in `.gitignore` — it already is)
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Choose your repo, branch (`main`), and set **Main file path** to `main.py`
4. Click **Advanced settings → Secrets** and paste the entire contents of your `secrets.toml` there
5. Click **Deploy** — done ✅

Your app will be live at `https://your-app-name.streamlit.app`

---

## .gitignore

Make sure this is in your `.gitignore`:

```
.streamlit/secrets.toml
__pycache__/
*.pyc
.env
```

---

## File Structure

```
pomodoro study timer/
├── main.py                          ← the entire app
├── requirements.txt
├── .streamlit/
│   ├── config.toml                  ← theme colours
│   ├── secrets.toml                 ← your credentials (NOT on GitHub)
│   └── secrets.toml.example         ← template (safe to commit)
└── README.md
```
