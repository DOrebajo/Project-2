import csv
from pathlib import Path
from typing import Any


DATA_DIRECTORY = Path(__file__).parent / "data"

HEADERS = {
    "devices": [
        "device_id",
        "name",
        "brand",
        "model",
        "serial_number",
        "category",
        "purchase_date",
        "condition",
        "status"
    ],
    "employees": [
        "employee_id",
        "name",
        "email",
        "department"
    ],
    "assignments": [
        "assignment_id",
        "device_id",
        "employee_id",
        "assignment_date",
        "return_date",
        "status"
    ]
}


class CSVStorage:
    """Handle reading and writing CSV records."""

    def __init__(self) -> None:
        """Create the data folder and initialize CSV files."""
        DATA_DIRECTORY.mkdir(parents=True, exist_ok=True)

        for filename, headers in HEADERS.items():
            path = DATA_DIRECTORY / f"{filename}.csv"

            if not path.exists():
                with path.open(
                    "w",
                    newline="",
                    encoding="utf-8"
                ) as file:
                    writer = csv.DictWriter(
                        file,
                        fieldnames=headers
                    )
                    writer.writeheader()

    def read(self, filename: str) -> list[dict[str, Any]]:
        """Read records from a CSV file."""
        if filename not in HEADERS:
            raise ValueError("Invalid storage filename.")

        path = DATA_DIRECTORY / f"{filename}.csv"

        with path.open(
            "r",
            newline="",
            encoding="utf-8"
        ) as file:
            return list(csv.DictReader(file))

    def write(
        self,
        filename: str,
        records: list[dict[str, Any]]
    ) -> None:
        """Write records to a CSV file."""
        if filename not in HEADERS:
            raise ValueError("Invalid storage filename.")

        path = DATA_DIRECTORY / f"{filename}.csv"

        with path.open(
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=HEADERS[filename]
            )
            writer.writeheader()
            writer.writerows(records)