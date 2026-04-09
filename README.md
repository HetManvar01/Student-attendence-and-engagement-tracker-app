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

<img width="1888" height="752" alt="Screenshot 2026-04-09 165453" src="https://github.com/user-attachments/assets/2c02d1d0-cc5f-4fb1-bc68-129ea58dc906" />
<img width="1890" height="870" alt="Screenshot 2026-04-09 165822" src="https://github.com/user-attachments/assets/470cdc74-6cf9-45a5-95da-6fa110aabafa" />
<img width="1905" height="867" alt="Screenshot 2026-04-09 173235" src="https://github.com/user-attachments/assets/9814ec3e-0746-46e4-9694-177d5022de69" />
<img width="1898" height="823" alt="Screenshot 2026-04-09 173341" src="https://github.com/user-attachments/assets/2a6ce42e-972a-48f3-be1f-8d6f66f07eab" />
<img width="1903" height="836" alt="Screenshot 2026-04-09 173444" src="https://github.com/user-attachments/assets/39ec70ee-45f9-4fbf-9135-0b8aacb1653d" />
<img width="1911" height="846" alt="Screenshot 2026-04-09 173600" src="https://github.com/user-attachments/assets/8950b64a-d6cf-43b1-897c-4c4b093cd256" />
<img width="1902" height="836" alt="Screenshot 2026-04-09 173634" src="https://github.com/user-attachments/assets/f349336f-4399-4323-bd59-dacbce815dfb" />
<img width="1907" height="848" alt="Screenshot 2026-04-09 173748" src="https://github.com/user-attachments/assets/401a4e65-e34c-41ec-9e0c-fa2510b91b4c" />










