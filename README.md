# Origin — Personal & Family Healthcare Management Desktop App

> **IMPORTANT SAFETY & CLINICAL DISCLAIMER:**
> Origin is an informational and personal health organization tool only. It is **not** a medical device and does **not** provide medical advice, clinical diagnoses, or treatment recommendations. All trends are strictly numerical descriptions, and all AI Report Assistant outputs are informational only. Always consult a qualified healthcare professional regarding medical questions, test results, or medication changes.

---

## 1. Overview

**Origin** is a privacy-first, local-first desktop application built in **Python 3** (`tkinter` + `ttk` + `sqlite3`) for managing personal and family health records.

### Key Capabilities
- **Authentication & Security:** Local account registration & login with strong salted PBKDF2-SHA256 password hashing (600,000 iterations), password updates, and an optional **App-Lock PIN** screen. *(No simulated email verification or fake password-reset workflows.)*
- **Multi-Profile Family Model:** Create, edit, switch, and cascade-delete profiles for family members under one account with strict per-profile isolation.
- **Caregiver Access (Local):** Generate caregiver access codes scoped to a selected profile with enforced **View** vs. **Edit** permissions.
- **Health Records:**
  - **Height, Weight & BMI:** Automatic BMI calculation and category classification with full measurement history.
  - **Vitals & Wellness:** Blood pressure (systolic/diastolic), blood sugar (with fasting/post-prandial context), mood, sleep hours/quality, water intake, physical activity, and symptoms.
  - **Medications & Reminders:** Track dosage, schedules, taken/missed/skipped adherence logs, and non-blocking in-app medication reminders.
  - **Labs, Vaccinations & Attachments:** Record vaccination history, structured lab results, and attach documents safely copied into `app_data/attachments/` with missing-file resilience.
- **Dashboard & Chronological Timeline:** Unified timeline with category, date-range, and keyword filtering plus strictly descriptive numerical trends.
- **AI Report Assistant (Informational Only):** Plain-language report summaries, lab term explanations, high/low marker highlighting, missing unit/range alerts, questions for your clinician, an **Offline Synthetic Demo Mode**, and an explicit **Consent Gate** before any external AI call.
- **Accessibility & Unit Preferences:** Live UI text scaling (**Normal 100%**, **Large 125%**, **Extra Large 150%**) and unit switching (`kg`/`lb`, `cm`/`ft & in`, `mg/dL`/`mmol/L`, `ml`/`fl oz`) backed by canonical metric storage to prevent conversion drift.
- **Export & Backup/Restore:** Export profiles to **JSON**, **CSV**, or **Markdown**, and create/restore validated full `.zip` backups (database + attachments).

### Scope Exclusions
- **No appointment booking or appointment management** features are included, by design.

---

## 2. Architecture & Folder Structure

```text
origin/
├── main.py                     # Application entry point & Windows DPI awareness
├── requirements.txt            # Zero mandatory external dependencies (pure stdlib)
├── db/
│   ├── connection.py           # SQLite manager (WAL mode, foreign_keys=ON)
│   ├── schema.sql              # Normalized relational schema with cascade deletes
│   ├── migrations.py           # Idempotent schema initialization & migration runner
│   └── queries.py              # Shared record-counting queries
├── models/
│   └── schemas.py              # Dataclasses for domain entities
├── services/
│   ├── auth_service.py         # Salted PBKDF2 auth, app-lock PIN, user preferences
│   ├── profile_service.py      # Family profiles & caregiver view/edit access control
│   ├── health_service.py       # Measurements/BMI, vitals, wellness, labs, vaccines, timeline
│   ├── medication_service.py   # Medications & adherence tracking
│   ├── reminder_service.py     # Non-blocking Tk.after() reminder scheduler
│   ├── attachment_service.py   # Local document vault & missing-file relinking
│   ├── ai_assistant_service.py # Local parser, synthetic demo, consent-gated AI client
│   ├── export_service.py       # JSON, CSV, and Markdown report exporter
│   └── backup_service.py       # Online SQLite snapshot + attachment ZIP backup/restore
├── utils/
│   ├── constants.py            # Disclaimers, clinical boundaries, reference choices
│   ├── units.py                # Canonical metric storage & precision converters
│   ├── bmi.py                  # WHO BMI math & category helpers
│   └── validation.py           # Input validators & date/age helpers
├── ui/
│   ├── app.py                  # Main controller, navigation shell, reminder toast bar
│   ├── theme.py                # TTK palette & live font scaling engine
│   ├── components/             # ScrollableFrame, KPICards, DisclaimerBanner, ConsentDialog
│   └── views/                  # Auth, Lock, Profiles, Dashboard, Timeline, Vitals, Meds, Records, AI, Settings
└── tests/                      # Unit test suite (unittest)
```

---

## 3. Setup & Running

### Prerequisites
- **Python 3.10+** (verified on Python **3.13.14**) with `tkinter` and `sqlite3` included.

### Launch the Application
```bash
python main.py
```
On first launch, Origin automatically creates `app_data/origin.db` and `app_data/attachments/`.

### Run Automated Tests
```bash
python -m unittest discover -s tests -v
```

---

## 4. Using Key Features

1. **Create an Account & Profile:** Register on the start screen, then create one or more family health profiles under **Family Profiles** (requires Profile Name and either Date of Birth or Age).
2. **Switch Units or Text Size:** Visit **Settings & Privacy** to adjust UI text scaling (`100%`, `125%`, `150%`) or switch preferred units (`lb`/`kg`, `ft/in`/`cm`, `mmol/L`/`mg/dL`, `fl oz`/`ml`). Stored canonical values never drift.
3. **Caregiver Access:** Account owners can generate a local Caregiver Access Code (`view` or `edit`) under **Family Profiles**. A caregiver can enter that code on the **Caregiver Access** tab at sign-in.
4. **AI Report Assistant:** Works **100% offline** using either the built-in **Demo Mode (Synthetic Data)** or local parser. External AI requests are disabled unless you supply an endpoint/API key (never hardcoded) **and** explicitly approve the data-sharing consent dialog.
5. **Backup & Restore:** Always keep periodic `.zip` backups from **Settings & Privacy**. Restoring a backup automatically creates a safety snapshot in `app_data/` before replacing active files.

---

## 5. Known Limitations & Disclaimers
- **Local Desktop Storage Only:** Health data is stored locally in `app_data/origin.db`. Protect your operating system user account and enable Origin's App-Lock PIN if sharing a computer.
- **No Remote Sync or Cloud Auth:** Caregiver access codes operate on the local database instance only.
- **Reminders Require Running App:** In-app medication reminders fire while Origin is open; no background OS service is installed.
- **Not a Clinical Tool:** Origin does not replace electronic health records (EHRs) or physician advice.
