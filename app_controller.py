"""
Main application controller
"""
from file_manager import FileManager
from point_selector import PointSelector
from analyzer import GrapheneAnalyzer
from classifier import ThicknessClassifier
from plotter import ResultPlotter

class AppController:
    def __init__(self):
        self.analyzer = GrapheneAnalyzer()
        self.point_selector = PointSelector()
    
    def run_analysis(self):
        """Main analysis workflow"""
        print("=== Graphene Flake Analyzer ===\n")
        
        # Select image
        image_path = FileManager.select_image_file()
        if not image_path:
            print("No image selected")
            return
        
        # Load image
        image = FileManager.load_image(image_path)
        if image is None:
            print("Error: Could not load image")
            return
        
        # Select points
        print("\nSelect points on the image:")
        print("1. Click on flake near edge")
        print("2. Click on substrate near edge")
        print("3. Close window when done\n")
        
        points = self.point_selector.select_points(image)
        
        if len(points) != 2:
            print("Error: Need exactly 2 points")
            return
        
        # Analyze intensity
        print("\nAnalyzing intensity profile...")
        intensity_profile = self.analyzer.analyze_intensity_profile(image, points)
        
        if not intensity_profile:
            print("Error: Could not analyze profile")
            return
        
        # Calculate statistics
        stats = ThicknessClassifier.calculate_statistics(intensity_profile)
        
        # Plot results
        print("\nGenerating results...")
        ResultPlotter.print_results(stats)
        ResultPlotter.plot_results(image, points, intensity_profile, stats)
        
        print("\nAnalysis complete!")