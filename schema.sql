-- Origin SQLite Relational Schema (v1)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    pin_hash TEXT,
    pin_salt TEXT,
    is_lock_enabled INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    dob TEXT NOT NULL,
    is_dob_estimated INTEGER NOT NULL DEFAULT 0,
    blood_type TEXT DEFAULT '',
    allergies TEXT DEFAULT '',
    medical_conditions TEXT DEFAULT '',
    emergency_contact TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS caregiver_grants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    caregiver_name TEXT NOT NULL,
    access_code TEXT UNIQUE NOT NULL,
    access_level TEXT NOT NULL CHECK(access_level IN ('view', 'edit')),
    granted_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS measurements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    measurement_date TEXT NOT NULL,
    height_cm REAL NOT NULL CHECK(height_cm > 0),
    weight_kg REAL NOT NULL CHECK(weight_kg > 0),
    bmi REAL NOT NULL CHECK(bmi > 0),
    bmi_category TEXT NOT NULL,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS vitals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    record_date TEXT NOT NULL,
    systolic INTEGER CHECK(systolic IS NULL OR systolic > 0),
    diastolic INTEGER CHECK(diastolic IS NULL OR diastolic > 0),
    blood_sugar REAL CHECK(blood_sugar IS NULL OR blood_sugar > 0),
    sugar_context TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS wellness_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    log_date TEXT NOT NULL,
    mood TEXT DEFAULT '',
    sleep_hours REAL CHECK(sleep_hours IS NULL OR sleep_hours >= 0),
    sleep_quality TEXT DEFAULT '',
    water_ml REAL CHECK(water_ml IS NULL OR water_ml >= 0),
    activity_minutes INTEGER CHECK(activity_minutes IS NULL OR activity_minutes >= 0),
    activity_type TEXT DEFAULT '',
    symptoms TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS medications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    dosage TEXT NOT NULL,
    schedule_frequency TEXT NOT NULL,
    reminder_time TEXT DEFAULT '',
    instructions TEXT DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1,
    start_date TEXT NOT NULL,
    end_date TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS medication_adherence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medication_id INTEGER NOT NULL,
    profile_id INTEGER NOT NULL,
    scheduled_time TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('taken', 'missed', 'skipped')),
    logged_at TEXT NOT NULL DEFAULT (datetime('now')),
    notes TEXT DEFAULT '',
    FOREIGN KEY (medication_id) REFERENCES medications(id) ON DELETE CASCADE,
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS vaccinations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    vaccine_name TEXT NOT NULL,
    administered_date TEXT NOT NULL,
    provider TEXT DEFAULT '',
    lot_number TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS lab_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    test_name TEXT NOT NULL,
    test_date TEXT NOT NULL,
    metric_name TEXT NOT NULL,
    value REAL,
    value_text TEXT DEFAULT '',
    unit TEXT DEFAULT '',
    reference_range TEXT DEFAULT '',
    flag TEXT NOT NULL DEFAULT 'none' CHECK(flag IN ('normal', 'high', 'low', 'abnormal', 'none')),
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id INTEGER NOT NULL,
    original_filename TEXT NOT NULL,
    stored_filename TEXT NOT NULL,
    relative_path TEXT NOT NULL,
    file_size_bytes INTEGER NOT NULL,
    mime_type TEXT DEFAULT '',
    category TEXT NOT NULL DEFAULT 'other',
    upload_date TEXT NOT NULL DEFAULT (datetime('now')),
    notes TEXT DEFAULT '',
    FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_preferences (
    user_id INTEGER PRIMARY KEY,
    unit_weight TEXT NOT NULL DEFAULT 'kg' CHECK(unit_weight IN ('kg', 'lb')),
    unit_height TEXT NOT NULL DEFAULT 'cm' CHECK(unit_height IN ('cm', 'ft_in')),
    unit_blood_sugar TEXT NOT NULL DEFAULT 'mg_dl' CHECK(unit_blood_sugar IN ('mg_dl', 'mmol_l')),
    unit_water TEXT NOT NULL DEFAULT 'ml' CHECK(unit_water IN ('ml', 'oz')),
    font_scale TEXT NOT NULL DEFAULT 'normal' CHECK(font_scale IN ('normal', 'large', 'xlarge')),
    ai_consent_granted INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_profiles_user ON profiles(user_id);
CREATE INDEX IF NOT EXISTS idx_measurements_profile_date ON measurements(profile_id, measurement_date DESC);
CREATE INDEX IF NOT EXISTS idx_vitals_profile_date ON vitals(profile_id, record_date DESC);
CREATE INDEX IF NOT EXISTS idx_wellness_profile_date ON wellness_logs(profile_id, log_date DESC);
CREATE INDEX IF NOT EXISTS idx_medications_profile ON medications(profile_id, is_active);
CREATE INDEX IF NOT EXISTS idx_adherence_profile_date ON medication_adherence(profile_id, scheduled_time DESC);
CREATE INDEX IF NOT EXISTS idx_vaccines_profile_date ON vaccinations(profile_id, administered_date DESC);
CREATE INDEX IF NOT EXISTS idx_labs_profile_date ON lab_results(profile_id, test_date DESC);
CREATE INDEX IF NOT EXISTS idx_attachments_profile ON attachments(profile_id, upload_date DESC);
