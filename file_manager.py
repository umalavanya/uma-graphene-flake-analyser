"""
File management functions
"""
import tkinter as tk
from tkinter import filedialog
import cv2
import os

class FileManager:
    @staticmethod
    def select_image_file():
        """Open file dialog to select an image"""
        root = tk.Tk()
        root.withdraw()
        file_path = filedialog.askopenfilename(
            title="Select flake image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        return file_path
    
    @staticmethod
    def load_image(file_path):
        """Load image from file"""
        print(f"Loading image: {os.path.basename(file_path)}")
        image = cv2.imread(file_path)
        return image