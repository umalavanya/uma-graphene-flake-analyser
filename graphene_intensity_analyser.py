import numpy as np
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from scipy import ndimage, signal, optimize
import cv2
from skimage import filters, exposure
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
import warnings
import os
from datetime import datetime
warnings.filterwarnings('ignore')

class GrapheneLayerAnalyzerGUI:
    def __init__(self):
        self.layer_thresholds = {
            'monolayer': 0.85,
            'bilayer': 0.75,
            'trilayer': 0.65,
            'multilayer': 0.55
        }
        self.white_balance_params = {
            'enabled': True,
            'method': 'gray_world',  # 'gray_world', 'white_patch', 'histogram_matching'
            'reference_percentile': 95,
            'saturation_level': 255
        }
        self.line_coords = None
        self.analysis_results = None
        self.current_image = None
        
    def apply_white_balance(self, image, method='gray_world', reference_percentile=95):
        """
        Apply white balance correction to the image or extracted profile
        
        Parameters:
        - image: Input image (2D grayscale or 3D RGB)
        - method: White balance method ('gray_world', 'white_patch', 'histogram_matching')
        - reference_percentile: Percentile for white patch method
        
        Returns:
        - White balanced image
        """
        # Check if image is RGB or grayscale
        if len(image.shape) == 3 and image.shape[2] == 3:
            # For RGB images
            if method == 'gray_world':
                # Gray World assumption - average color should be gray
                mean_r = np.mean(image[:,:,0])
                mean_g = np.mean(image[:,:,1])
                mean_b = np.mean(image[:,:,2])
                mean_gray = (mean_r + mean_g + mean_b) / 3
                
                image[:,:,0] = np.clip(image[:,:,0] * (mean_gray / mean_r), 0, 255)
                image[:,:,1] = np.clip(image[:,:,1] * (mean_gray / mean_g), 0, 255)
                image[:,:,2] = np.clip(image[:,:,2] * (mean_gray / mean_b), 0, 255)
                
            elif method == 'white_patch':
                # White Patch assumption - brightest pixels should be white
                for channel in range(3):
                    threshold = np.percentile(image[:,:,channel], reference_percentile)
                    max_val = np.max(image[:,:,channel])
                    if max_val > threshold:
                        scale = 255.0 / max_val
                        image[:,:,channel] = np.clip(image[:,:,channel] * scale, 0, 255)
                        
            elif method == 'histogram_matching':
                # Histogram matching to a reference distribution
                for channel in range(3):
                    # Apply CLAHE for each channel
                    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
                    image[:,:,channel] = clahe.apply(image[:,:,channel].astype(np.uint8))
                    
        else:
            # For grayscale images, apply contrast enhancement as white balance equivalent
            if method == 'gray_world':
                # Normalize intensity distribution
                mean_intensity = np.mean(image)
                max_intensity = np.max(image)
                if max_intensity > mean_intensity:
                    image = np.clip(image * (128 / mean_intensity), 0, 255)
                    
            elif method == 'white_patch':
                # Stretch histogram to full range
                p_low = np.percentile(image, 100 - reference_percentile)
                p_high = np.percentile(image, reference_percentile)
                image = exposure.rescale_intensity(image, in_range=(p_low, p_high))
                
            elif method == 'histogram_matching':
                # Apply CLAHE for grayscale
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
                image = clahe.apply(image.astype(np.uint8))
                
        return image.astype(np.uint8)
    
    def apply_white_balance_to_profile(self, profile_pixels, method='gray_world'):
        """
        Apply white balance specifically to extracted pixel intensities along a line
        
        Parameters:
        - profile_pixels: 1D array of pixel intensities along the line
        - method: White balance method
        
        Returns:
        - White balanced profile
        """
        # Create a 2D representation for processing
        profile_2d = profile_pixels.reshape(1, -1)
        
        if method == 'gray_world':
            # Normalize by mean intensity
            mean_intensity = np.mean(profile_pixels)
            if mean_intensity > 0:
                balanced_profile = profile_pixels * (128 / mean_intensity)
                balanced_profile = np.clip(balanced_profile, 0, 255)
                
        elif method == 'white_patch':
            # Scale based on maximum intensity
            max_intensity = np.max(profile_pixels)
            if max_intensity > 0:
                balanced_profile = profile_pixels * (255 / max_intensity)
                balanced_profile = np.clip(balanced_profile, 0, 255)
                
        elif method == 'histogram_matching':
            # Apply histogram equalization
            balanced_profile = exposure.equalize_hist(profile_pixels)
            balanced_profile = (balanced_profile * 255).astype(np.uint8)
            
        else:
            balanced_profile = profile_pixels
            
        return balanced_profile.astype(np.uint8)
    
    def load_and_preprocess(self, image_path):
        """Load and preprocess the microscope image with white balance"""
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        # Convert to RGB if needed
        if len(img.shape) == 3:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
            gray = img
        
        # Apply white balance if enabled
        if self.white_balance_params['enabled']:
            img_rgb_wb = self.apply_white_balance(
                img_rgb.copy(),
                method=self.white_balance_params['method'],
                reference_percentile=self.white_balance_params['reference_percentile']
            )
            gray_wb = cv2.cvtColor(img_rgb_wb, cv2.COLOR_RGB2GRAY)
        else:
            img_rgb_wb = img_rgb
            gray_wb = gray
        
        # Apply CLAHE for contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray_wb)
        
        # Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(enhanced, (5,5), 0)
        
        return blurred, gray_wb, img_rgb_wb
    
    def extract_intensity_profile(self, image, line_start=None, line_end=None):
        """
        Extract intensity profile along a line with white balance option
        """
        from skimage.draw import line
        rr, cc = line(line_start[1], line_start[0], line_end[1], line_end[0])
        
        rr = np.clip(rr, 0, image.shape[0]-1)
        cc = np.clip(cc, 0, image.shape[1]-1)
        
        profile = image[rr, cc]
        
        # Apply white balance to extracted profile if enabled
        if self.white_balance_params['enabled']:
            profile = self.apply_white_balance_to_profile(
                profile,
                method=self.white_balance_params['method']
            )
        
        distance = np.sqrt((rr - rr[0])**2 + (cc - cc[0])**2)
        
        return profile, distance, (line_start, line_end)
    
    def normalize_intensity(self, profile):
        """Normalize intensity profile to 0-1 range"""
        profile_norm = (profile - profile.min()) / (profile.max() - profile.min())
        return profile_norm
    
    def detect_layer_boundaries(self, profile, distance, smooth_window=5):
        """
        Detect layer boundaries using intensity changes
        """
        profile_smooth = np.convolve(profile, np.ones(smooth_window)/smooth_window, mode='same')
        gradient = np.gradient(profile_smooth)
        gradient_abs = np.abs(gradient)
        threshold = np.percentile(gradient_abs, 90)
        peaks, _ = signal.find_peaks(gradient_abs, height=threshold, distance=10)
        boundaries = distance[peaks]
        
        return boundaries, peaks, gradient
    
    def identify_layers(self, profile, boundaries, distance):
        """Identify graphene layers based on intensity levels"""
        layer_segments = []
        all_boundaries = np.concatenate([[0], boundaries, [distance[-1]]])
        
        for i in range(len(all_boundaries)-1):
            start_idx = np.searchsorted(distance, all_boundaries[i])
            end_idx = np.searchsorted(distance, all_boundaries[i+1])
            
            if end_idx > start_idx:
                segment_profile = profile[start_idx:end_idx]
                avg_intensity = np.mean(segment_profile)
                
                if avg_intensity > self.layer_thresholds['monolayer']:
                    layer_type = 'SiO₂'
                elif avg_intensity > self.layer_thresholds['bilayer']:
                    layer_type = 'monolayer'
                elif avg_intensity > self.layer_thresholds['trilayer']:
                    layer_type = 'bilayer'
                elif avg_intensity > self.layer_thresholds['multilayer']:
                    layer_type = 'trilayer'
                else:
                    layer_type = 'multilayer (>3)'
                
                segment_data = {
                    'start': all_boundaries[i],
                    'end': all_boundaries[i+1],
                    'thickness': all_boundaries[i+1] - all_boundaries[i],
                    'avg_intensity': avg_intensity,
                    'layer_type': layer_type
                }
                layer_segments.append(segment_data)
        
        return layer_segments
    
    def calculate_statistics(self, layer_segments):
        """Calculate layer statistics"""
        stats = {
            'total_layers': len([l for l in layer_segments if l['layer_type'] != 'SiO₂']),
            'layer_counts': {},
            'avg_thickness': {},
            'coverage_percentage': 0
        }
        
        for segment in layer_segments:
            layer_type = segment['layer_type']
            if layer_type not in stats['layer_counts']:
                stats['layer_counts'][layer_type] = 0
                stats['avg_thickness'][layer_type] = []
            
            stats['layer_counts'][layer_type] += 1
            stats['avg_thickness'][layer_type].append(segment['thickness'])
        
        for layer_type in stats['avg_thickness']:
            if stats['avg_thickness'][layer_type]:
                stats['avg_thickness'][layer_type] = np.mean(stats['avg_thickness'][layer_type])
        
        graphene_segments = [l for l in layer_segments if l['layer_type'] != 'SiO₂']
        if graphene_segments:
            total_graphene_length = sum(s['thickness'] for s in graphene_segments)
            total_length = sum(s['thickness'] for s in layer_segments)
            stats['coverage_percentage'] = (total_graphene_length / total_length) * 100
        
        return stats
    
    def create_gui(self):
        """Create the main GUI window"""
        self.root = tk.Tk()
        self.root.title("Graphene Layer Analyzer with White Balance")
        self.root.geometry("1200x800")
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Create main frames
        left_frame = ttk.Frame(self.root)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        right_frame = ttk.Frame(self.root)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Image display area
        self.image_frame = ttk.LabelFrame(left_frame, text="Image Display", padding=10)
        self.image_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.image_frame, bg='gray90')
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.image_label = ttk.Label(self.canvas)
        self.image_label.pack()
        
        # Control buttons frame
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Load Image", 
                  command=self.load_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Draw Line", 
                  command=self.start_draw_line).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Analyze", 
                  command=self.analyze).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="White Balance Settings", 
                  command=self.open_white_balance_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Save Results", 
                  command=self.save_results).pack(side=tk.LEFT, padx=5)
        
        # Results display area
        self.results_frame = ttk.LabelFrame(right_frame, text="Analysis Results", padding=10)
        self.results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.results_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Summary tab
        summary_tab = ttk.Frame(self.notebook)
        self.notebook.add(summary_tab, text="Summary")
        
        self.summary_text = tk.Text(summary_tab, wrap=tk.WORD, font=("Courier", 10))
        scrollbar = ttk.Scrollbar(summary_tab, command=self.summary_text.yview)
        self.summary_text.config(yscrollcommand=scrollbar.set)
        
        self.summary_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Details tab
        details_tab = ttk.Frame(self.notebook)
        self.notebook.add(details_tab, text="Layer Details")
        
        self.details_text = tk.Text(details_tab, wrap=tk.WORD, font=("Courier", 10))
        scrollbar2 = ttk.Scrollbar(details_tab, command=self.details_text.yview)
        self.details_text.config(yscrollcommand=scrollbar2.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar2.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind events
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        
        self.drawing_line = False
        self.line_start = None
        self.temp_line = None
        
        self.root.mainloop()
    
    def open_white_balance_settings(self):
        """Open white balance settings dialog"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("White Balance Settings")
        settings_window.geometry("400x300")
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Enable/Disable white balance
        enable_var = tk.BooleanVar(value=self.white_balance_params['enabled'])
        ttk.Checkbutton(settings_window, text="Enable White Balance", 
                       variable=enable_var).pack(pady=10)
        
        # Method selection
        ttk.Label(settings_window, text="White Balance Method:").pack()
        method_var = tk.StringVar(value=self.white_balance_params['method'])
        method_combo = ttk.Combobox(settings_window, textvariable=method_var,
                                   values=['gray_world', 'white_patch', 'histogram_matching'])
        method_combo.pack(pady=5)
        
        # Reference percentile (for white patch method)
        ttk.Label(settings_window, text="Reference Percentile (for white patch):").pack()
        percentile_var = tk.IntVar(value=self.white_balance_params['reference_percentile'])
        percentile_spin = ttk.Spinbox(settings_window, from_=50, to=100, 
                                     textvariable=percentile_var, width=10)
        percentile_spin.pack(pady=5)
        
        def apply_settings():
            self.white_balance_params['enabled'] = enable_var.get()
            self.white_balance_params['method'] = method_var.get()
            self.white_balance_params['reference_percentile'] = percentile_var.get()
            settings_window.destroy()
            self.status_var.set(f"White balance settings updated: {method_var.get()}")
        
        ttk.Button(settings_window, text="Apply", command=apply_settings).pack(pady=10)
    
    def load_image(self):
        """Open file dialog to load an image"""
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                self.status_var.set(f"Loading: {os.path.basename(file_path)}")
                self.root.update()
                
                # Load and display image with white balance
                self.current_image_path = file_path
                self.processed_img, self.original_img, self.rgb_img = self.load_and_preprocess(file_path)
                
                # Display image
                self.display_image(self.rgb_img)
                
                # Reset line
                self.line_coords = None
                self.analysis_results = None
                
                wb_status = "with white balance" if self.white_balance_params['enabled'] else "without white balance"
                self.status_var.set(f"Loaded: {os.path.basename(file_path)} ({wb_status})")
                
            except Exception as e:
                self.status_var.set(f"Error: {str(e)}")
    
    def display_image(self, image):
        """Display image on canvas"""
        # Convert to PIL Image
        if len(image.shape) == 2:
            pil_image = Image.fromarray(image)
        else:
            pil_image = Image.fromarray(image)
        
        # Resize to fit canvas
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width > 1 and canvas_height > 1:
            pil_image.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
        
        self.tk_image = ImageTk.PhotoImage(pil_image)
        self.image_label.config(image=self.tk_image)
        
        # Store original for drawing
        self.displayed_image = pil_image
    
    def start_draw_line(self):
        """Enable line drawing mode"""
        if self.current_image_path is None:
            self.status_var.set("Please load an image first")
            return
        
        self.drawing_line = True
        self.line_start = None
        self.status_var.set("Click and drag to draw analysis line")
    
    def on_canvas_click(self, event):
        """Handle canvas click for line drawing"""
        if self.drawing_line:
            self.line_start = (event.x, event.y)
    
    def on_canvas_drag(self, event):
        """Handle canvas drag for line drawing"""
        if self.drawing_line and self.line_start:
            # Remove previous temp line
            if self.temp_line:
                self.canvas.delete(self.temp_line)
            
            # Draw new temp line
            self.temp_line = self.canvas.create_line(
                self.line_start[0], self.line_start[1],
                event.x, event.y,
                fill='red', width=2, arrow=tk.LAST
            )
    
    def on_canvas_release(self, event):
        """Handle canvas release for line drawing"""
        if self.drawing_line and self.line_start:
            self.drawing_line = False
            
            # Calculate coordinates in original image space
            img_width = self.displayed_image.width
            img_height = self.displayed_image.height
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            # Scale coordinates
            scale_x = self.original_img.shape[1] / img_width
            scale_y = self.original_img.shape[0] / img_height
            
            orig_start_x = int(self.line_start[0] * scale_x)
            orig_start_y = int(self.line_start[1] * scale_y)
            orig_end_x = int(event.x * scale_x)
            orig_end_y = int(event.y * scale_y)
            
            self.line_coords = {
                'start': (orig_start_x, orig_start_y),
                'end': (orig_end_x, orig_end_y)
            }
            
            # Draw permanent line
            self.canvas.delete(self.temp_line)
            self.permanent_line = self.canvas.create_line(
                self.line_start[0], self.line_start[1],
                event.x, event.y,
                fill='red', width=2, arrow=tk.LAST
            )
            
            self.status_var.set(f"Line drawn: ({orig_start_x},{orig_start_y}) to ({orig_end_x},{orig_end_y})")
    
    def analyze(self):
        """Perform analysis on the selected line with white balance"""
        if self.current_image_path is None:
            self.status_var.set("Please load an image first")
            return
        
        if self.line_coords is None:
            self.status_var.set("Please draw an analysis line first")
            return
        
        try:
            self.status_var.set("Analyzing with white balance...")
            self.root.update()
            
            # Extract intensity profile with white balance applied
            profile, distance, line_coords = self.extract_intensity_profile(
                self.processed_img,
                self.line_coords['start'],
                self.line_coords['end']
            )
            
            # Normalize profile
            profile_norm = self.normalize_intensity(profile)
            
            # Detect boundaries
            boundaries, boundary_indices, gradient = self.detect_layer_boundaries(
                profile_norm, distance
            )
            
            # Identify layers
            layer_segments = self.identify_layers(profile_norm, boundaries, distance)
            
            # Calculate statistics
            stats = self.calculate_statistics(layer_segments)
            
            # Store results
            self.analysis_results = {
                'profile': profile_norm,
                'profile_raw': profile,
                'distance': distance,
                'boundaries': boundaries,
                'gradient': gradient,
                'layer_segments': layer_segments,
                'statistics': stats,
                'line_coords': (self.line_coords['start'], self.line_coords['end']),
                'white_balance_applied': self.white_balance_params['enabled'],
                'white_balance_method': self.white_balance_params['method']
            }
            
            # Update display
            self.update_results_display()
            
            # Create plot
            self.create_analysis_plot()
            
            self.status_var.set(f"Analysis complete (White Balance: {self.white_balance_params['method'] if self.white_balance_params['enabled'] else 'Disabled'})")
            
        except Exception as e:
            self.status_var.set(f"Analysis error: {str(e)}")
    
    def update_results_display(self):
        """Update the results display in the GUI"""
        if self.analysis_results is None:
            return
        
        # Clear previous text
        self.summary_text.delete(1.0, tk.END)
        self.details_text.delete(1.0, tk.END)
        
        stats = self.analysis_results['statistics']
        layer_segments = self.analysis_results['layer_segments']
        
        # Update summary tab
        summary = "="*50 + "\n"
        summary += "GRAPHENE LAYER ANALYSIS SUMMARY\n"
        summary += "="*50 + "\n\n"
        
        # Add white balance information
        if self.analysis_results['white_balance_applied']:
            summary += f"White Balance Applied: YES\n"
            summary += f"White Balance Method: {self.analysis_results['white_balance_method']}\n\n"
        else:
            summary += "White Balance Applied: NO\n\n"
        
        summary += f"Total graphene layers detected: {stats['total_layers']}\n"
        summary += f"Graphene coverage: {stats['coverage_percentage']:.1f}%\n"
        summary += f"Total segments analyzed: {len(layer_segments)}\n\n"
        
        summary += "Layer Distribution:\n"
        summary += "-" * 30 + "\n"
        for layer_type, count in stats['layer_counts'].items():
            avg_thick = stats['avg_thickness'].get(layer_type, 0)
            summary += f"{layer_type:15s}: {count:3d} segments"
            if avg_thick > 0:
                summary += f" (avg: {avg_thick:.1f} pixels)"
            summary += "\n"
        
        self.summary_text.insert(1.0, summary)
        
        # Update details tab
        details = "="*50 + "\n"
        details += "DETAILED LAYER INFORMATION\n"
        details += "="*50 + "\n\n"
        
        for i, segment in enumerate(layer_segments, 1):
            details += f"Segment {i}:\n"
            details += f"  Position: {segment['start']:.1f} - {segment['end']:.1f} pixels\n"
            details += f"  Thickness: {segment['thickness']:.1f} pixels\n"
            details += f"  Avg Intensity: {segment['avg_intensity']:.3f}\n"
            details += f"  Layer Type: {segment['layer_type']}\n"
            details += "-" * 30 + "\n"
        
        self.details_text.insert(1.0, details)
    
    def create_analysis_plot(self):
        """Create and display analysis plot in a new window"""
        if self.analysis_results is None:
            return
        
        fig = plt.figure(figsize=(14, 8))
        
        # Plot 1: Intensity profile with white balance info
        ax1 = plt.subplot(2, 2, 1)
        distance = self.analysis_results['distance']
        profile = self.analysis_results['profile']
        profile_raw = self.analysis_results.get('profile_raw', profile)
        boundaries = self.analysis_results['boundaries']
        gradient = self.analysis_results['gradient']
        layer_segments = self.analysis_results['layer_segments']
        
        ax1.plot(distance, profile, 'b-', linewidth=2, label='Intensity Profile (WB Applied)')
        ax1.plot(distance, profile_raw/255, 'r--', linewidth=1, alpha=0.5, label='Raw Profile')
        ax1.set_xlabel('Distance (pixels)')
        ax1.set_ylabel('Normalized Intensity')
        
        # Add white balance info to title
        if self.analysis_results['white_balance_applied']:
            title = f'Intensity Profile with Layer Boundaries\n(White Balance: {self.analysis_results["white_balance_method"]})'
        else:
            title = 'Intensity Profile with Layer Boundaries\n(No White Balance)'
        ax1.set_title(title)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Add boundaries
        y_min, y_max = ax1.get_ylim()
        for boundary in boundaries:
            ax1.axvline(x=boundary, color='r', linestyle='--', alpha=0.7)
        
        # Color code layer segments
        colors = {'SiO₂': 'gray', 'monolayer': 'green', 'bilayer': 'blue', 
                 'trilayer': 'orange', 'multilayer (>3)': 'red'}
        
        for segment in layer_segments:
            color = colors.get(segment['layer_type'], 'black')
            ax1.fill_betweenx([y_min, y_max], segment['start'], segment['end'],
                             color=color, alpha=0.2)
        
        # Plot gradient
        ax1_twin = ax1.twinx()
        ax1_twin.plot(distance, gradient, 'g-', alpha=0.5, label='Gradient')
        ax1_twin.set_ylabel('Gradient', color='g')
        ax1_twin.tick_params(axis='y', labelcolor='g')
        
        # Plot 2: Layer distribution
        ax2 = plt.subplot(2, 2, 2)
        stats = self.analysis_results['statistics']
        
        layer_types = []
        layer_counts = []
        layer_colors = []
        for layer_type, count in stats['layer_counts'].items():
            layer_types.append(layer_type)
            layer_counts.append(count)
            layer_colors.append(colors.get(layer_type, 'blue'))
        
        if layer_counts:
            bars = ax2.bar(layer_types, layer_counts, color=layer_colors)
            ax2.set_xlabel('Layer Type')
            ax2.set_ylabel('Count')
            ax2.set_title('Layer Distribution')
            ax2.tick_params(axis='x', rotation=45)
            
            for bar, count in zip(bars, layer_counts):
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{count}', ha='center', va='bottom')
        
        # Plot 3: Original image with line
        ax3 = plt.subplot(2, 2, 3)
        ax3.imshow(self.rgb_img if hasattr(self, 'rgb_img') else self.original_img)
        line_start, line_end = self.analysis_results['line_coords']
        ax3.plot([line_start[0], line_end[0]], [line_start[1], line_end[1]], 
                'r-', linewidth=2)
        ax3.scatter([line_start[0], line_end[0]], [line_start[1], line_end[1]], 
                   c='yellow', s=50, zorder=5)
        ax3.set_title('Original Image with Analysis Line')
        ax3.axis('off')
        
        # Plot 4: Statistics table
        ax4 = plt.subplot(2, 2, 4)
        ax4.axis('off')
        
        stats_text = "Statistics Summary:\n\n"
        if self.analysis_results['white_balance_applied']:
            stats_text += f"White Balance: {self.analysis_results['white_balance_method']}\n\n"
        stats_text += f"Total Segments: {len(layer_segments)}\n"
        stats_text += f"Graphene Layers: {stats['total_layers']}\n"
        stats_text += f"Coverage: {stats['coverage_percentage']:.1f}%\n\n"
        
        for layer_type in sorted(stats['layer_counts'].keys()):
            count = stats['layer_counts'][layer_type]
            avg_thick = stats['avg_thickness'].get(layer_type, 0)
            stats_text += f"{layer_type}:\n"
            stats_text += f"  Count: {count}\n"
            stats_text += f"  Avg Thickness: {avg_thick:.1f} px\n\n"
        
        ax4.text(0.05, 0.95, stats_text, fontsize=10, 
                verticalalignment='top', fontfamily='monospace',
                transform=ax4.transAxes)
        
        plt.tight_layout()
        plt.show()
    
    def save_results(self):
        """Save analysis results to file with white balance information"""
        if self.analysis_results is None:
            self.status_var.set("No analysis results to save")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Results",
            defaultextension=".txt",
            filetypes=[
                ("Text files", "*.txt"),
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    f.write("="*60 + "\n")
                    f.write("GRAPHENE LAYER ANALYSIS REPORT\n")
                    f.write("="*60 + "\n\n")
                    f.write(f"Image: {self.current_image_path}\n")
                    f.write(f"Analysis Time: {datetime.now()}\n\n")
                    
                    f.write("WHITE BALANCE SETTINGS:\n")
                    f.write("-"*40 + "\n")
                    f.write(f"White Balance Applied: {self.analysis_results['white_balance_applied']}\n")
                    if self.analysis_results['white_balance_applied']:
                        f.write(f"White Balance Method: {self.analysis_results['white_balance_method']}\n")
                    f.write(f"Current Settings: Enabled={self.white_balance_params['enabled']}, Method={self.white_balance_params['method']}\n\n")
                    
                    f.write("ANALYSIS PARAMETERS:\n")
                    f.write("-"*40 + "\n")
                    for layer_type, threshold in self.layer_thresholds.items():
                        f.write(f"{layer_type}: {threshold}\n")
                    
                    f.write("\nLINE COORDINATES:\n")
                    f.write("-"*40 + "\n")
                    line_start, line_end = self.analysis_results['line_coords']
                    f.write(f"Start: {line_start}\n")
                    f.write(f"End: {line_end}\n")
                    f.write(f"Length: {np.sqrt((line_end[0]-line_start[0])**2 + (line_end[1]-line_start[1])**2):.1f} pixels\n")
                    
                    f.write("\nLAYER SEGMENTS:\n")
                    f.write("-"*40 + "\n")
                    for i, segment in enumerate(self.analysis_results['layer_segments'], 1):
                        f.write(f"\nSegment {i}:\n")
                        f.write(f"  Position: {segment['start']:.1f} - {segment['end']:.1f}\n")
                        f.write(f"  Thickness: {segment['thickness']:.1f} pixels\n")
                        f.write(f"  Avg Intensity: {segment['avg_intensity']:.3f}\n")
                        f.write(f"  Layer Type: {segment['layer_type']}\n")
                    
                    f.write("\nSTATISTICS:\n")
                    f.write("-"*40 + "\n")
                    stats = self.analysis_results['statistics']
                    f.write(f"Total graphene layers: {stats['total_layers']}\n")
                    f.write(f"Graphene coverage: {stats['coverage_percentage']:.1f}%\n")
                    f.write(f"Total segments: {len(self.analysis_results['layer_segments'])}\n\n")
                    
                    f.write("Layer Distribution:\n")
                    for layer_type, count in stats['layer_counts'].items():
                        avg_thick = stats['avg_thickness'].get(layer_type, 0)
                        f.write(f"  {layer_type}: {count} segments")
                        if avg_thick > 0:
                            f.write(f" (avg thickness: {avg_thick:.1f} pixels)")
                        f.write("\n")
                
                self.status_var.set(f"Results saved to {os.path.basename(file_path)}")
                
            except Exception as e:
                self.status_var.set(f"Save error: {str(e)}")


def main():
    """Launch the GUI application"""
    app = GrapheneLayerAnalyzerGUI()
    app.create_gui()


if __name__ == "__main__":
    main()