from abc import ABC, abstractmethod
from datetime import datetime


class AuditMixin:
    """Mixin class to demonstrate multiple inheritance and MRO."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.audit_log = []

    def log_action(self, action: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.audit_log.append(f"[{timestamp}] {action}")


class BaseQuote(ABC):
    """Abstract base class representing a photography package quote."""

    tax_rate = 0.05  # Class attribute (5% service tax)
    ALLOWED_STATUSES = ("Quoted", "Confirmed", "Editing", "Delivered")

    def __init__(self, quote_id: str, client_name: str, event_date: str, hours: int, status: str = "Quoted"):
        self.quote_id = quote_id
        self.client_name = client_name
        self.event_date = event_date
        self.hours = hours
        self.status = status

    @property
    def client_name(self) -> str:
        return self._client_name

    @client_name.setter
    def client_name(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Client name cannot be empty.")
        self._client_name = value.strip()

    @property
    def event_date(self) -> str:
        return self._event_date

    @event_date.setter
    def event_date(self, value: str) -> None:
        try:
            datetime.strptime(value.strip(), "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Event date must be in YYYY-MM-DD format.") from exc
        self._event_date = value.strip()

    @property
    def hours(self) -> int:
        return self._hours

    @hours.setter
    def hours(self, value: int) -> None:
        if int(value) <= 0:
            raise ValueError("Coverage hours must be greater than 0.")
        self._hours = int(value)

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        if value not in self.ALLOWED_STATUSES:
            raise ValueError(f"Status must be one of {self.ALLOWED_STATUSES}.")
        self._status = value

    @abstractmethod
    def calculate_total(self) -> float:
        """Compute total package quote amount."""
        pass

    @abstractmethod
    def package_type(self) -> str:
        """Return concrete package category."""
        pass

    def update_status(self, new_status: str, note: str = "") -> str:
        """Simulates method overloading via optional argument."""
        self.status = new_status
        return f"{self.quote_id} updated to '{new_status}'" + (f" ({note})" if note else "")

    @classmethod
    def set_tax_rate(cls, new_rate: float) -> None:
        if not (0 <= new_rate <= 0.5):
            raise ValueError("Tax rate must be between 0.0 and 0.5.")
        cls.tax_rate = new_rate

    @staticmethod
    def is_valid_quote_id(qid: str) -> bool:
        return bool(qid and qid.strip().startswith("Q-"))

    def __str__(self) -> str:
        return (
            f"[{self.quote_id}] {self.client_name} | {self.package_type()} | "
            f"Date: {self.event_date} | Hrs: {self.hours} | "
            f"Total: PKR {self.calculate_total():,.0f} | Status: {self.status}"
        )

    def __gt__(self, other: "BaseQuote") -> bool:
        """Compare quotes by total price."""
        if not isinstance(other, BaseQuote):
            return NotImplemented
        return self.calculate_total() > other.calculate_total()

    def __add__(self, other: "BaseQuote") -> float:
        """Combine total revenue of two quotes."""
        if not isinstance(other, BaseQuote):
            return NotImplemented
        return self.calculate_total() + other.calculate_total()


class WeddingPackageQuote(AuditMixin, BaseQuote):
    """Concrete implementation for Wedding photography + physical album."""

    BASE_RATE_PER_HOUR = 8000.0
    ALBUM_COST = 15000.0

    def __init__(
        self,
        quote_id: str,
        client_name: str,
        event_date: str,
        hours: int,
        album_pages: int = 30,
        status: str = "Quoted",
    ):
        super().__init__(quote_id, client_name, event_date, hours, status)
        self.album_pages = album_pages
        self.log_action("Created Wedding Package Quote")

    @property
    def album_pages(self) -> int:
        return self._album_pages

    @album_pages.setter
    def album_pages(self, value: int) -> None:
        if int(value) < 10:
            raise ValueError("Wedding album must have at least 10 pages.")
        self._album_pages = int(value)

    def package_type(self) -> str:
        return "Wedding"

    def calculate_total(self) -> float:
        extra_pages = max(0, self.album_pages - 30)
        subtotal = (self.hours * self.BASE_RATE_PER_HOUR) + self.ALBUM_COST + (extra_pages * 400.0)
        return round(subtotal * (1 + self.tax_rate), 2)


class PortraitPackageQuote(AuditMixin, BaseQuote):
    """Concrete implementation for Portrait/Studio sessions."""

    BASE_RATE_PER_HOUR = 5000.0

    def __init__(
        self,
        quote_id: str,
        client_name: str,
        event_date: str,
        hours: int,
        edited_prints: int = 15,
        status: str = "Quoted",
    ):
        super().__init__(quote_id, client_name, event_date, hours, status)
        self.edited_prints = edited_prints
        self.log_action("Created Portrait Package Quote")

    @property
    def edited_prints(self) -> int:
        return self._edited_prints

    @edited_prints.setter
    def edited_prints(self, value: int) -> None:
        if int(value) < 0:
            raise ValueError("Edited prints cannot be negative.")
        self._edited_prints = int(value)

    def package_type(self) -> str:
        return "Portrait"

    def calculate_total(self) -> float:
        subtotal = (self.hours * self.BASE_RATE_PER_HOUR) + (self.edited_prints * 250.0)
        return round(subtotal * (1 + self.tax_rate), 2)