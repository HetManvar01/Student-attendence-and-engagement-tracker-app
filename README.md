# 🎓 AttendIQ — Student Attendance & Engagement Tracker
**CEC-3 Project | Python Streamlit Web Application**

---

## 📁 File Structure
```
CEC-3_App/
├── app.py            ← Main application (entry point)
├── auth.py           ← Authentication logic (login, signup, hashing)
├── database.py       ← SQLite CRUD operations
├── utils.py          ← Constants, CSV export helpers
├── requirements.txt  ← Python dependencies
└── README.md         ← This file
```

---

## 🚀 How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Launch the app
```bash
streamlit run app.py
```

The app will open automatically in your browser at **http://localhost:8501**

---

## ✨ Features

| Feature | Details |
|---|---|
| **Authentication** | Secure login, signup, logout with SHA-256 password hashing |
| **Roles** | `student` — views own records; `faculty` — full control |
| **Mark Attendance** | Per-student or bulk class entry (date, subject, present/absent) |
| **Engagement Flags** | Faculty adds flags (`Active Participation`, `Late Submission`, etc.) with notes |
| **Dashboard** | Interactive Plotly charts — bar, pie, line charts |
| **Export** | Download attendance & engagement data as `.csv` |
| **Database** | SQLite — zero configuration, portable |

---

## 👤 Test Accounts

Create accounts via the **Sign Up** tab on the login screen.  
- Create one **faculty** account to mark attendance and log engagement.  
- Create one or more **student** accounts to view personal dashboards.

---

## 📸 Screenshots

1. `screenshot_1_login.png`    — Login / Sign Up screen
2. `screenshot_2_mark.png`     — Faculty marking attendance
3. `screenshot_3_dashboard.png`— Student dashboard with charts
