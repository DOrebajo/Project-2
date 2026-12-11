import csv
from pathlib import Path

data_folder = Path("data")
data_folder.mkdir(exist_ok=True)

files = {
    "devices.csv": [
        ["device_id", "name", "brand", "model", "serial_number",
         "category", "purchase_date", "condition", "status"],
        ["D0001", "Laptop", "Dell", "Latitude 5420", "DELL12345",
         "Computer", "2024-01-15", "Good", "Available"],
        ["D0002", "Laptop", "HP", "EliteBook 840", "HP12345",
         "Computer", "2024-02-10", "New", "Available"],
        ["D0003", "Smartphone", "Apple", "iPhone 15", "APPLE12345",
         "Phone", "2024-03-20", "Good", "Assigned"],
        ["D0004", "Tablet", "Samsung", "Galaxy Tab S9", "SAMSUNG12345",
         "Tablet", "2024-04-12", "Fair", "Available"],
        ["D0005", "Monitor", "LG", "UltraWide 29", "LG12345",
         "Monitor", "2024-05-15", "Good", "Maintenance"]
    ],

    "employees.csv": [
        ["employee_id", "name", "email", "department"],
        ["E0001", "John Smith", "john@example.com", "IT"],
        ["E0002", "Jane Doe", "jane@example.com", "Marketing"],
        ["E0003", "Michael Brown", "michael@example.com", "Finance"]
    ],

    "assignments.csv": [
        ["assignment_id", "device_id", "employee_id",
         "assignment_date", "return_date", "status"],
        ["A0001", "D0003", "E0001", "2026-12-01", "", "Assigned"]
    ]
}

for filename, rows in files.items():
    with (data_folder / filename).open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.writer(csv_file)
        writer.writerows(rows)

print("All CSV files created successfully!")

for filename in files:
    print(f"Created: data/{filename}")