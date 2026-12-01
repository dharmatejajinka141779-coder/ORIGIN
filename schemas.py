"""Strongly-typed domain entities for Origin."""

from dataclasses import dataclass


@dataclass
class User:
    id: int
    name: str
    email: str
    is_lock_enabled: bool = False
    created_at: str = ""
    updated_at: str = ""


@dataclass
class UserPreferences:
    user_id: int
    unit_weight: str = "kg"
    unit_height: str = "cm"
    unit_blood_sugar: str = "mg_dl"
    unit_water: str = "ml"
    font_scale: str = "normal"
    ai_consent_granted: bool = False


@dataclass
class Profile:
    id: int
    user_id: int
    name: str
    dob: str
    is_dob_estimated: bool = False
    blood_type: str = ""
    allergies: str = ""
    medical_conditions: str = ""
    emergency_contact: str = ""
    created_at: str = ""
    updated_at: str = ""
    # Transient runtime permission state when accessed via Caregiver session
    access_level: str = "owner"  # 'owner', 'edit', 'view'


@dataclass
class CaregiverGrant:
    id: int
    profile_id: int
    caregiver_name: str
    access_code: str
    access_level: str  # 'view' or 'edit'
    granted_at: str = ""
    profile_name: str = ""


@dataclass
class Measurement:
    id: int
    profile_id: int
    measurement_date: str
    height_cm: float
    weight_kg: float
    bmi: float
    bmi_category: str
    notes: str = ""
    created_at: str = ""


@dataclass
class Vital:
    id: int
    profile_id: int
    record_date: str
    systolic: int | None = None
    diastolic: int | None = None
    blood_sugar: float | None = None
    sugar_context: str = ""
    notes: str = ""
    created_at: str = ""


@dataclass
class WellnessLog:
    id: int
    profile_id: int
    log_date: str
    mood: str = ""
    sleep_hours: float | None = None
    sleep_quality: str = ""
    water_ml: float | None = None
    activity_minutes: int | None = None
    activity_type: str = ""
    symptoms: str = ""
    notes: str = ""
    created_at: str = ""


@dataclass
class Medication:
    id: int
    profile_id: int
    name: str
    dosage: str
    schedule_frequency: str
    reminder_time: str = ""
    instructions: str = ""
    is_active: bool = True
    start_date: str = ""
    end_date: str = ""
    created_at: str = ""


@dataclass
class MedicationAdherence:
    id: int
    medication_id: int
    profile_id: int
    scheduled_time: str
    status: str  # 'taken', 'missed', 'skipped'
    logged_at: str = ""
    notes: str = ""
    medication_name: str = ""


@dataclass
class Vaccination:
    id: int
    profile_id: int
    vaccine_name: str
    administered_date: str
    provider: str = ""
    lot_number: str = ""
    notes: str = ""
    created_at: str = ""


@dataclass
class LabResult:
    id: int
    profile_id: int
    test_name: str
    test_date: str
    metric_name: str
    value: float | None = None
    value_text: str = ""
    unit: str = ""
    reference_range: str = ""
    flag: str = "none"  # 'normal', 'high', 'low', 'abnormal', 'none'
    notes: str = ""
    created_at: str = ""


@dataclass
class Attachment:
    id: int
    profile_id: int
    original_filename: str
    stored_filename: str
    relative_path: str
    file_size_bytes: int
    mime_type: str = ""
    category: str = "other"
    upload_date: str = ""
    notes: str = ""


@dataclass
class TimelineEvent:
    event_date: str
    category: str  # 'measurement', 'vital', 'wellness', 'medication', 'vaccination', 'lab', 'attachment'
    title: str
    summary: str
    details: str = ""
    source_id: int = 0
