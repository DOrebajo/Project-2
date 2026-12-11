import sys
from PyQt6.QtWidgets import QApplication
from gui import DigitalDeviceManagementGUI


def main() -> None:
    """Initialize and launch the application."""
    app = QApplication(sys.argv)

    window = DigitalDeviceManagementGUI()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()