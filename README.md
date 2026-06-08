# 🤖 AI Resume Analyser — Setup Guide

## آسان شروعات / Quick Start

### Step 1: Python Install karo (agar nahi hai)
Python 3.8+ required: https://python.org/downloads

### Step 2: Dependencies Install karo
Terminal/CMD mein project folder mein jao aur yeh run karo:

```bash
pip install flask pdfplumber PyPDF2 python-docx werkzeug
```

### Step 3: App Run karo

```bash
python app.py
```

### Step 4: Browser Open karo
```
http://localhost:5000
```

---

## 📋 Features / Features

✅ **Multiple Resume Upload** — PDF, DOCX, TXT support
✅ **AI Skill Matching** — Job requirements se resume match karta hai
✅ **Smart Email Extraction** — Resume se email automatically nikalta hai
✅ **Auto Interview Email** — Exactly 3 din baad ka time deta hai
✅ **Beautiful Dashboard** — Colorful, easy-to-use interface
✅ **Score-based Filtering** — High/Medium/Low match filter
✅ **Bulk Email Send** — Ek click mein sabko email
✅ **CSV Export** — Results download karo

---

## 📧 Email Setup (Gmail)

1. Gmail account mein jao
2. **Settings > Security > 2-Step Verification** ON karo
3. **App Passwords** mein jao
4. **Mail** select karo, password generate karo
5. Woh 16-character password dashboard mein **Email Settings** mein daalo

---

## 🗂️ Project Structure

```
resume_analyser/
├── app.py              → Main Flask server
├── resume_parser.py    → Resume text extract karta hai
├── ai_matcher.py       → Job se match score calculate karta hai
├── config.py           → Settings
├── requirements.txt    → Dependencies
├── templates/
│   ├── dashboard.html  → Main dashboard
│   └── job_setup.html  → Job configuration page
├── uploads/            → Uploaded resumes yahan save hote hain
└── results/            → Analysis results JSON mein save hote hain
```

---

## 🔧 Workflow / Kaise Use Karo

1. **Job Setup** → Apni job ki details bharo (title, skills, experience)
2. **Upload** → Multiple resumes upload karo
3. **Analyse** → AI automatically score calculate karega
4. **Review** → Dashboard mein results dekho
5. **Send Emails** → Qualified candidates ko interview invitation bhejo
   (Automatically 3 din baad ka time milega)

---

## ⚠️ Common Issues

**PyPDF2 error**: `pip install PyPDF2 --upgrade`
**DOCX error**: `pip install python-docx`
**Port busy**: `python app.py` mein port change karo: `app.run(port=5001)`
**Gmail auth error**: App Password use karo, normal password nahi

---

## 📞 Support
Resume text extract nahi ho raha? Make sure PDF text-based ho, scanned image nahi.
