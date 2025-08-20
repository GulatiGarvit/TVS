"""
Main Window Module
Contains the primary application window class that manages the layout and widget interactions.
"""
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QFrame, QSizePolicy, QApplication
)
from widgets.webcam_widget import WebcamWidget
from widgets.map_widget import MapWidget
from navigation import NavigationSidebar

class AircraftNavigationDashboard(QMainWindow):
    """
    Main application window that displays the aircraft navigation dashboard.
    Manages the layout and interaction between different panels.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Aircraft Navigation System")
        self.setFixedSize(QSize(800, 480))
        
        # Initialize UI components
        self._setup_main_layout()
        self._create_content_widgets()
        self._setup_content_frames()
        self._initialize_widget_placement()
        self._connect_event_handlers()
        
    def _setup_main_layout(self):
        """Set up the main application layout structure"""
        # Create main container widget and layout
        self.main_container = QWidget()
        main_layout = QHBoxLayout(self.main_container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Add navigation sidebar
        self.navigation_sidebar = NavigationSidebar()
        main_layout.addWidget(self.navigation_sidebar)
        
        # Create content area
        self.content_area = QWidget()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(8, 0, 8, 0)
        self.content_layout.setSpacing(10)
        main_layout.addWidget(self.content_area)
        
        # Create primary display area (top box)
        self.primary_display = QFrame()
        self.primary_display.setFrameShape(QFrame.Shape.StyledPanel)
        self.primary_display.setLineWidth(2)
        self.primary_display_layout = QVBoxLayout(self.primary_display)
        self.primary_display_layout.setContentsMargins(0, 0, 0, 0)  # Remove margins here
        self.primary_display_layout.setSpacing(0)  # Optional: set spacing to 0 to avoid any space between widgets
        self.content_layout.addWidget(self.primary_display, 7)  # 70% of the space
        
        # Create secondary display area (bottom container with two panels)
        self.secondary_display = QWidget()
        self.secondary_display.sizePolicy = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)
        self.secondary_display.setMinimumHeight(100)  # Set a minimum height for the secondary display
        self.secondary_display_layout = QHBoxLayout(self.secondary_display)
        self.secondary_display_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.addWidget(self.secondary_display, 3)  # 30% of the space
        
        # Set the main container as central widget
        self.setCentralWidget(self.main_container)
    
    def _create_content_widgets(self):
        """Create the content widgets for the dashboard"""
        # Create the three main content widgets
        self.webcam_widget = WebcamWidget()
        self.map_widget = MapWidget()
        self.image2 = MapWidget()
    
    def _setup_content_frames(self):
        """Set up frames to contain content widgets"""
        # Create frames for secondary panels
        self.left_panel = QFrame()
        self.left_panel.setFrameShape(QFrame.Shape.StyledPanel)
        self.left_panel.setLineWidth(2)
        self.left_panel_layout = QVBoxLayout(self.left_panel)
        self.left_panel_layout.setContentsMargins(0, 0, 0, 0)
        
        self.right_panel = QFrame()
        self.right_panel.setFrameShape(QFrame.Shape.StyledPanel)
        self.right_panel.setLineWidth(2)
        self.right_panel_layout = QVBoxLayout(self.right_panel)
        self.right_panel_layout.setContentsMargins(0, 0, 0, 0)
        
        # Add panels to secondary display area with equal stretch
        self.secondary_display_layout.addWidget(self.left_panel, 1)
        self.secondary_display_layout.addWidget(self.right_panel, 1)
    
    def _initialize_widget_placement(self):
        """Set the initial placement of content widgets"""
        # Initial setup: Webcam feed in primary display, images in secondary panels
        self.primary_display_layout.addWidget(self.webcam_widget)
        self.left_panel_layout.addWidget(self.map_widget)
        self.right_panel_layout.addWidget(self.image2)
    
    def _connect_event_handlers(self):
        """Connect event handlers for interactive elements"""
        # Connect click events for panel swapping
        self.left_panel.mousePressEvent = lambda event: self._swap_with_primary(self.left_panel)
        self.right_panel.mousePressEvent = lambda event: self._swap_with_primary(self.right_panel)
    
    def _swap_with_primary(self, clicked_panel):
        """
        Swap the content of the clicked secondary panel with the primary display.
        
        Args:
            clicked_panel: The secondary panel that was clicked
        """
        # Get the widget from the clicked panel
        secondary_widget = self._get_first_widget_from_layout(clicked_panel.layout())
        if not secondary_widget:
            return
        
        # Get the widget from the primary display
        primary_widget = self._get_first_widget_from_layout(self.primary_display_layout)
        if not primary_widget or primary_widget == secondary_widget:
            return
        
        # Remove widgets from their current layouts
        clicked_panel.layout().removeWidget(secondary_widget)
        self.primary_display_layout.removeWidget(primary_widget)
        
        # Update size policies for the new containers
        secondary_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        primary_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        # Swap the widgets
        clicked_panel.layout().addWidget(primary_widget)
        self.primary_display_layout.addWidget(secondary_widget)
        
        # Reset minimum widths to allow proper resizing
        self.left_panel.setMinimumWidth(0)
        self.right_panel.setMinimumWidth(0)
        
        # Force layout updates
        self._update_layouts()
    
    def _get_first_widget_from_layout(self, layout):
        """
        Helper method to get the first widget from a layout.
        
        Args:
            layout: The layout to extract a widget from
            
        Returns:
            The first widget in the layout, or None if no widget exists
        """
        for i in range(layout.count()):
            widget = layout.itemAt(i).widget()
            if widget:
                return widget
        return None
    
    def _update_layouts(self):
        """Force layout updates to ensure proper resizing after widget swaps"""
        # Update layouts
        self.secondary_display_layout.update()
        self.primary_display_layout.update()
        
        # Process events to ensure layout changes take effect immediately
        QApplication.processEvents()
        
        # Update geometry to ensure proper resizing
        self.left_panel.updateGeometry()
        self.right_panel.updateGeometry()
        self.primary_display.updateGeometry()
        
        # Ensure secondary panels have equal stretch
        self.secondary_display_layout.setStretch(0, 1)
        self.secondary_display_layout.setStretch(1, 1)
