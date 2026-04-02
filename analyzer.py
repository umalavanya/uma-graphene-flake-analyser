"""
Core analysis functions
"""
import cv2
import numpy as np

class GrapheneAnalyzer:
    def __init__(self):
        self.points = []
    
    def analyze_intensity_profile(self, image, points):
        """Analyze intensity between two points"""
        if len(points) != 2:
            return None
        
        point1, point2 = points
        
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # Normalize
        gray_norm = gray.astype(np.float32) / 255.0
        
        # Extract intensity profile
        line_length = int(np.sqrt((point2[0] - point1[0])**2 + 
                                 (point2[1] - point1[1])**2))
        intensity_profile = []
        
        for i in range(line_length):
            x = int(point1[0] + (point2[0] - point1[0]) * i / max(line_length-1, 1))
            y = int(point1[1] + (point2[1] - point1[1]) * i / max(line_length-1, 1))
            
            if 0 <= x < gray_norm.shape[1] and 0 <= y < gray_norm.shape[0]:
                # Sample 3x3 region
                y_min = max(0, y-1)
                y_max = min(gray_norm.shape[0], y+2)
                x_min = max(0, x-1)
                x_max = min(gray_norm.shape[1], x+2)
                
                region = gray_norm[y_min:y_max, x_min:x_max]
                if region.size > 0:
                    intensity = np.mean(region)
                    intensity_profile.append((i / max(line_length-1, 1), intensity))
        
        return intensity_profile