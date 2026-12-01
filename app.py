"""Main Origin desktop application controller and navigation shell."""

import tkinter as tk
from tkinter import ttk

from db.connection import DatabaseManager
from models.schemas import CaregiverGrant, Profile, User, UserPreferences
from services.ai_assistant_service import AIAssistantService
from services.attachment_service import AttachmentService
from services.auth_service import AuthService
from services.backup_service import BackupService
from services.export_service import ExportService
from services.health_service import HealthService
from services.medication_service import MedicationService
from services.profile_service import ProfileService
from services.reminder_service import ReminderService
from ui.theme import ThemeManager
from ui.views.ai_assistant_view import AIAssistantView
from ui.views.auth_view import AuthView
from ui.views.dashboard_view import DashboardView
from ui.views.lock_view import LockView
from ui.views.medication_view import MedicationView
from ui.views.profile_view import ProfileView
from ui.views.records_view import RecordsView
from ui.views.settings_view import SettingsView
from ui.views.timeline_view import TimelineView
from ui.views.vitals_view import VitalsView
from utils.constants import APP_NAME, CLINICAL_DISCLAIMER


class OriginApp:
    """Root application controller connecting Tkinter views to domain services."""

    NAV_ITEMS = [
        ("dashboard", "Dashboard"),
        ("timeline", "Health Timeline"),
        ("vitals", "Measurements & Vitals"),
        ("medications", "Medications"),
        ("records", "Labs, Vaccines & Docs"),
        ("ai", "AI Report Assistant"),
        ("profiles", "Family Profiles"),
        ("settings", "Settings & Privacy"),
    ]

    def __init__(self, root: tk.Tk, db_manager: DatabaseManager):
        self.root = root
        self.db = db_manager
        self.root.title(f"{APP_NAME} — Personal & Family Healthcare Management")
        self.root.geometry("1180x760")
        self.root.minsize(960, 640)

        self.theme = ThemeManager(root)

        # Services
        self.auth_service = AuthService(db_manager)
        self.profile_service = ProfileService(db_manager)
        self.health_service = HealthService(db_manager)
        self.medication_service = MedicationService(db_manager)
        self.reminder_service = ReminderService(self.medication_service)
        self.attachment_service = AttachmentService(db_manager)
        self.ai_service = AIAssistantService()
        self.export_service = ExportService(db_manager)
        self.backup_service = BackupService(db_manager)

        # Session State
        self.current_user: User | None = None
        self.caregiver_grant: CaregiverGrant | None = None
        self.preferences: UserPreferences = UserPreferences(user_id=0)
        self.profiles: list[Profile] = []
        self.active_profile: Profile | None = None
        self.current_view_key = "dashboard"

        # UI Containers
        self._root_container = ttk.Frame(root, style="TFrame")
        self._root_container.pack(fill="both", expand=True)

        self._shell_frame: ttk.Frame | None = None
        self._auth_frame: AuthView | None = None
        self._lock_frame: LockView | None = None
        self._views: dict[str, ttk.Frame] = {}
        self._nav_buttons: dict[str, ttk.Button] = {}
        self._toast_frame: ttk.Frame | None = None

        self.show_auth()

    # --- Session Transitions ---

    def show_auth(self) -> None:
        self.reminder_service.stop_loop(self.root)
        self._clear_root()
        self._auth_frame = AuthView(
            self._root_container,
            self.auth_service,
            self.profile_service,
            on_user_login=self._on_user_login,
            on_caregiver_login=self._on_caregiver_login,
        )
        self._auth_frame.pack(fill="both", expand=True)

    def _on_user_login(self, user: User) -> None:
        self.current_user = user
        self.caregiver_grant = None
        self.preferences = self.auth_service.get_preferences(user.id)
        self.theme.apply_scale(self.preferences.font_scale)
        self.profiles = self.profile_service.list_profiles(user.id)
        self.active_profile = self.profiles[0] if self.profiles else None
        self._build_main_shell()
        self.navigate("dashboard" if self.active_profile else "profiles")
        self._start_reminders()

    def _on_caregiver_login(self, profile: Profile, grant: CaregiverGrant) -> None:
        self.current_user = None
        self.caregiver_grant = grant
        self.preferences = self.auth_service.get_preferences(profile.user_id)
        self.theme.apply_scale(self.preferences.font_scale)
        self.profiles = [profile]
        self.active_profile = profile
        self._build_main_shell()
        self.navigate("dashboard")

    def lock_session(self) -> None:
        if not self.current_user:
            return
        self.reminder_service.stop_loop(self.root)
        if self._shell_frame:
            self._shell_frame.pack_forget()
        self._lock_frame = LockView(
            self._root_container,
            self.auth_service,
            self.current_user,
            on_unlock=self._on_unlock,
            on_logout=self.logout,
        )
        self._lock_frame.pack(fill="both", expand=True)

    def _on_unlock(self) -> None:
        if self._lock_frame:
            self._lock_frame.destroy()
            self._lock_frame = None
        if self._shell_frame:
            self._shell_frame.pack(fill="both", expand=True)
            self._start_reminders()
            self.refresh_current_view()

    def logout(self) -> None:
        self.current_user = None
        self.caregiver_grant = None
        self.profiles = []
        self.active_profile = None
        self.theme.apply_scale("normal")
        self.show_auth()

    def _clear_root(self) -> None:
        for child in self._root_container.winfo_children():
            child.destroy()
        self._shell_frame = None
        self._auth_frame = None
        self._lock_frame = None
        self._views = {}
        self._nav_buttons = {}

    # --- Main Shell ---

    def _build_main_shell(self) -> None:
        self._clear_root()
        self._shell_frame = ttk.Frame(self._root_container, style="TFrame")
        self._shell_frame.pack(fill="both", expand=True)

        # Left Sidebar
        sidebar = ttk.Frame(self._shell_frame, style="Sidebar.TFrame", width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand_box = ttk.Frame(sidebar, style="Sidebar.TFrame", padding=(16, 18))
        brand_box.pack(fill="x")
        tk.Label(
            brand_box,
            text=APP_NAME,
            bg="#162B36",
            fg="#FFFFFF",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            brand_box,
            text="Family Health Manager",
            bg="#162B36",
            fg="#9DB7C4",
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        for key, label in self.NAV_ITEMS:
            btn = ttk.Button(
                sidebar,
                text=label,
                style="Nav.TButton",
                command=lambda k=key: self.navigate(k),
            )
            btn.pack(fill="x", padx=6, pady=2)
            self._nav_buttons[key] = btn

        # Right Area (Header + Toast + Content + Footer)
        right = ttk.Frame(self._shell_frame, style="TFrame")
        right.pack(side="left", fill="both", expand=True)

        # Header Bar
        header = ttk.Frame(right, style="Header.TFrame", padding=(18, 10))
        header.pack(fill="x")

        ttk.Label(header, text="Active Profile:", style="SurfaceBold.TLabel").pack(side="left", padx=(0, 6))
        self.var_profile_select = tk.StringVar()
        self.cmb_profile = ttk.Combobox(header, textvariable=self.var_profile_select, state="readonly", width=22)
        self.cmb_profile.pack(side="left", padx=(0, 10))
        self.cmb_profile.bind("<<ComboboxSelected>>", self._on_profile_combo_changed)

        self.lbl_role_badge = ttk.Label(header, text="", style="BadgeInfo.TLabel")
        self.lbl_role_badge.pack(side="left", padx=(0, 10))

        ttk.Button(header, text="Sign Out", command=self.logout).pack(side="right")
        self.btn_lock = ttk.Button(header, text="Lock App", command=self.lock_session)
        self.btn_lock.pack(side="right", padx=(0, 8))
        self.lbl_user_info = ttk.Label(header, text="", style="SurfaceMuted.TLabel")
        self.lbl_user_info.pack(side="right", padx=(0, 14))

        # Reminder Toast Area (hidden until triggered)
        self._toast_frame = ttk.Frame(right, style="Toast.TFrame", padding=(14, 8))

        # Main Content Stack
        self._content_area = ttk.Frame(right, style="TFrame")
        self._content_area.pack(fill="both", expand=True)

        self._views = {
            "dashboard": DashboardView(self._content_area, self),
            "timeline": TimelineView(self._content_area, self),
            "vitals": VitalsView(self._content_area, self),
            "medications": MedicationView(self._content_area, self),
            "records": RecordsView(self._content_area, self),
            "ai": AIAssistantView(self._content_area, self),
            "profiles": ProfileView(self._content_area, self),
            "settings": SettingsView(self._content_area, self),
        }

        # Persistent Clinical Boundary Footer
        footer = ttk.Frame(right, style="Header.TFrame", padding=(16, 6))
        footer.pack(fill="x", side="bottom")
        ttk.Label(footer, text=CLINICAL_DISCLAIMER, style="SurfaceMuted.TLabel").pack(anchor="w")

        self.update_header()

    # --- State & Helpers ---

    def is_owner_session(self) -> bool:
        return self.current_user is not None and self.caregiver_grant is None

    def get_active_access_level(self) -> str:
        if self.is_owner_session():
            return "owner"
        if self.caregiver_grant:
            return self.caregiver_grant.access_level
        return "view"

    def can_edit_active_profile(self) -> bool:
        return self.get_active_access_level() in ("owner", "edit")

    def get_accessible_profiles(self) -> list[Profile]:
        return self.profiles

    def update_header(self) -> None:
        if not self._shell_frame:
            return
        self._profile_label_map = {f"{p.name}": p.id for p in self.profiles}
        names = list(self._profile_label_map.keys())
        self.cmb_profile.configure(values=names)

        if self.active_profile:
            self.var_profile_select.set(self.active_profile.name)
        else:
            self.var_profile_select.set("(No profile)")

        if self.is_owner_session() and self.current_user:
            self.lbl_user_info.configure(text=f"Account: {self.current_user.name}")
            self.lbl_role_badge.configure(text="Owner", style="BadgeInfo.TLabel")
            self.btn_lock.pack(side="right", padx=(0, 8))
        elif self.caregiver_grant:
            lvl = self.caregiver_grant.access_level.upper()
            self.lbl_user_info.configure(text=f"Caregiver: {self.caregiver_grant.caregiver_name}")
            self.lbl_role_badge.configure(
                text=f"Caregiver ({lvl})",
                style="BadgeInfo.TLabel" if lvl == "EDIT" else "BadgeWarn.TLabel",
            )
            self.btn_lock.pack_forget()

    def _on_profile_combo_changed(self, _event=None) -> None:
        sel_name = self.var_profile_select.get()
        pid = self._profile_label_map.get(sel_name)
        if pid is not None:
            self.select_active_profile(pid)

    def select_active_profile(self, profile_id: int) -> None:
        for p in self.profiles:
            if p.id == profile_id:
                self.active_profile = p
                break
        self.update_header()
        self.refresh_current_view()

    def reload_profiles(self, select_profile_id: int | None = None) -> None:
        if self.is_owner_session() and self.current_user:
            self.profiles = self.profile_service.list_profiles(self.current_user.id)
        elif self.caregiver_grant and self.active_profile:
            refreshed = self.profile_service.get_profile(
                self.active_profile.id, access_level=self.caregiver_grant.access_level
            )
            self.profiles = [refreshed] if refreshed else []

        target_id = select_profile_id or (self.active_profile.id if self.active_profile else None)
        self.active_profile = next((p for p in self.profiles if p.id == target_id), None)
        if not self.active_profile and self.profiles:
            self.active_profile = self.profiles[0]

        self.update_header()
        self.refresh_current_view()

    def apply_preferences(self, prefs: UserPreferences) -> None:
        self.preferences = prefs
        self.theme.apply_scale(prefs.font_scale)
        self.refresh_current_view()

    def navigate(self, view_key: str) -> None:
        if view_key not in self._views:
            return
        self.current_view_key = view_key
        for k, frame in self._views.items():
            if k == view_key:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()

        for k, btn in self._nav_buttons.items():
            btn.configure(style="ActiveNav.TButton" if k == view_key else "Nav.TButton")

        self.refresh_current_view()

    def refresh_current_view(self) -> None:
        view = self._views.get(self.current_view_key)
        if view and hasattr(view, "refresh"):
            view.refresh()

    # --- Non-blocking Medication Reminders ---

    def _start_reminders(self) -> None:
        self.reminder_service.start_loop(
            self.root,
            get_active_profile_id=lambda: self.active_profile.id if self.active_profile else None,
            on_due=self._show_reminder_toast,
            interval_ms=30_000,
        )

    def _show_reminder_toast(self, med, time_str: str) -> None:
        if not self._toast_frame:
            return
        for child in self._toast_frame.winfo_children():
            child.destroy()

        msg = f"Medication Reminder ({time_str}): {med.name} ({med.dosage}) — {med.instructions or med.schedule_frequency}"
        ttk.Label(self._toast_frame, text=msg, style="SurfaceBold.TLabel").pack(side="left", padx=(0, 12))

        if self.can_edit_active_profile() and self.active_profile:
            ttk.Button(
                self._toast_frame,
                text="Mark Taken",
                style="Primary.TButton",
                command=lambda: self._quick_mark_taken(med.id),
            ).pack(side="right", padx=(6, 0))
        ttk.Button(self._toast_frame, text="Dismiss", command=self._hide_toast).pack(side="right")

        self._toast_frame.pack(fill="x", before=self._content_area)

    def _quick_mark_taken(self, med_id: int) -> None:
        if self.active_profile:
            self.medication_service.log_adherence(
                med_id, self.active_profile.id, "taken", access_level=self.get_active_access_level()
            )
            self._hide_toast()
            self.refresh_current_view()

    def _hide_toast(self) -> None:
        if self._toast_frame:
            self._toast_frame.pack_forget()
