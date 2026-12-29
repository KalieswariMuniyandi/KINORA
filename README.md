# KINORA – Secure Family Records Management System

KINORA is a web-based family records management system designed to securely organize and manage family information, member profiles, and important family documents in one centralized platform.

## ✨ Features

- Secure user authentication and login
- Master Admin dashboard
- Family account management
- Family profile management
- Add, edit, and delete family members
- Upload, preview, edit, and delete family documents
- Organized family information management
- Secure document storage

## 🛠️ Technologies Used

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Flask
- **Database:** SQLite
- **ORM:** SQLAlchemy
- **Database Migrations:** Flask-Migrate
- **Version Control:** Git and GitHub

## 📁 Project Structure

```text
KINORA/
├── app/
│   ├── routes/
│   ├── templates/
│   ├── static/
│   ├── models/
│   └── services/
├── migrations/
├── tests/
├── config.py
├── create_admin.py
├── requirements.txt
├── run.py
├── .env.example
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/KalieswariMuniyandi/KINORA.git
cd KINORA
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Set a secure `SECRET_KEY` and configure the required environment variables.

### 6. Run the Application

```bash
python run.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 🔐 Security

- Environment-based secret key configuration
- Private environment variables excluded from version control
- Secure document upload handling
- File validation
- Protected application routes

## 🎨 User Interface

KINORA follows an Emerald Green and Champagne Gold visual theme, providing a clean and professional user experience.

## 👩‍💻 Developer

**Kalieswari M**

GitHub: [KalieswariMuniyandi](https://github.com/KalieswariMuniyandi)

## 📄 License

This project is developed for educational and project submission purposes.
