# Email Bot

Bot untuk kirim email otomatis via Gmail.

## Setup

1. Clone repo ini
2. Copy `.env.example` → `.env` dan isi dengan kredensial kamu
3. Download `credentials.json` dari Google Cloud Console
4. Install dependencies: `pip install -r requirements.txt`
5. Jalankan `authenticate.py` untuk generate `token.pickle`
6. Siapkan `daftar.csv` dengan kolom: `name, email`

## Format CSV

| name | email |
|------|-------|
| Budi | budi@example.com |
