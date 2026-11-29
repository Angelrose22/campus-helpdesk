# Smart Campus Helpdesk: Real-Time Complaint Management and Analytics System
MCA411-2 Python Programming | Component 3 (CIA 3) | CHRIST (Deemed to be University)

## Run
- Windows: double-click `run.bat`
- Mac/Linux: `./run.sh`
- Manual: `pip install -r requirements.txt` then `python -m streamlit run app.py`

Opens at http://localhost:8501. A demo database (`helpdesk.db`) with 90 sample tickets is created on first run.

## Login and roles
| Role | Email | Password |
|------|-------|----------|
| Admin | admin@christuniversity.in | admin123 |
| Staff (IT Support) | staff.it@christuniversity.in | Staff@123 |
| Staff (other teams) | staff.maintenance@ / staff.hostel@ / staff.office@ / staff.housekeeping@ christuniversity.in | Staff@123 |
| Student (demo) | student@christuniversity.in | student123 |

Students create their own account from the **Sign up** tab. Staff accounts are created by the admin (Admin Panel > Staff accounts).
Passwords are stored as salted PBKDF2 hashes. Set `ADMIN_PASSWORD` in Streamlit secrets when deploying.

## Complaint workflow
1. **Student** raises a complaint (status Open, Unassigned).
2. **Admin** reviews it in the Admin Panel and assigns it to a staff team.
3. **Staff** of that team sees it in "Assigned Tickets", marks it In Progress, then Resolved with a remark.
4. **Student** tracks it live: Raised > Assigned > In Progress > Resolved. Admin monitors everything on the Live Dashboard.

## Pages per role
- **Student:** Raise Complaint, Track Ticket
- **Staff:** Assigned Tickets (update status), Resolved History
- **Admin:** Live Dashboard, Admin Panel (assign tickets, manage staff accounts, status override)

## Features
- Login / Sign up page with the CHRIST campus photo, role-based pages, website-style navbar and banners.
- Live Dashboard auto-refreshes every 10 s: KPIs, filters, charts, heatmap, overdue list, CSV export.
- Staff can only update tickets assigned to their own team.

## Validation rules
- **Sign up:** name 2-50 letters; valid email format; password 8-64 characters with uppercase, lowercase, number and special character, no spaces, not containing the email name; passwords must match; duplicate emails are rejected.
- **Login:** email format check; after 5 wrong attempts login is locked for 60 seconds.
- **Raise Complaint:** valid name and email, description 10-500 characters, and the same complaint cannot be submitted twice within 10 minutes. Typed text is kept if a check fails.
- **Track Ticket:** ticket ID must look like CHR-0042.
- **Admin Panel / Staff:** a remark (up to 200 characters) is required before marking a ticket Resolved; new staff accounts need a valid name, email and strong password.

## Deploy (Streamlit Community Cloud)
Push the whole folder (including `assets/` and `.streamlit/`) to GitHub, then create the app at share.streamlit.io with `app.py` as the main file.
Note: SQLite resets on cloud restarts, which is fine for a demo.
