from datetime import date
from typing import Any
import re

from storage import CSVStorage


class DeviceManagementService:
    """Manage digital devices, employees, and assignments."""

    CONDITIONS = {"New", "Good", "Fair", "Damaged"}
    STATUSES = {"Available", "Assigned", "Maintenance"}

    def __init__(self) -> None:
        """Initialize the CSV storage service."""
        self.storage = CSVStorage()

    def get_devices(self) -> list[dict[str, Any]]:
        """Return all registered devices."""
        return self.storage.read("devices")

    def get_employees(self) -> list[dict[str, Any]]:
        """Return all registered employees."""
        return self.storage.read("employees")

    def get_assignments(self) -> list[dict[str, Any]]:
        """Return all device assignments."""
        return self.storage.read("assignments")

    @staticmethod
    def validate_text(value: str, field: str) -> str:
        """Validate a required text field."""
        value = value.strip()

        if not value:
            raise ValueError(f"{field} cannot be empty.")

        return value

    @staticmethod
    def validate_email(email: str) -> str:
        """Validate an email address."""
        email = email.strip()

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("Please enter a valid email address.")

        return email

    @staticmethod
    def validate_date(value: str) -> str:
        """Validate a date in YYYY-MM-DD format."""
        value = value.strip()

        try:
            parsed_date = date.fromisoformat(value)
        except ValueError as error:
            raise ValueError(
                "Date must use YYYY-MM-DD format."
            ) from error

        if parsed_date > date.today():
            raise ValueError("Purchase date cannot be in the future.")

        return value

    @staticmethod
    def generate_id(prefix: str, records: list[dict[str, Any]],
                    field: str) -> str:
        """Generate a unique sequential ID."""
        numbers = []

        for record in records:
            identifier = record[field]

            if identifier.startswith(prefix):
                number = identifier[len(prefix):]

                if number.isdigit():
                    numbers.append(int(number))

        return f"{prefix}{max(numbers, default=0) + 1:04d}"

    def add_device(
        self,
        name: str,
        brand: str,
        model: str,
        serial_number: str,
        category: str,
        purchase_date: str,
        condition: str
    ) -> None:
        """Register a new digital device."""
        name = self.validate_text(name, "Device name")
        brand = self.validate_text(brand, "Brand")
        model = self.validate_text(model, "Model")
        serial_number = self.validate_text(
            serial_number, "Serial number"
        ).upper()
        category = self.validate_text(category, "Category")
        purchase_date = self.validate_date(purchase_date)

        if condition not in self.CONDITIONS:
            raise ValueError("Invalid device condition.")

        devices = self.get_devices()

        if any(
            device["serial_number"].upper() == serial_number
            for device in devices
        ):
            raise ValueError("This serial number already exists.")

        device_id = self.generate_id(
            "D", devices, "device_id"
        )

        devices.append({
            "device_id": device_id,
            "name": name,
            "brand": brand,
            "model": model,
            "serial_number": serial_number,
            "category": category,
            "purchase_date": purchase_date,
            "condition": condition,
            "status": (
                "Maintenance" if condition == "Damaged"
                else "Available"
            )
        })

        self.storage.write("devices", devices)

    def update_device(
        self,
        device_id: str,
        name: str,
        brand: str,
        model: str,
        serial_number: str,
        category: str,
        purchase_date: str,
        condition: str
    ) -> None:
        """Update an existing device."""
        name = self.validate_text(name, "Device name")
        brand = self.validate_text(brand, "Brand")
        model = self.validate_text(model, "Model")
        serial_number = self.validate_text(
            serial_number, "Serial number"
        ).upper()
        category = self.validate_text(category, "Category")
        purchase_date = self.validate_date(purchase_date)

        if condition not in self.CONDITIONS:
            raise ValueError("Invalid device condition.")

        devices = self.get_devices()

        for device in devices:
            if (
                device["serial_number"].upper() == serial_number
                and device["device_id"] != device_id
            ):
                raise ValueError("Serial number already exists.")

        for device in devices:
            if device["device_id"] == device_id:
                if device["status"] == "Assigned" and condition == "Damaged":
                    raise ValueError(
                        "Return the assigned device before marking it damaged."
                    )

                device.update({
                    "name": name,
                    "brand": brand,
                    "model": model,
                    "serial_number": serial_number,
                    "category": category,
                    "purchase_date": purchase_date,
                    "condition": condition
                })

                if device["status"] != "Assigned":
                    device["status"] = (
                        "Maintenance" if condition == "Damaged"
                        else "Available"
                    )

                self.storage.write("devices", devices)
                return

        raise ValueError("Device not found.")

    def delete_device(self, device_id: str) -> None:
        """Delete a device without active assignments."""
        devices = self.get_devices()
        assignments = self.get_assignments()

        if any(
            item["device_id"] == device_id
            and item["status"] == "Assigned"
            for item in assignments
        ):
            raise ValueError(
                "Cannot delete a device that is currently assigned."
            )

        updated = [
            device for device in devices
            if device["device_id"] != device_id
        ]

        if len(updated) == len(devices):
            raise ValueError("Device not found.")

        self.storage.write("devices", updated)

    def add_employee(
        self,
        name: str,
        email: str,
        department: str
    ) -> None:
        """Register a new employee."""
        name = self.validate_text(name, "Employee name")
        email = self.validate_email(email)
        department = self.validate_text(department, "Department")

        employees = self.get_employees()

        if any(
            employee["email"].lower() == email.lower()
            for employee in employees
        ):
            raise ValueError("This email is already registered.")

        employee_id = self.generate_id(
            "E", employees, "employee_id"
        )

        employees.append({
            "employee_id": employee_id,
            "name": name,
            "email": email,
            "department": department
        })

        self.storage.write("employees", employees)

    def delete_employee(self, employee_id: str) -> None:
        """Delete an employee without active device assignments."""
        employees = self.get_employees()
        assignments = self.get_assignments()

        if any(
            item["employee_id"] == employee_id
            and item["status"] == "Assigned"
            for item in assignments
        ):
            raise ValueError(
                "Return assigned devices before deleting this employee."
            )

        updated = [
            employee for employee in employees
            if employee["employee_id"] != employee_id
        ]

        if len(updated) == len(employees):
            raise ValueError("Employee not found.")

        self.storage.write("employees", updated)

    def assign_device(
        self,
        device_id: str,
        employee_id: str
    ) -> None:
        """Assign an available device to an employee."""
        devices = self.get_devices()
        employees = self.get_employees()
        assignments = self.get_assignments()

        device = next(
            (
                item for item in devices
                if item["device_id"] == device_id
            ),
            None
        )

        employee = next(
            (
                item for item in employees
                if item["employee_id"] == employee_id
            ),
            None
        )

        if device is None:
            raise ValueError("Device not found.")

        if employee is None:
            raise ValueError("Employee not found.")

        if device["status"] != "Available":
            raise ValueError(
                "This device is not currently available."
            )

        assignment_id = self.generate_id(
            "A", assignments, "assignment_id"
        )

        assignments.append({
            "assignment_id": assignment_id,
            "device_id": device_id,
            "employee_id": employee_id,
            "assignment_date": date.today().isoformat(),
            "return_date": "",
            "status": "Assigned"
        })

        device["status"] = "Assigned"

        self.storage.write("devices", devices)
        self.storage.write("assignments", assignments)

    def return_device(self, assignment_id: str) -> None:
        """Return a device and update its availability."""
        devices = self.get_devices()
        assignments = self.get_assignments()

        assignment = next(
            (
                item for item in assignments
                if item["assignment_id"] == assignment_id
            ),
            None
        )

        if assignment is None:
            raise ValueError("Assignment not found.")

        if assignment["status"] != "Assigned":
            raise ValueError("This device has already been returned.")

        device = next(
            (
                item for item in devices
                if item["device_id"] == assignment["device_id"]
            ),
            None
        )

        if device is None:
            raise ValueError("Associated device not found.")

        assignment["status"] = "Returned"
        assignment["return_date"] = date.today().isoformat()

        device["status"] = (
            "Maintenance" if device["condition"] == "Damaged"
            else "Available"
        )

        self.storage.write("devices", devices)
        self.storage.write("assignments", assignments)

    def set_maintenance(self, device_id: str) -> None:
        """Mark an available device as undergoing maintenance."""
        devices = self.get_devices()

        for device in devices:
            if device["device_id"] == device_id:
                if device["status"] == "Assigned":
                    raise ValueError(
                        "Return the device before setting maintenance."
                    )

                device["condition"] = "Fair"
                device["status"] = "Maintenance"

                self.storage.write("devices", devices)
                return

        raise ValueError("Device not found.")

    def get_statistics(self) -> dict[str, int]:
        """Calculate inventory dashboard statistics."""
        devices = self.get_devices()
        employees = self.get_employees()
        assignments = self.get_assignments()

        return {
            "total": len(devices),
            "available": sum(
                1 for device in devices
                if device["status"] == "Available"
            ),
            "assigned": sum(
                1 for device in devices
                if device["status"] == "Assigned"
            ),
            "maintenance": sum(
                1 for device in devices
                if device["status"] == "Maintenance"
            ),
            "employees": len(employees),
            "transactions": len(assignments)
        }

    def search_devices(
        self,
        keyword: str
    ) -> list[dict[str, Any]]:
        """Search devices by ID, name, brand, model, or serial number."""
        keyword = keyword.strip().lower()

        return [
            device for device in self.get_devices()
            if keyword in " ".join([
                device["device_id"],
                device["name"],
                device["brand"],
                device["model"],
                device["serial_number"],
                device["category"],
                device["status"]
            ]).lower()
        ]