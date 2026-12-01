"""Origin — Personal & Family Healthcare Management Desktop App entry point."""

import ctypes
import tkinter as tk

from db.connection import DatabaseManager
from db.migrations import initialize_database
from ui.app import OriginApp


def _enable_high_dpi_awareness() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def main() -> None:
    _enable_high_dpi_awareness()

    db = DatabaseManager()
    initialize_database(db)

    root = tk.Tk()
    app = OriginApp(root, db)

    def _on_close():
        app.reminder_service.stop_loop(root)
        db.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", _on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
