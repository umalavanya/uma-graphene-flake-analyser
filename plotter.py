"""
Plotting functions
"""
import matplotlib.pyplot as plt
import cv2
import numpy as np
from config import REFERENCE_DATA

class ResultPlotter:
    @staticmethod
    def plot_results(image, points, intensity_profile, stats):
        """Plot analysis results"""
        if not intensity_profile:
            return
        
        positions, intensities = zip(*intensity_profile)
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Plot 1: Image with points
        if len(image.shape) == 3:
            axes[0].imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        else:
            axes[0].imshow(image, cmap='gray')
        
        if len(points) == 2:
            x_coords, y_coords = zip(*points)
            axes[0].plot(x_coords, y_coords, 'r-', linewidth=2, alpha=0.7)
            axes[0].plot(x_coords[0], y_coords[0], 'o', markersize=10, 
                        color='yellow', markeredgecolor='white', markeredgewidth=2)
            axes[0].plot(x_coords[1], y_coords[1], 'o', markersize=10, 
                        color='cyan', markeredgecolor='white', markeredgewidth=2)
        
        axes[0].set_title("Selected Points")
        axes[0].set_xlabel("X (pixels)")
        axes[0].set_ylabel("Y (pixels)")
        
        # Plot 2: Intensity profile
        axes[1].plot(positions, intensities, 'b-', linewidth=2, 
                    label='Intensity Profile')
        
        # Add reference ranges
        for layer_type, data in REFERENCE_DATA.items():
            intensity_min = stats['substrate_intensity'] * (1 - data['contrast_range'][1])
            intensity_max = stats['substrate_intensity'] * (1 - data['contrast_range'][0])
            axes[1].axhspan(intensity_min, intensity_max, alpha=0.15, 
                          color=data['color'], label=data['display_name'])
        
        axes[1].axhline(y=stats['flake_intensity'], color='black', linewidth=3, 
                       label=f'Current: {stats["thickness"]}')
        
        axes[1].set_xlabel('Position (0=flake, 1=substrate)')
        axes[1].set_ylabel('Normalized Intensity')
        axes[1].set_title('Intensity Profile Analysis')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        # Add result text
        result_text = (f"Result: {stats['thickness']}\n"
                      f"Confidence: {stats['confidence']:.1f}%\n"
                      f"Contrast: {stats['contrast']:.4f}")
        props = dict(boxstyle='round', facecolor='lightgray', alpha=0.8)
        axes[1].text(0.05, 0.95, result_text, transform=axes[1].transAxes, 
                    fontsize=12, verticalalignment='top', bbox=props)
        
        plt.tight_layout()
        plt.show()
    
    @staticmethod
    def print_results(stats):
        """Print analysis results to console"""
        print("\n" + "="*60)
        print("ANALYSIS RESULTS:")
        print("="*60)
        print(f"Thickness: {stats['thickness']}")
        print(f"Confidence: {stats['confidence']:.1f}%")
        print(f"Contrast: {stats['contrast']:.4f}")
        print(f"Flake Intensity: {stats['flake_intensity']:.4f}")
        print(f"Substrate Intensity: {stats['substrate_intensity']:.4f}")
        print("="*60)