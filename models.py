from dataclasses import dataclass


@dataclass
class Device:
    """Represent a digital device in the inventory."""

    device_id: str
    name: str
    brand: str
    model: str
    serial_number: str
    category: str
    purchase_date: str
    condition: str
    status: str


@dataclass
class Employee:
    """Represent an employee registered in the system."""

    employee_id: str
    name: str
    email: str
    department: str


@dataclass
class Assignment:
    """Represent a device assignment transaction."""

    assignment_id: str
    device_id: str
    employee_id: str
    assignment_date: str
    return_date: str
    status: str