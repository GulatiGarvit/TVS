import cv2
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy
import numpy as np

class MapWidget(QWidget):
    """
    Map widget for displaying the airport map with the current location marker and navigation path.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("MapWidget")

        # Expand horizontally and fixed height vertically
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumHeight(100)  # Set a minimum height for the map widget

        # Create layout
        self._setup_layout()

        # Initiate map and coordinates
        self._init_map()

        # Set initial location and bearing
        self._update_location_and_bearing()

        # Set up a timer to update the location and bearing periodically
        # self.timer = QTimer(self)
        # self.timer.timeout.connect(self._update_location_and_bearing)
        # self.timer.start(100) # Update every 30 ms


    def _setup_layout(self):
        """Set up the widget's layout and add content"""
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # Create and add image label for map
        self.map_label = QLabel()
        self.map_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.map_label)

    def _update_location_and_bearing(self):
        self.current_location = (0, 0)  # Replace with actual location data
        self.current_bearing = 0 # Replace with actual bearing data

        self._update_map_image()

    def _init_map(self):
        self.map_path = "D:\\Capstone\\tvs_desktop\\assets\\igi_airport_map.jpg"  # Path to the map image
        self.map_image = cv2.imread(self.map_path)
        if self.map_image is None:
            print("Error: Could not load map image")
            return
        
        self.map_top_left_latlng = (0, 0)  # Replace with actual lat/lng coordinates
        self.map_bottom_right_latlng = (100, 100)  # Replace with actual lat/lng coordinates

        # Set default zoom level and rotation
        zoom_level = 4.0
        rotation_angle = 0.0

        # Apply zoom and rotation to the map image
        self.map_image = self._rotate_and_zoom_image(self.map_image, rotation_angle, zoom_level)

        # Prepare the map image for display
        self.map_qimage = self._prepare_map_image(self.map_image, self.map_label.width(), self.map_label.height())
        self.map_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.map_label.setPixmap(QPixmap.fromImage(self.map_qimage))

    def _rotate_and_zoom_image(self, img, angle, zoom):
        """ Rotate and zoom the image based on the given angle and zoom level """
        height, width = img.shape[:2]
        center = (width // 2, height // 2)
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, zoom)
        rotated_zoomed_image = cv2.warpAffine(img, rotation_matrix, (width, height))
        return rotated_zoomed_image
    
    def _prepare_map_image(self, img, lwidth, lheight):
        """ Prepare the map image for display by resizing and converting to QImage """
        height, width, _ = img.shape
        aspect_ratio = width / height

        # Compute the new width and height while maintaining the aspect ratio
        if lwidth / lheight > aspect_ratio:
            new_width = int(lheight * aspect_ratio)
            new_height = lheight
        else:
            new_width = lwidth
            new_height = int(lwidth / aspect_ratio)

        # Resize the image
        img = cv2.resize(img, (new_width, new_height))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Convert to QImage
        qimage = QImage(img.data, new_width, new_height, new_width * 3, QImage.Format.Format_RGB888)

        return qimage
    
    def _rotate_point(self, point, angle):
        """ Rotate a point around the origin by the given angle """
        x, y = point
        rad = np.radians(angle)
        cos_angle = np.cos(rad)
        sin_angle = np.sin(rad)
        x_rotated = x * cos_angle - y * sin_angle
        y_rotated = x * sin_angle + y * cos_angle
        return int(x_rotated), int(y_rotated)

    def _update_map_image(self):
        """ Zoom, fit and rotate the map image based on current location and bearing """
        # Clear the previous map image
        self.map_label.clear()

        # Reload the map image
        self.map_image = cv2.imread(self.map_path)
        if self.map_image is None:
            print("Error: Could not load map image")
            return
        
        # Apply zoom
        self.map_image = self._rotate_and_zoom_image(self.map_image, 0, 4.0)

        # Calculate image coordinates from lat/lng coordinates
        latlng = self.current_location
        top_left_pix = (0, 0)
        bottom_right_pix = (self.map_image.shape[1], self.map_image.shape[0])
        top_left_latlng = self.map_top_left_latlng
        bottom_right_latlng = self.map_bottom_right_latlng
        # pix = self._latlng_to_pix(latlng, top_left_pix, bottom_right_pix, top_left_latlng, bottom_right_latlng)

        # TODO: Remove this
        pix = (self.map_image.shape[1] // 2, self.map_image.shape[0] // 2)  # Center of the image for testing

        # Draw marker on the map image
        marker_img_path = "D:\\Capstone\\tvs_desktop\\assets\\airplane_marker_nobg.png"  # Path to the marker image
        marker_img = cv2.imread(marker_img_path, cv2.IMREAD_UNCHANGED)

        # Calculate the position to place the marker
        marker_x = pix[0] - marker_img.shape[1] // 2
        marker_y = pix[1] - marker_img.shape[0] // 2

        # 

        # Overlay the marker on the map image
        if marker_img is not None:
            for c in range(0, 3):
                self.map_image[marker_y:marker_y + marker_img.shape[0], marker_x:marker_x + marker_img.shape[1], c] = \
                    marker_img[:, :, c] * (marker_img[:, :, 3] / 255.0) + \
                    self.map_image[marker_y:marker_y + marker_img.shape[0], marker_x:marker_x + marker_img.shape[1], c] * \
                    (1.0 - marker_img[:, :, 3] / 255.0)
                
        
        def draw_compass(image, center, radius=250, color=(0, 255, 0), thickness=7):
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 2.5
            font_thickness = 8

            # Directions and their positions
            rad = radius + 80
            offsets = {
                'N':  (0, -rad),
                'S':  (0, rad),
                'E':  (rad, 0),
                'W':  (-rad, 0),
                'NE': (int(rad * 0.7), int(-rad * 0.7)),
                'SE': (int(rad * 0.7), int(rad * 0.7)),
                'SW': (int(-rad * 0.7), int(rad * 0.7)),
                'NW': (int(-rad * 0.7), int(-rad * 0.7))
            }

            # Draw the main compass circle
            cv2.circle(image, center, radius, color, thickness)

            # Draw tick marks
            for direction, (dx, dy) in offsets.items():
                pos = (center[0] + dx, center[1] + dy)
                tick_length = 15  # Small tick size
                end_pos = (pos[0] + int(dx / radius * tick_length), pos[1] + int(dy / radius * tick_length))
                cv2.line(image, pos, end_pos, color, 3)

                # Calculate text size for centering
                text_size, _ = cv2.getTextSize(direction, font, font_scale, font_thickness)
                text_w, text_h = text_size
                text_x = pos[0] - text_w // 2
                text_y = pos[1] + text_h // 2
                cv2.putText(image, direction, (text_x, text_y), font, font_scale, color, font_thickness)

            return image
        
        # Draw the compass on the map image
        compass_center = pix
        compass_radius = 275
        compass_color = (0, 255, 0)
        compass_thickness = 4
        self.map_image = draw_compass(self.map_image, compass_center, compass_radius, compass_color, compass_thickness)

        # Apply rotation
        self.map_image = self._rotate_and_zoom_image(self.map_image, self.current_bearing, 1.0)

        # Prepare the map image for display
        self.map_image = self._prepare_map_image(self.map_image, self.map_label.width(), self.map_label.height())

        # Convert to QPixmap and set it to the label
        self.map_qimage = QPixmap.fromImage(self.map_image)
        self.map_label.setPixmap(self.map_qimage)

    def _latlng_to_pix(self, latlng, top_left_pix, bottom_right_pix, top_left_latlng, bottom_right_latlng):
        """Convert lat/lng coordinates to pixel coordinates on the map, using Mercator projection."""

        lat, lng = latlng
        top_left_x, top_left_y = top_left_pix
        bottom_right_x, bottom_right_y = bottom_right_pix
        top_left_lat, top_left_lng = top_left_latlng
        bottom_right_lat, bottom_right_lng = bottom_right_latlng

        # Convert latitude to Mercator Y coordinate
        def lat_to_mercator_y(latitude):
            return np.log(np.tan(np.pi / 4 + np.radians(latitude) / 2))

        top_left_merc_y = lat_to_mercator_y(top_left_lat)
        bottom_right_merc_y = lat_to_mercator_y(bottom_right_lat)
        merc_y = lat_to_mercator_y(lat)

        # Normalize longitude and latitude
        x_ratio = (lng - top_left_lng) / (bottom_right_lng - top_left_lng)
        y_ratio = (top_left_merc_y - merc_y) / (top_left_merc_y - bottom_right_merc_y)

        # Compute pixel coordinates
        x_pix = top_left_x + x_ratio * (bottom_right_x - top_left_x)
        y_pix = top_left_y + y_ratio * (bottom_right_y - top_left_y)

        return int(x_pix), int(y_pix)