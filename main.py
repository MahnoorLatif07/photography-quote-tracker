import tkinter as tk
from gui_app import QuoteTrackerGUI
from models import PortraitPackageQuote, WeddingPackageQuote
from tracker_service import QuoteTrackerService


def build_initial_service() -> QuoteTrackerService:
    service = QuoteTrackerService()
    sample_quotes = [
        WeddingPackageQuote("Q-101", "Ayesha Tariq", "2026-12-20", hours=8, album_pages=40, status="Confirmed"),
        PortraitPackageQuote("Q-102", "Bilal Ahmad", "2026-12-22", hours=3, edited_prints=20, status="Quoted"),
        WeddingPackageQuote("Q-103", "Zainab Raza", "2026-12-27", hours=6, album_pages=30, status="Editing"),
        PortraitPackageQuote("Q-104", "Hamza Siddiqui", "2026-12-15", hours=2, edited_prints=10, status="Delivered"),
    ]
    for q in sample_quotes:
        service.add_quote(q)
    return service


if __name__ == "__main__":
    print("WeddingPackageQuote MRO:", [cls.__name__ for cls in WeddingPackageQuote.__mro__])
    app_service = build_initial_service()
    root = tk.Tk()
    app = QuoteTrackerGUI(root, app_service)
    root.mainloop()