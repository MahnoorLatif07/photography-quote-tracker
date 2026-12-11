import csv
from functools import wraps
from typing import Callable, List, Tuple
from models import BaseQuote, PortraitPackageQuote, WeddingPackageQuote


def track_operation(func: Callable) -> Callable:
    """Custom decorator that logs service calls and maintains an execution count."""

    @wraps(func)
    def wrapper(self, *args, **kwargs):
        self.operation_count += 1
        result = func(self, *args, **kwargs)
        self.activity_history.append(f"#{self.operation_count}: {func.__name__}")
        return result

    return wrapper


class QuoteTrackerService:
    """Manages photography quotes, album delivery tracking, rules, reports, and CSV storage."""

    STATUS_PRIORITY = {
        "Delivered": 1,
        "Editing": 2,
        "Confirmed": 3,
        "Quoted": 4,
    }

    def __init__(self, quotes: List[BaseQuote] = None):
        self.quotes: List[BaseQuote] = list(quotes) if quotes else []
        self.operation_count: int = 0
        self.activity_history: List[str] = []

    def has_date_conflict(self, event_date: str, exclude_id: str = "") -> Tuple[bool, str]:
        """Domain rule: prevents double-booking an active/confirmed date on the same day."""
        for q in self.quotes:
            if q.quote_id == exclude_id:
                continue
            if q.event_date == event_date and q.status in ("Confirmed", "Editing"):
                return True, f"Date conflict on {event_date}: {q.quote_id} ({q.client_name}) is '{q.status}'."
        return False, "No date conflict."

    @track_operation
    def add_quote(self, quote: BaseQuote, allow_conflict: bool = False) -> str:
        """Adds a quote after checking duplicate ID and date conflict rule."""
        if any(existing.quote_id == quote.quote_id for existing in self.quotes):
            raise ValueError(f"Duplicate Quote ID '{quote.quote_id}'.")

        conflict, msg = self.has_date_conflict(quote.event_date)
        if conflict and not allow_conflict:
            raise ValueError(msg)

        self.quotes.append(quote)
        return f"Added {quote.quote_id} for {quote.client_name}."

    @track_operation
    def update_quote_status(self, quote_id: str, new_status: str, note: str = "") -> str:
        """Updates album delivery status of an existing quote."""
        target = self._find_quote(quote_id)
        if target is None:
            raise ValueError(f"Quote ID '{quote_id}' not found.")

        if new_status in ("Confirmed", "Editing"):
            conflict, msg = self.has_date_conflict(target.event_date, exclude_id=quote_id)
            if conflict:
                raise ValueError(msg)

        return target.update_status(new_status, note)

    def _find_quote(self, quote_id: str):
        for q in self.quotes:
            if q.quote_id.lower() == quote_id.strip().lower():
                return q
        return None

    def recursive_total(self, index: int = 0) -> float:
        """Recursive routine to sum total value across quotes."""
        if index >= len(self.quotes):
            return 0.0
        return round(self.quotes[index].calculate_total() + self.recursive_total(index + 1), 2)

    def get_unique_booked_dates(self) -> set:
        """Uses a set comprehension to collect unique event dates."""
        return {q.event_date for q in self.quotes}

    def get_status_counts(self) -> dict:
        """Uses a dictionary to count quotes per delivery status."""
        counts = {status: 0 for status in BaseQuote.ALLOWED_STATUSES}
        for q in self.quotes:
            counts[q.status] = counts.get(q.status, 0) + 1
        return counts

    def filter_by_status_and_sort(self, status_filter: str = "All") -> List[str]:
        """Uses filter(), map(), and lambda to return formatted quote summaries."""
        if status_filter == "All":
            filtered = self.quotes
        else:
            filtered = list(filter(lambda q: q.status == status_filter, self.quotes))

        sorted_quotes = sorted(filtered, key=lambda q: q.calculate_total(), reverse=True)
        return list(map(lambda q: str(q), sorted_quotes))

    def build_client_date_pairs(self) -> List[Tuple[str, str]]:
        """Demonstrates zip() pairing client names with their event dates."""
        clients = [q.client_name for q in self.quotes]
        dates = [q.event_date for q in self.quotes]
        return list(zip(clients, dates))

    def summarize_flex_args(self, *extra_notes: str, **meta) -> str:
        """Demonstrates *args and **kwargs for flexible report notes/metadata."""
        parts = [f"Total Quotes: {len(self.quotes)}", f"Recursive Sum: PKR {self.recursive_total():,.0f}"]
        for k, v in meta.items():
            parts.append(f"{k}: {v}")
        if extra_notes:
            parts.append("Notes: " + " | ".join(extra_notes))
        return " ; ".join(parts)

    @track_operation
    def save_to_csv(self, filepath: str) -> str:
        """Saves all quotes to a CSV file with exception handling."""
        if not filepath.strip():
            raise ValueError("File path cannot be empty.")

        fieldnames = [
            "quote_id",
            "package_type",
            "client_name",
            "event_date",
            "hours",
            "status",
            "detail_metric",
        ]
        try:
            with open(filepath, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                for q in self.quotes:
                    if isinstance(q, WeddingPackageQuote):
                        metric = q.album_pages
                    elif isinstance(q, PortraitPackageQuote):
                        metric = q.edited_prints
                    else:
                        metric = 0

                    writer.writerow(
                        {
                            "quote_id": q.quote_id,
                            "package_type": q.package_type(),
                            "client_name": q.client_name,
                            "event_date": q.event_date,
                            "hours": q.hours,
                            "status": q.status,
                            "detail_metric": metric,
                        }
                    )
            return f"Saved {len(self.quotes)} quotes to '{filepath}'."
        except OSError as exc:
            raise OSError(f"Failed to write CSV file '{filepath}': {exc}") from exc

    @track_operation
    def load_from_csv(self, filepath: str) -> str:
        """Loads quotes from a CSV file and rebuilds domain objects."""
        if not filepath.strip():
            raise ValueError("File path cannot be empty.")

        loaded_quotes: List[BaseQuote] = []
        try:
            with open(filepath, mode="r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row_num, row in enumerate(reader, start=2):
                    pkg_type = (row.get("package_type") or "").strip()
                    qid = (row.get("quote_id") or "").strip()
                    client = (row.get("client_name") or "").strip()
                    date_str = (row.get("event_date") or "").strip()
                    status = (row.get("status") or "Quoted").strip()

                    try:
                        hours = int(row.get("hours", 0))
                        metric = int(row.get("detail_metric", 0))
                    except ValueError as exc:
                        raise ValueError(f"Invalid number at CSV row {row_num}.") from exc

                    if pkg_type == "Wedding":
                        obj = WeddingPackageQuote(qid, client, date_str, hours, album_pages=max(10, metric), status=status)
                    elif pkg_type == "Portrait":
                        obj = PortraitPackageQuote(qid, client, date_str, hours, edited_prints=max(0, metric), status=status)
                    else:
                        raise ValueError(f"Unknown package_type '{pkg_type}' at CSV row {row_num}.")

                    loaded_quotes.append(obj)

            self.quotes = loaded_quotes
            return f"Loaded {len(self.quotes)} quotes from '{filepath}'."
        except FileNotFoundError as exc:
            raise FileNotFoundError(f"CSV file '{filepath}' not found.") from exc
        except OSError as exc:
            raise OSError(f"Error reading CSV file '{filepath}': {exc}") from exc