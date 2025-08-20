"""
Aircraft Navigation System - Main Entry Point
This application provides a dashboard for aircraft navigation with a webcam feed
and multiple swappable content panels.
"""
import sys
from PyQt6.QtWidgets import QApplication
from main_window import AircraftNavigationDashboard

if __name__ == "__main__":
    app = QApplication(sys.argv)
    dashboard = AircraftNavigationDashboard()
    dashboard.show()
    sys.exit(app.exec())
