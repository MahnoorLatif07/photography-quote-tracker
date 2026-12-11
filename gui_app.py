import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from models import BaseQuote, PortraitPackageQuote, WeddingPackageQuote
from tracker_service import QuoteTrackerService


class QuoteTrackerGUI:
    """Tkinter GUI connecting user actions to QuoteTrackerService and domain models."""

    def __init__(self, root: tk.Tk, service: QuoteTrackerService):
        self.root = root
        self.service = service
        self.root.title("Photography Package Quotes & Album Delivery Tracker")
        self.root.geometry("920x620")
        self.default_csv = "quotes_sample.csv"

        self._build_ui()
        self._refresh_output("Welcome! Ready to track photography quotes and album delivery status.")

    def _build_ui(self) -> None:
        form_frame = ttk.LabelFrame(self.root, text="Quote & Album Details", padding=10)
        form_frame.pack(fill="x", padx=12, pady=8)

        ttk.Label(form_frame, text="Quote ID (e.g. Q-105):").grid(row=0, column=0, sticky="w", padx=4, pady=4)
        self.qid_entry = ttk.Entry(form_frame, width=16)
        self.qid_entry.grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(form_frame, text="Client Name:").grid(row=0, column=2, sticky="w", padx=4, pady=4)
        self.client_entry = ttk.Entry(form_frame, width=22)
        self.client_entry.grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(form_frame, text="Event Date (YYYY-MM-DD):").grid(row=0, column=4, sticky="w", padx=4, pady=4)
        self.date_entry = ttk.Entry(form_frame, width=16)
        self.date_entry.grid(row=0, column=5, padx=4, pady=4)

        ttk.Label(form_frame, text="Package Type:").grid(row=1, column=0, sticky="w", padx=4, pady=4)
        self.pkg_combo = ttk.Combobox(form_frame, values=["Wedding", "Portrait"], state="readonly", width=14)
        self.pkg_combo.set("Wedding")
        self.pkg_combo.grid(row=1, column=1, padx=4, pady=4)

        ttk.Label(form_frame, text="Coverage Hours:").grid(row=1, column=2, sticky="w", padx=4, pady=4)
        self.hours_entry = ttk.Entry(form_frame, width=22)
        self.hours_entry.grid(row=1, column=3, padx=4, pady=4)

        ttk.Label(form_frame, text="Pages / Prints:").grid(row=1, column=4, sticky="w", padx=4, pady=4)
        self.metric_entry = ttk.Entry(form_frame, width=16)
        self.metric_entry.insert(0, "30")
        self.metric_entry.grid(row=1, column=5, padx=4, pady=4)

        ttk.Label(form_frame, text="Delivery Status:").grid(row=2, column=0, sticky="w", padx=4, pady=4)
        self.status_combo = ttk.Combobox(
            form_frame,
            values=list(BaseQuote.ALLOWED_STATUSES),
            state="readonly",
            width=14,
        )
        self.status_combo.set("Quoted")
        self.status_combo.grid(row=2, column=1, padx=4, pady=4)

        ttk.Label(form_frame, text="Filter Status:").grid(row=2, column=2, sticky="w", padx=4, pady=4)
        self.filter_combo = ttk.Combobox(
            form_frame,
            values=["All"] + list(BaseQuote.ALLOWED_STATUSES),
            state="readonly",
            width=20,
        )
        self.filter_combo.set("All")
        self.filter_combo.grid(row=2, column=3, padx=4, pady=4)

        btn_frame = ttk.Frame(self.root, padding=(12, 4))
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="Add Quote", command=self.on_add_quote).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Update Status", command=self.on_update_status).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Show Report", command=self.on_show_report).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Compare Top 2", command=self.on_compare_top_two).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Save CSV", command=self.on_save_csv).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Load CSV", command=self.on_load_csv).pack(side="left", padx=4)
        ttk.Button(btn_frame, text="Clear Inputs", command=self._clear_inputs).pack(side="right", padx=4)

        out_frame = ttk.LabelFrame(self.root, text="Quotes, Delivery Tracker & Report Output", padding=10)
        out_frame.pack(fill="both", expand=True, padx=12, pady=8)

        self.output_text = tk.Text(out_frame, wrap="word", font=("Consolas", 10))
        self.output_text.pack(fill="both", expand=True)

    def _parse_int(self, raw: str, field_label: str) -> int:
        try:
            return int(raw.strip())
        except ValueError as exc:
            raise ValueError(f"{field_label} must be a valid whole number.") from exc

    def _clear_inputs(self) -> None:
        self.qid_entry.delete(0, tk.END)
        self.client_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.hours_entry.delete(0, tk.END)
        self.metric_entry.delete(0, tk.END)
        self.metric_entry.insert(0, "30" if self.pkg_combo.get() == "Wedding" else "15")

    def _refresh_output(self, header_msg: str = "") -> None:
        lines = []
        if header_msg:
            lines.append(header_msg)
            lines.append("-" * 80)

        selected_filter = self.filter_combo.get()
        formatted_quotes = self.service.filter_by_status_and_sort(selected_filter)
        lines.append(f"Quotes ({selected_filter}, sorted by total descending):")
        if formatted_quotes:
            for item in formatted_quotes:
                lines.append("  • " + item)
        else:
            lines.append("  (No matching quotes)")

        lines.append("")
        lines.append("Summary: " + self.service.summarize_flex_args("Album tracker active", tax=f"{BaseQuote.tax_rate*100:.0f}%"))
        lines.append(f"Status Counts: {self.service.get_status_counts()}")
        lines.append(f"Unique Booked Dates: {sorted(self.service.get_unique_booked_dates())}")
        lines.append(f"Client-Date Pairs (zip): {self.service.build_client_date_pairs()}")

        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, "\n".join(lines))

    def on_add_quote(self) -> None:
        try:
            qid = self.qid_entry.get().strip()
            if not BaseQuote.is_valid_quote_id(qid):
                raise ValueError("Quote ID must start with 'Q-' (e.g., Q-105).")

            client = self.client_entry.get()
            event_date = self.date_entry.get()
            hours = self._parse_int(self.hours_entry.get(), "Coverage Hours")
            metric = self._parse_int(self.metric_entry.get(), "Pages / Prints")
            status = self.status_combo.get()
            pkg_type = self.pkg_combo.get()

            if pkg_type == "Wedding":
                quote = WeddingPackageQuote(qid, client, event_date, hours, album_pages=metric, status=status)
            else:
                quote = PortraitPackageQuote(qid, client, event_date, hours, edited_prints=metric, status=status)

            msg = self.service.add_quote(quote)
            self._clear_inputs()
            self._refresh_output(msg)
        except ValueError as exc:
            messagebox.showerror("Input / Rule Error", str(exc))

    def on_update_status(self) -> None:
        try:
            qid = self.qid_entry.get().strip()
            if not qid:
                raise ValueError("Enter a Quote ID to update its album delivery status.")
            new_status = self.status_combo.get()
            msg = self.service.update_quote_status(qid, new_status, note="Updated via GUI")
            self._refresh_output(msg)
        except ValueError as exc:
            messagebox.showerror("Update Error", str(exc))

    def on_show_report(self) -> None:
        self._refresh_output("Refreshed report & filter view.")

    def on_compare_top_two(self) -> None:
        if len(self.service.quotes) < 2:
            messagebox.showinfo("Comparison", "Add at least 2 quotes to compare.")
            return
        q1, q2 = self.service.quotes[0], self.service.quotes[1]
        higher = q1 if q1 > q2 else q2
        combined = q1 + q2
        msg = (
            f"Comparing {q1.quote_id} vs {q2.quote_id}:\n"
            f"Higher Quote (> overload): {higher.quote_id} (PKR {higher.calculate_total():,.0f})\n"
            f"Combined Total (+ overload): PKR {combined:,.0f}"
        )
        self._refresh_output(msg)

    def on_save_csv(self) -> None:
        try:
            filepath = filedialog.asksaveasfilename(
                initialfile=self.default_csv,
                defaultextension=".csv",
                filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            )
            if not filepath:
                return
            msg = self.service.save_to_csv(filepath)
            self._refresh_output(msg)
            messagebox.showinfo("Saved", msg)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Save Error", str(exc))

    def on_load_csv(self) -> None:
        try:
            filepath = filedialog.askopenfilename(
                initialfile=self.default_csv,
                filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
            )
            if not filepath:
                return
            msg = self.service.load_from_csv(filepath)
            self._refresh_output(msg)
            messagebox.showinfo("Loaded", msg)
        except (ValueError, FileNotFoundError, OSError) as exc:
            messagebox.showerror("Load Error", str(exc))