"""
Thickness classification functions
"""

import numpy as np
from config import REFERENCE_DATA

class ThicknessClassifier:
    @staticmethod
    def classify_thickness(contrast):
        """Classify based on contrast"""
        thickness = "Unknown"
        confidence = 0
        
        for layer_type, data in REFERENCE_DATA.items():
            min_val, max_val = data['contrast_range']
            if min_val <= contrast <= max_val:
                distance = abs(contrast - data['mean'])
                range_width = max_val - min_val
                confidence = max(0, 100 * (1 - 2 * distance / range_width))
                thickness = data['display_name']
                break
        
        if thickness == "Unknown":
            min_distance = float('inf')
            for layer_type, data in REFERENCE_DATA.items():
                distance = abs(contrast - data['mean'])
                if distance < min_distance:
                    min_distance = distance
                    thickness = data['display_name']
                    confidence = max(0, 70 - min_distance * 100)
        
        return thickness, confidence
    
    @staticmethod
    def calculate_statistics(intensity_profile):
        """Calculate flake statistics from intensity profile"""
        positions, intensities = zip(*intensity_profile)
        mid = len(intensities) // 2
        flake_intensity = np.mean(intensities[:mid])
        substrate_intensity = np.mean(intensities[mid:])
        
        contrast = (substrate_intensity - flake_intensity) / (substrate_intensity + 1e-6)
        thickness, confidence = ThicknessClassifier.classify_thickness(contrast)
        
        return {
            'contrast': contrast,
            'thickness': thickness,
            'confidence': confidence,
            'flake_intensity': flake_intensity,
            'substrate_intensity': substrate_intensity
        }