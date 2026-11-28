# OPSC Prep — MySQL edition

Local Streamlit app for Prelims and Mains. Python 3.11/3.12 and MySQL Server 8+ required. Workbench is a client, not the database server.

1. Start MySQL Server. Connect in Workbench as root and execute database.sql once on a fresh database. It creates four tables, 16 starter subjects, two chapters and sample questions. Do not rerun against an existing installation.
2. Replace the password placeholder in create-user.sql and execute it once. This creates a restricted application user. Alternatively use an existing MySQL user with access to opsc_prep.
3. Open this folder in VS Code and run in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

4. Edit .env with your MySQL username/password and a different strong admin password. Keep it private. Default port is 3306.
5. Run:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Open http://localhost:8501. Choose Admin in sidebar and sign in. Add subjects, chapters, MCQs and Mains questions. To import Excel, choose subject and chapter then Excel import. Use mcq-template.xlsx, retain headers, replace sample rows. Maximum 1000 rows and 2 MB; all rows validated before transactional insert. Reimporting duplicates rows. Delete dependent questions before deleting a chapter, and chapters before deleting a subject.

Student practice includes scores, accuracy, bookmarks, incorrect question filtering, reset, Mains word count and guidance. These student states are session-only; question bank is permanent. No individual accounts or public hosting. Local admin password is not production authentication. Do not expose MySQL or this local app to the internet. Starter syllabus is not exhaustive or officially verified.

Troubleshooting: check MySQL service, port, database name, credentials and permissions in Workbench. Python syntax and archive checks are not live integration tests.
