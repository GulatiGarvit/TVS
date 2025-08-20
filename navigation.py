"""
Navigation Module
Contains the sidebar navigation panel for the aircraft dashboard.
"""
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QPalette
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel

class NavigationSidebar(QWidget):
    """
    Sidebar navigation panel that displays flight information and controls.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(200)  # Set width for navigation pane
        
        # Set up appearance
        self._setup_appearance()
        
        # Create and populate layout
        self._setup_layout()
    
    def _setup_appearance(self):
        """Set up the visual appearance of the navigation sidebar"""
        # Set background color
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#2C3E50"))
        self.setAutoFillBackground(True)
        self.setPalette(palette)
    
    def _setup_layout(self):
        """Set up the layout and add navigation items"""
        # Create layout
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(10, 20, 10, 20)
        
        # Add title
        self._add_title(layout)
        
        # Add navigation items
        self._add_navigation_items(layout)
        
        # Add spacer at the bottom
        layout.addStretch()
    
    def _add_title(self, layout):
        """Add the title to the navigation sidebar"""
        title = QLabel("Aircraft Navigation")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        layout.addWidget(title)
    
    def _add_navigation_items(self, layout):
        """Add navigation items to the sidebar"""
        # Define navigation items
        nav_items = [
            "Altitude: 30,000 ft",
            "Heading: 270°",
            "Speed: 550 mph",
            "Coordinates: 37.7749° N, 122.4194° W",
            "Fuel: 75%",
            "ETA: 2h 15m"
        ]
        
        # Create and add labels for each item
        for item in nav_items:
            label = QLabel(item)
            label.setStyleSheet("color: white; background-color: #34495E; padding: 8px; border-radius: 4px;")
            layout.addWidget(label)
