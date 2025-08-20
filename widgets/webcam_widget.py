import cv2
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy


class WebcamWidget(QWidget):
    """
    Widget that displays a live webcam feed.
    Handles webcam initialization, frame capture, and display.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Webcam Feed")

        # Set size policy to expand in both directions
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Set up layout
        self._setup_layout()

        # Initialize webcam
        self._initialize_webcam()

        # Set up timer for webcam updates
        self._setup_update_timer()

    def _setup_layout(self):
        """Set up the widget's layout"""
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # Create webcam display label
        self.display_label = QLabel("Initializing Webcam...")
        self.display_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.display_label)

    def _initialize_webcam(self):
        """Initialize the webcam capture"""
        self.webcam = cv2.VideoCapture(0)
        if not self.webcam.isOpened():
            self.display_label.setText("Error: Could not open webcam")

    def _setup_update_timer(self):
        """Set up timer for regular frame updates"""
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_frame)
        self.update_timer.start(30)  # Update every 30ms (approx. 33 fps)

    def update_frame(self):
        """Capture and display the current webcam frame"""
        if self.webcam.isOpened():
            success, frame = self.webcam.read()
            if success:
                frame = self._crop_and_resize(frame)
                self._display_image(frame)

    def _crop_and_resize(self, frame):
        """Zoom into the center of the webcam feed to fill the widget area while maintaining proportions."""
        frame_height, frame_width, _ = frame.shape
        widget_width = self.display_label.width()
        widget_height = self.display_label.height()

        if widget_width == 0 or widget_height == 0:
            return frame  # Avoid processing when the widget is not yet properly initialized

        # Determine the aspect ratios
        frame_aspect = frame_width / frame_height
        widget_aspect = widget_width / widget_height

        if frame_aspect > widget_aspect:
            # Frame is wider than widget, crop width
            new_width = int(frame_height * widget_aspect)
            new_height = frame_height
        else:
            # Frame is taller than widget, crop height
            new_height = int(frame_width / widget_aspect)
            new_width = frame_width

        # Compute cropping region (center crop)
        x1 = (frame_width - new_width) // 2
        y1 = (frame_height - new_height) // 2
        x2 = x1 + new_width
        y2 = y1 + new_height

        # Crop the frame to match the widget's aspect ratio, centered on the frame
        cropped_frame = frame[y1:y2, x1:x2]

        # Resize while keeping proportions intact
        resized_frame = cv2.resize(cropped_frame, (widget_width, widget_height), interpolation=cv2.INTER_AREA)

        return resized_frame
    
    def _display_image(self, frame):
        """Convert OpenCV frame to QPixmap and display it in QLabel."""
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        height, width, channels = frame.shape
        image = QImage(frame.data, width, height, width * channels, QImage.Format.Format_RGB888)

        # Scale the image to completely fill the label
        pixmap = QPixmap.fromImage(image)
        self.display_label.setPixmap(pixmap)

    def resizeEvent(self, event):
        """Handle resizing to make sure the image always fills the available space."""
        super().resizeEvent(event)
        self.update_frame()

    def closeEvent(self, event):
        """Release webcam resources when the widget is closed"""
        self.webcam.release()
        super().closeEvent(event)
