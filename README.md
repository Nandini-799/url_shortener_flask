# 🔗 URL Shortener

A full-stack URL shortener web app built with Flask and MySQL. Users can register, log in, and convert long URLs into short, shareable links — complete with QR codes, click tracking, custom aliases, and link expiry.

## 🌟 Features

- **User Authentication** — Secure registration and login with hashed passwords (Werkzeug)
- **URL Shortening** — Convert long URLs into short 6-character codes
- **Custom Aliases** — Optionally choose your own short code instead of a random one
- **Link Expiry** — Set links to automatically expire after 1, 7, or 30 days
- **QR Code Generation** — Every shortened link comes with an auto-generated QR code
- **Click Tracking** — See how many times each link has been clicked
- **Activate / Deactivate Links** — Toggle any link on or off without deleting it
- **Delete Links** — Permanently remove a link and its QR code
- **Search** — Quickly find links by original URL or short code
- **Dashboard** — View total URLs, active URLs, and QR code stats at a glance

## 🛠️ Tech Stack

- **Backend:** Python, Flask
- **Database:** MySQL (Flask-MySQLdb)
- **Auth:** Werkzeug password hashing, Flask sessions
- **QR Codes:** `qrcode` + `Pillow`
- **Frontend:** HTML, CSS, vanilla JavaScript
- **Config:** Environment variables via `python-dotenv`

## 📸 Screenshots

| Home Page | Dashboard |
|---|---|
| _add screenshot here_ | _add screenshot here_ |

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- MySQL Server

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Nandini-799/url_shortener_flask.git
   cd url_shortener_flask
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up the database**

   Run the schema file in your MySQL client:
   ```bash
   mysql -u root -p < schema.sql
   ```

4. **Configure environment variables**

   Copy the example file and fill in your own values:
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` with your MySQL credentials and a secret key:
   ```
   MYSQL_HOST=localhost
   MYSQL_USER=root
   MYSQL_PASSWORD=your_password
   MYSQL_DB=url_shortener
   SECRET_KEY=your_secret_key
   BASE_URL=http://127.0.0.1:5000
   ```

5. **Run the app**
   ```bash
   python app.py
   ```

6. Open your browser at `http://127.0.0.1:5000`

## 📂 Project Structure

```
url_shortener/
├── app.py                 # Main Flask application
├── config.py               # Loads environment variables
├── schema.sql               # Database schema
├── requirements.txt
├── templates/               # HTML templates
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── create_url.html
│   └── 404.html
├── static/
│   ├── css/style.css
│   └── js/script.js
└── qr_codes/                # Generated QR code images
```

## 🔒 Security Notes

- Passwords are hashed before storage — never stored in plain text
- Database credentials and secret keys are kept in a `.env` file (excluded from version control)
- URLs are validated before shortening to prevent invalid input
- Custom aliases are restricted to a safe character set and length

## 🙋 Author

**Deepagari Nandini**
