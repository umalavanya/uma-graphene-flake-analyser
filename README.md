# GRAPHENE INTENSITY ANALYZER - COMPLETE DOCUMENTATION

================================================================================
TABLE OF CONTENTS
================================================================================

1. PROJECT OVERVIEW
2. SYSTEM REQUIREMENTS
3. INSTALLATION GUIDE
4. FILE STRUCTURE
5. QUICK START GUIDE
6. DETAILED MODULE DESCRIPTIONS
7. WHITE BALANCE GUIDE
8. ANALYSIS WORKFLOW
9. INTERPRETING RESULTS
10. TROUBLESHOOTING
11. ADVANCED CONFIGURATION
12. COMMAND LINE USAGE
13. PERFORMANCE OPTIMIZATION
14. CONTRIBUTING GUIDELINES
15. LICENSE
16. CITATION
17. SUPPORT
18. VERSION HISTORY
19. QUICK REFERENCE CARD
20. EXAMPLE SESSION

================================================================================
1. PROJECT OVERVIEW
================================================================================

The Graphene Intensity Analyzer is a comprehensive Python-based GUI application 
for analyzing graphene layer thickness and distribution from microscope images 
using intensity profiling with advanced white balance correction.

KEY FEATURES:
- Automatic detection and classification of graphene layers (monolayer, bilayer, 
  trilayer, multilayer)
- Three white balance correction methods for intensity normalization
- Interactive GUI for image loading and line selection
- Real-time visualization with Matplotlib
- Comprehensive reporting and data export
- Layer thickness measurement and coverage analysis

TYPICAL APPLICATIONS:
- Quality control in graphene production
- Research and development in 2D materials
- Educational demonstrations
- Automated layer counting in microscopy images

================================================================================
2. SYSTEM REQUIREMENTS
================================================================================

HARDWARE REQUIREMENTS:
- RAM: 4GB minimum (8GB recommended)
- Storage: 500MB for application + space for images
- Display: 1280x720 minimum resolution
- CPU: Any modern processor (2+ cores recommended)

SOFTWARE REQUIREMENTS:
- Operating System: 
  * Windows 10/11
  * macOS 10.15 or later
  * Linux (Ubuntu 18.04+, CentOS 7+)
- Python Version: 3.7 or higher
- pip package manager

IMAGE REQUIREMENTS:
- Supported formats: JPG, JPEG, PNG, BMP, TIFF, TIF
- Recommended resolution: 800x600 to 4000x3000 pixels
- Color mode: Grayscale or RGB
- File size: < 100MB for optimal performance

================================================================================
3. INSTALLATION GUIDE
================================================================================

STEP 1: INSTALL PYTHON
-----------------------
If Python is not installed on your system:

Windows:
- Download Python 3.7+ from python.org
- Run installer and check "Add Python to PATH"
- Click "Install Now"

macOS:
- Install Homebrew: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
- Run: brew install python@3.9

Linux (Ubuntu/Debian):
- sudo apt update
- sudo apt install python3 python3-pip python3-venv

STEP 2: CREATE PROJECT DIRECTORY
---------------------------------
Open terminal/command prompt and run:

mkdir graphene_analyzer
cd graphene_analyzer

STEP 3: CREATE VIRTUAL ENVIRONMENT (RECOMMENDED)
-------------------------------------------------
Windows:
python -m venv venv
venv\Scripts\activate

macOS/Linux:
python3 -m venv venv
source venv/bin/activate

STEP 4: INSTALL REQUIRED PACKAGES
----------------------------------
Create a file named "requirements.txt" with the following content:

numpy>=1.19.0
matplotlib>=3.3.0
scipy>=1.5.0
opencv-python>=4.5.0
scikit-image>=0.18.0
Pillow>=8.0.0

Then install:

pip install -r requirements.txt

STEP 5: VERIFY INSTALLATION
---------------------------
Run Python and test imports:

python -c "import numpy, matplotlib, scipy, cv2, skimage, PIL; print('All packages installed successfully!')"

STEP 6: DOWNLOAD THE SOURCE CODE
---------------------------------
Save all the Python files (main.py, graphene_intensity_analyser.py, etc.) in the 
project directory.

STEP 7: RUN THE APPLICATION
---------------------------
python main.py

OR if using consolidated version:
python graphene_intensity_analyser.py

================================================================================
4. FILE STRUCTURE
================================================================================

graphene-intensity-analyzer/
│
├── main.py                      # Main entry point for the application
├── main_gui.py                  # Main GUI application window
├── graphene_intensity_analyser.py  # Core analysis class with all functionality
├── app_controller.py            # Application controller and state management
├── classifier.py                # Layer classification algorithms
├── point_selector.py            # Interactive point/line selection on canvas
├── plotter.py                   # Visualization and plotting functions
├── file_manager.py              # File I/O operations (load/save)
├── analyzer.py                  # Core analysis algorithms
├── config.py                    # Configuration parameters and settings
│
├── requirements.txt             # Python package dependencies
├── README.md                    # This complete documentation file
│
├── examples/                    # Example images and results
│   ├── sample_images/           # Sample microscope images
│   │   ├── monolayer_sample.jpg
│   │   ├── bilayer_sample.jpg
│   │   └── multilayer_sample.jpg
│   └── sample_outputs/          # Example analysis outputs
│       ├── sample_report.txt
│       └── sample_plot.png
│
├── docs/                        # Additional documentation
│   ├── user_guide.md            # Detailed user manual
│   ├── api_reference.md         # API documentation
│   ├── white_balance_guide.md   # White balance technical details
│   └── algorithms.md            # Algorithm explanations
│
├── tests/                       # Unit tests
│   ├── test_analyzer.py         # Tests for analyzer module
│   ├── test_classifier.py       # Tests for classifier module
│   ├── test_white_balance.py    # Tests for white balance functions
│   └── test_file_manager.py     # Tests for file operations
│
├── logs/                        # Application logs (created automatically)
│   └── analyzer.log
│
└── output/                      # Saved results (created automatically)
    ├── reports/
    └── plots/

================================================================================
5. QUICK START GUIDE
================================================================================

STEP 1: LAUNCH THE APPLICATION
------------------------------
python main.py

The GUI window will open with the following sections:
- Left panel: Image display area
- Right panel: Results display with tabs
- Bottom: Status bar
- Top: Control buttons

STEP 2: LOAD AN IMAGE
---------------------
1. Click the "Load Image" button
2. Navigate to your microscope image file
3. Select the file and click "Open"
4. The image will appear in the left panel
5. Status bar shows: "Loaded: [filename]"

STEP 3: DRAW ANALYSIS LINE
--------------------------
1. Click the "Draw Line" button
2. Click and hold left mouse button on the image
3. Drag to draw a line across graphene layers
4. Release mouse button to finalize the line
5. A red line with arrow will appear on the image
6. Status bar shows line coordinates

TIP: Draw the line perpendicular to layer boundaries for best results.

STEP 4: CONFIGURE WHITE BALANCE (OPTIONAL)
-------------------------------------------
1. Click "White Balance Settings" button
2. Check "Enable White Balance" if needed
3. Select method: gray_world, white_patch, or histogram_matching
4. Adjust reference percentile (for white patch method)
5. Click "Apply"

STEP 5: PERFORM ANALYSIS
------------------------
1. Click the "Analyze" button
2. Wait for processing (typically 1-5 seconds)
3. Results appear in the right panel tabs
4. A new window opens with analysis plots

STEP 6: REVIEW RESULTS
----------------------
Summary Tab shows:
- Total graphene layers detected
- Coverage percentage
- Layer distribution counts
- Average thickness per layer type

Details Tab shows:
- Each segment's position and thickness
- Average intensity values
- Layer type classification

Analysis Plot shows:
- Intensity profile with colored layer regions
- Layer distribution bar chart
- Original image with analysis line
- Statistics summary table

STEP 7: SAVE RESULTS
--------------------
1. Click "Save Results" button
2. Choose save location and file name
3. Select file type (.txt or .csv)
4. Click "Save"
5. Status bar confirms save location

================================================================================
6. DETAILED MODULE DESCRIPTIONS
================================================================================

main.py
-------
Purpose: Application entry point
Functions:
- Initializes the GUI application
- Handles command-line arguments
- Sets up logging
- Launches the main window

Key code:
```python
def main():
    app = GrapheneLayerAnalyzerGUI()
    app.create_gui()

if __name__ == "__main__":
    main()