```mermaid
classDiagram
    class ABC {
        <<abstract>>
    }
    class AuditMixin {
        +list audit_log
        +__init__(*args, **kwargs)
        +log_action(action: str) None
    }
    class BaseQuote {
        <<abstract>>
        +float tax_rate$
        +tuple ALLOWED_STATUSES$
        -str _client_name
        -str _event_date
        -int _hours
        -str _status
        +str quote_id
        +calculate_total()* float
        +package_type()* str
        +update_status(new_status: str, note: str) str
        +set_tax_rate(new_rate: float)$ None
        +is_valid_quote_id(qid: str)$ bool
        +__str__() str
        +__gt__(other: BaseQuote) bool
        +__add__(other: BaseQuote) float
    }
    class WeddingPackageQuote {
        +float BASE_RATE_PER_HOUR$
        +float ALBUM_COST$
        -int _album_pages
        +package_type() str
        +calculate_total() float
    }
    class PortraitPackageQuote {
        +float BASE_RATE_PER_HOUR$
        -int _edited_prints
        +package_type() str
        +calculate_total() float
    }
    class QuoteTrackerService {
        +dict STATUS_PRIORITY$
        +list~BaseQuote~ quotes
        +int operation_count
        +list~str~ activity_history
        +has_date_conflict(event_date: str, exclude_id: str) tuple
        +add_quote(quote: BaseQuote, allow_conflict: bool) str
        +update_quote_status(quote_id: str, new_status: str, note: str) str
        +recursive_total(index: int) float
        +get_unique_booked_dates() set
        +get_status_counts() dict
        +filter_by_status_and_sort(status_filter: str) list
        +build_client_date_pairs() list
        +summarize_flex_args(*extra_notes, **meta) str
        +save_to_csv(filepath: str) str
        +load_from_csv(filepath: str) str
    }
    class QuoteTrackerGUI {
        +tk.Tk root
        +QuoteTrackerService service
        +str default_csv
        +on_add_quote() None
        +on_update_status() None
        +on_show_report() None
        +on_compare_top_two() None
        +on_save_csv() None
        +on_load_csv() None
    }

    ABC <|-- BaseQuote
    AuditMixin <|-- WeddingPackageQuote
    BaseQuote <|-- WeddingPackageQuote
    AuditMixin <|-- PortraitPackageQuote
    BaseQuote <|-- PortraitPackageQuote
    QuoteTrackerService "1" o-- "*" BaseQuote : manages
    QuoteTrackerGUI "1" --> "1" QuoteTrackerService : uses
```
