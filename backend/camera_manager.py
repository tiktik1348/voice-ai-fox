import os
import cv2
import numpy as np
import logging
from typing import Optional, Tuple
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CameraManager:
    """
    Camera access for computer vision features
    Helps blind/visually impaired users by describing what's visible
    """
    
    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.camera = None
        self.is_initialized = False
        self._init_camera()
    
    def _init_camera(self):
        """Initialize camera"""
        try:
            self.camera = cv2.VideoCapture(self.camera_index)
            if self.camera.isOpened():
                self.is_initialized = True
                logger.info(f"Camera initialized (index: {self.camera_index})")
            else:
                logger.warning("Failed to initialize camera")
        except Exception as e:
            logger.error(f"Camera initialization error: {e}")
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """Capture a single frame from camera"""
        if not self.is_initialized or not self.camera.isOpened():
            logger.warning("Camera not available")
            return None
        
        try:
            ret, frame = self.camera.read()
            if ret:
                logger.info("Frame captured")
                return frame
            else:
                logger.warning("Failed to capture frame")
                return None
        except Exception as e:
            logger.error(f"Error capturing frame: {e}")
            return None
    
    def get_frame_description(self, frame: np.ndarray) -> str:
        """
        Analyze frame and provide text description
        Uses basic computer vision techniques
        """
        try:
            if frame is None:
                return "Unable to capture image from camera"
            
            # Detect edges
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 100, 200)
            
            # Find contours (objects)
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Analyze colors
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            height, width = frame.shape[:2]
            
            description_parts = [
                f"The camera view is {width}x{height} pixels.",
                f"I can detect approximately {len(contours)} objects or shapes."
            ]
            
            # Color analysis
            avg_color = np.mean(frame, axis=(0, 1))
            b, g, r = avg_color
            
            if r > 150:
                description_parts.append("I see mostly red/warm tones.")
            elif g > 150:
                description_parts.append("I see mostly green tones.")
            elif b > 150:
                description_parts.append("I see mostly blue tones.")
            else:
                description_parts.append("I see neutral/mixed colors.")
            
            # Brightness analysis
            brightness = np.mean(gray)
            if brightness > 200:
                description_parts.append("The scene is very bright.")
            elif brightness < 50:
                description_parts.append("The scene is quite dark.")
            else:
                description_parts.append("The lighting is moderate.")
            
            return " ".join(description_parts)
        except Exception as e:
            logger.error(f"Error analyzing frame: {e}")
            return "Unable to analyze camera feed"
    
    def save_snapshot(self, filename: Optional[str] = None) -> Optional[str]:
        """Save snapshot to file"""
        try:
            frame = self.capture_frame()
            if frame is None:
                return None
            
            if filename is None:
                filename = f"data/snapshots/camera_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            cv2.imwrite(filename, frame)
            logger.info(f"Snapshot saved: {filename}")
            return filename
        except Exception as e:
            logger.error(f"Error saving snapshot: {e}")
            return None
    
    def detect_faces(self, frame: np.ndarray) -> list:
        """Detect faces in frame"""
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            face_cascade = cv2.CascadeClassifier(cascade_path)
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
            
            return [{'x': int(x), 'y': int(y), 'w': int(w), 'h': int(h)} for x, y, w, h in faces]
        except Exception as e:
            logger.error(f"Error detecting faces: {e}")
            return []
    
    def detect_motion(self, frame1: np.ndarray, frame2: np.ndarray) -> bool:
        """Detect motion between two frames"""
        try:
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
            
            diff = cv2.absdiff(gray1, gray2)
            _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
            
            motion_pixels = cv2.countNonZero(thresh)
            total_pixels = gray1.shape[0] * gray1.shape[1]
            motion_percentage = (motion_pixels / total_pixels) * 100
            
            return motion_percentage > 5  # If more than 5% pixels changed
        except Exception as e:
            logger.error(f"Error detecting motion: {e}")
            return False
    
    def get_camera_status(self) -> dict:
        """Get camera status"""
        return {
            'initialized': self.is_initialized,
            'available': self.camera is not None and self.camera.isOpened() if self.camera else False,
            'camera_index': self.camera_index,
            'timestamp': datetime.now().isoformat()
        }
    
    def release_camera(self):
        """Release camera resources"""
        try:
            if self.camera:
                self.camera.release()
                self.is_initialized = False
                logger.info("Camera released")
        except Exception as e:
            logger.error(f"Error releasing camera: {e}")

# Global camera manager instance
camera_manager = CameraManager()
