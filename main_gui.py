"""
Modern GUI Application for Graphene Flake Analyzer
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os

class MainGUI:
    def __init__(self, app_controller):
        self.app_controller = app_controller
        self.root = tk.Tk()
        self.root.configure(bg='#2c3e50')
        self.white_balance_enabled = False
        self.white_balance_method = tk.StringVar(value="gray_world")
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the modern GUI window"""
        self.root.title("Graphene Flake Analyzer v1.0")
        self.root.geometry("500x750")  # Increased height for white balance button
        self.root.resizable(False, False)
        
        # Set icon (if available)
        try:
            self.root.iconbitmap(default='icon.ico')
        except:
            pass
        
        # Create a main container with padding
        main_container = tk.Frame(self.root, bg='#2c3e50')
        main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # Header with gradient effect simulation
        header_frame = tk.Frame(main_container, bg='#34495e', height=120)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, 
                               text="Graphene Flake Analyzer",
                               font=("Segoe UI", 24, "bold"),
                               bg='#34495e',
                               fg='#ecf0f1')
        title_label.pack(expand=True)
        
        subtitle_label = tk.Label(header_frame,
                                 text="Advanced Thickness Analysis for 2D Materials",
                                 font=("Segoe UI", 11),
                                 bg='#34495e',
                                 fg='#bdc3c7')
        subtitle_label.pack(expand=True)
        
        # Developer credit section
        developer_frame = tk.Frame(header_frame, bg='#34495e')
        developer_frame.pack(expand=True, pady=(5, 0))
        
        developer_label = tk.Label(developer_frame,
                                  text="Developed by Uma Lavanya @2026",
                                  font=("Segoe UI", 9, "italic"),
                                  bg='#34495e',
                                  fg='#95a5a6')
        developer_label.pack()
        
        # Feature cards frame
        features_frame = tk.LabelFrame(main_container,
                                      text=" Analysis Features ",
                                      font=("Segoe UI", 12, "bold"),
                                      bg='#34495e',
                                      fg='#ecf0f1',
                                      relief=tk.GROOVE,
                                      borderwidth=2)
        features_frame.pack(fill=tk.X, pady=20, padx=5)
        
        # Features list
        features = [
            "✓ Monolayer/Bilayer/Trilayer Detection",
            "✓ Automatic Flake Identification",
            "✓ Thickness Measurement",
            "✓ Image Processing with White Balance",
            "✓ Results Export"
        ]
        
        for feature in features:
            feature_label = tk.Label(features_frame,
                                    text=feature,
                                    font=("Segoe UI", 10),
                                    bg='#34495e',
                                    fg='#bdc3c7',
                                    anchor='w')
            feature_label.pack(fill=tk.X, padx=20, pady=5)
        
        # White Balance Control Panel
        wb_frame = tk.LabelFrame(main_container,
                                text=" White Balance Control ",
                                font=("Segoe UI", 11, "bold"),
                                bg='#34495e',
                                fg='#ecf0f1',
                                relief=tk.GROOVE,
                                borderwidth=2)
        wb_frame.pack(fill=tk.X, pady=10, padx=5)
        
        # White Balance Enable/Disable
        wb_enable_frame = tk.Frame(wb_frame, bg='#34495e')
        wb_enable_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.wb_enabled_var = tk.BooleanVar(value=False)
        wb_toggle = tk.Checkbutton(wb_enable_frame,
                                  text="Enable White Balance Correction",
                                  variable=self.wb_enabled_var,
                                  command=self.toggle_white_balance,
                                  font=("Segoe UI", 10, "bold"),
                                  bg='#34495e',
                                  fg='#ecf0f1',
                                  selectcolor='#34495e',
                                  activebackground='#34495e',
                                  activeforeground='#ecf0f1')
        wb_toggle.pack(side=tk.LEFT)
        
        # White Balance Method Selection
        wb_method_frame = tk.Frame(wb_frame, bg='#34495e')
        wb_method_frame.pack(fill=tk.X, padx=15, pady=5)
        
        tk.Label(wb_method_frame,
                text="Method:",
                font=("Segoe UI", 10),
                bg='#34495e',
                fg='#bdc3c7').pack(side=tk.LEFT, padx=(0, 10))
        
        wb_methods = [("Gray World", "gray_world"),
                     ("White Patch", "white_patch"),
                     ("Histogram Matching", "histogram_matching")]
        
        for text, value in wb_methods:
            tk.Radiobutton(wb_method_frame,
                          text=text,
                          value=value,
                          variable=self.white_balance_method,
                          font=("Segoe UI", 9),
                          bg='#34495e',
                          fg='#ecf0f1',
                          selectcolor='#34495e',
                          activebackground='#34495e',
                          command=self.update_white_balance_method).pack(side=tk.LEFT, padx=5)
        
        # White Balance Parameters Frame
        wb_params_frame = tk.Frame(wb_frame, bg='#34495e')
        wb_params_frame.pack(fill=tk.X, padx=15, pady=10)
        
        # Reference Percentile (for White Patch method)
        tk.Label(wb_params_frame,
                text="Reference Percentile:",
                font=("Segoe UI", 9),
                bg='#34495e',
                fg='#bdc3c7').pack(side=tk.LEFT, padx=(0, 10))
        
        self.percentile_var = tk.IntVar(value=95)
        percentile_scale = tk.Scale(wb_params_frame,
                                   from_=50, to=100,
                                   orient=tk.HORIZONTAL,
                                   variable=self.percentile_var,
                                   length=150,
                                   bg='#34495e',
                                   fg='#ecf0f1',
                                   highlightbackground='#34495e',
                                   state='disabled')
        percentile_scale.pack(side=tk.LEFT)
        
        self.percentile_label = tk.Label(wb_params_frame,
                                        text="95%",
                                        font=("Segoe UI", 9),
                                        bg='#34495e',
                                        fg='#ecf0f1')
        self.percentile_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Update percentile label when scale changes
        def update_percentile_label(*args):
            self.percentile_label.config(text=f"{self.percentile_var.get()}%")
        
        self.percentile_var.trace('w', update_percentile_label)
        
        # White Balance Info Label
        self.wb_info_label = tk.Label(wb_frame,
                                     text="⚙ White Balance: Disabled",
                                     font=("Segoe UI", 9, "italic"),
                                     bg='#34495e',
                                     fg='#f39c12')
        self.wb_info_label.pack(pady=(5, 10))
        
        # Main action button (larger and prominent)
        button_frame = tk.Frame(main_container, bg='#2c3e50')
        button_frame.pack(fill=tk.X, pady=(10, 10))
        
        analyze_button = tk.Button(button_frame,
                                  text="📷 ANALYZE IMAGE",
                                  command=self.start_analysis,
                                  font=("Segoe UI", 12, "bold"),
                                  width=25,
                                  height=2,
                                  bg='#3498db',
                                  fg='white',
                                  activebackground='#2980b9',
                                  activeforeground='white',
                                  relief=tk.RAISED,
                                  borderwidth=3,
                                  cursor='hand2')
        analyze_button.pack(pady=10)
        analyze_button.bind("<Enter>", lambda e: analyze_button.config(bg='#2980b9'))
        analyze_button.bind("<Leave>", lambda e: analyze_button.config(bg='#3498db'))
        
        # Secondary buttons frame (for Settings, White Balance Settings, and Exit)
        secondary_buttons_frame = tk.Frame(main_container, bg='#2c3e50')
        secondary_buttons_frame.pack(fill=tk.X, pady=(10, 20))
        
        # Create a grid layout for secondary buttons (3 columns)
        secondary_buttons_frame.columnconfigure(0, weight=1)
        secondary_buttons_frame.columnconfigure(1, weight=1)
        secondary_buttons_frame.columnconfigure(2, weight=1)
        
        # Advanced White Balance Settings button
        wb_settings_button = tk.Button(secondary_buttons_frame,
                                      text="🎨 WB ADVANCED",
                                      command=self.open_advanced_wb_settings,
                                      font=("Segoe UI", 9, "bold"),
                                      width=14,
                                      height=1,
                                      bg='#9b59b6',
                                      fg='white',
                                      activebackground='#8e44ad',
                                      activeforeground='white',
                                      relief=tk.RAISED,
                                      borderwidth=2,
                                      cursor='hand2')
        wb_settings_button.grid(row=0, column=0, padx=3, pady=5, sticky='ew')
        wb_settings_button.bind("<Enter>", lambda e: wb_settings_button.config(bg='#8e44ad'))
        wb_settings_button.bind("<Leave>", lambda e: wb_settings_button.config(bg='#9b59b6'))
        
        # Settings button
        settings_button = tk.Button(secondary_buttons_frame,
                                   text="⚙ SETTINGS",
                                   command=self.open_settings,
                                   font=("Segoe UI", 9, "bold"),
                                   width=14,
                                   height=1,
                                   bg='#95a5a6',
                                   fg='white',
                                   activebackground='#7f8c8d',
                                   activeforeground='white',
                                   relief=tk.RAISED,
                                   borderwidth=2,
                                   cursor='hand2')
        settings_button.grid(row=0, column=1, padx=3, pady=5, sticky='ew')
        settings_button.bind("<Enter>", lambda e: settings_button.config(bg='#7f8c8d'))
        settings_button.bind("<Leave>", lambda e: settings_button.config(bg='#95a5a6'))
        
        # Exit button
        exit_button = tk.Button(secondary_buttons_frame,
                               text="❌ EXIT",
                               command=self.exit_application,
                               font=("Segoe UI", 9, "bold"),
                               width=14,
                               height=1,
                               bg='#e74c3c',
                               fg='white',
                               activebackground='#c0392b',
                               activeforeground='white',
                               relief=tk.RAISED,
                               borderwidth=2,
                               cursor='hand2')
        exit_button.grid(row=0, column=2, padx=3, pady=5, sticky='ew')
        exit_button.bind("<Enter>", lambda e: exit_button.config(bg='#c0392b'))
        exit_button.bind("<Leave>", lambda e: exit_button.config(bg='#e74c3c'))
        
        # Quick White Balance Toggle Button (prominent)
        quick_wb_frame = tk.Frame(main_container, bg='#2c3e50')
        quick_wb_frame.pack(fill=tk.X, pady=5)
        
        self.quick_wb_button = tk.Button(quick_wb_frame,
                                        text="🔆 WHITE BALANCE: OFF",
                                        command=self.toggle_quick_white_balance,
                                        font=("Segoe UI", 10, "bold"),
                                        width=28,
                                        height=1,
                                        bg='#555555',
                                        fg='white',
                                        activebackground='#444444',
                                        activeforeground='white',
                                        relief=tk.RAISED,
                                        borderwidth=2,
                                        cursor='hand2')
        self.quick_wb_button.pack()
        
        # Status bar
        status_frame = tk.Frame(main_container, bg='#34495e', height=40)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame,
                                    text="Ready to analyze",
                                    font=("Segoe UI", 9),
                                    bg='#34495e',
                                    fg='#bdc3c7')
        self.status_label.pack(side=tk.LEFT, padx=15)
        
        version_label = tk.Label(status_frame,
                                text="v1.0",
                                font=("Segoe UI", 9),
                                bg='#34495e',
                                fg='#95a5a6')
        version_label.pack(side=tk.RIGHT, padx=15)
        
        # Add keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.start_analysis())
        self.root.bind('<Control-w>', lambda e: self.toggle_quick_white_balance())
        self.root.bind('<Escape>', lambda e: self.exit_application())
        
    def toggle_white_balance(self):
        """Toggle white balance on/off"""
        if self.wb_enabled_var.get():
            self.wb_info_label.config(text="✓ White Balance: Enabled", fg='#2ecc71')
            self.update_status(f"White balance enabled (Method: {self.white_balance_method.get()})")
            # Enable percentile scale for white patch method
            if self.white_balance_method.get() == "white_patch":
                self.percentile_var.trace('w', lambda *args: None)
        else:
            self.wb_info_label.config(text="⚙ White Balance: Disabled", fg='#e74c3c')
            self.update_status("White balance disabled")
    
    def update_white_balance_method(self):
        """Update white balance method"""
        method = self.white_balance_method.get()
        # Enable/disable percentile control based on method
        if method == "white_patch":
            # Enable percentile control
            for child in self.wb_info_label.master.winfo_children():
                if isinstance(child, tk.Frame):
                    for subchild in child.winfo_children():
                        if isinstance(subchild, tk.Scale):
                            subchild.config(state='normal')
        else:
            # Disable percentile control
            for child in self.wb_info_label.master.winfo_children():
                if isinstance(child, tk.Frame):
                    for subchild in child.winfo_children():
                        if isinstance(subchild, tk.Scale):
                            subchild.config(state='disabled')
        
        if self.wb_enabled_var.get():
            self.update_status(f"White balance method changed to: {method}")
            self.wb_info_label.config(text=f"✓ White Balance: {method}", fg='#2ecc71')
    
    def toggle_quick_white_balance(self):
        """Quick toggle white balance from the prominent button"""
        current_state = self.wb_enabled_var.get()
        self.wb_enabled_var.set(not current_state)
        self.toggle_white_balance()
        
        # Update quick button appearance
        if self.wb_enabled_var.get():
            self.quick_wb_button.config(text="🔆 WHITE BALANCE: ON", bg='#27ae60')
        else:
            self.quick_wb_button.config(text="🔆 WHITE BALANCE: OFF", bg='#555555')
    
    def open_advanced_wb_settings(self):
        """Open advanced white balance settings window"""
        self.update_status("Opening advanced white balance settings...")
        
        adv_wb_window = tk.Toplevel(self.root)
        adv_wb_window.title("Advanced White Balance Settings")
        adv_wb_window.geometry("500x400")
        adv_wb_window.configure(bg='#34495e')
        adv_wb_window.resizable(False, False)
        
        # Center the window
        adv_wb_window.transient(self.root)
        adv_wb_window.grab_set()
        
        # Title
        tk.Label(adv_wb_window,
                text="Advanced White Balance Configuration",
                font=("Segoe UI", 14, "bold"),
                bg='#34495e',
                fg='#ecf0f1').pack(pady=20)
        
        # Settings notebook (tabbed interface)
        notebook = ttk.Notebook(adv_wb_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Tab 1: Method Settings
        method_tab = tk.Frame(notebook, bg='#2c3e50')
        notebook.add(method_tab, text="Method Settings")
        
        tk.Label(method_tab,
                text="White Balance Algorithm",
                font=("Segoe UI", 12, "bold"),
                bg='#2c3e50',
                fg='#ecf0f1').pack(pady=10)
        
        # Method descriptions
        methods_desc = {
            "gray_world": "Gray World - Assumes average color is gray",
            "white_patch": "White Patch - Uses brightest pixels as reference",
            "histogram_matching": "Histogram Matching - CLAHE contrast enhancement"
        }
        
        for method, desc in methods_desc.items():
            frame = tk.Frame(method_tab, bg='#2c3e50')
            frame.pack(fill=tk.X, padx=20, pady=5)
            
            tk.Label(frame,
                    text=f"• {method.replace('_', ' ').title()}:",
                    font=("Segoe UI", 10, "bold"),
                    bg='#2c3e50',
                    fg='#3498db').pack(anchor='w')
            
            tk.Label(frame,
                    text=desc,
                    font=("Segoe UI", 9),
                    bg='#2c3e50',
                    fg='#bdc3c7').pack(anchor='w', padx=20)
        
        # Tab 2: Parameters
        params_tab = tk.Frame(notebook, bg='#2c3e50')
        notebook.add(params_tab, text="Parameters")
        
        # Clip limit for CLAHE
        tk.Label(params_tab,
                text="CLAHE Clip Limit:",
                font=("Segoe UI", 10),
                bg='#2c3e50',
                fg='#ecf0f1').pack(pady=(20, 5))
        
        clip_limit_var = tk.DoubleVar(value=2.0)
        clip_limit_scale = tk.Scale(params_tab,
                                   from_=0.5, to=5.0,
                                   resolution=0.5,
                                   orient=tk.HORIZONTAL,
                                   variable=clip_limit_var,
                                   length=300,
                                   bg='#2c3e50',
                                   fg='#ecf0f1',
                                   highlightbackground='#2c3e50')
        clip_limit_scale.pack()
        
        tk.Label(params_tab,
                text="Tile Grid Size:",
                font=("Segoe UI", 10),
                bg='#2c3e50',
                fg='#ecf0f1').pack(pady=(20, 5))
        
        tile_size_var = tk.IntVar(value=8)
        tile_size_scale = tk.Scale(params_tab,
                                  from_=4, to=16,
                                  resolution=2,
                                  orient=tk.HORIZONTAL,
                                  variable=tile_size_var,
                                  length=300,
                                  bg='#2c3e50',
                                  fg='#ecf0f1',
                                  highlightbackground='#2c3e50')
        tile_size_scale.pack()
        
        # Tab 3: Info
        info_tab = tk.Frame(notebook, bg='#2c3e50')
        notebook.add(info_tab, text="Information")
        
        info_text = """
White balance correction helps normalize intensity variations 
caused by different lighting conditions during image acquisition.

Methods:
• Gray World: Best for general purpose correction
• White Patch: Use when image has distinct bright regions
• Histogram Matching: Best for low contrast images

Recommendations:
- Enable white balance for inconsistent lighting
- Disable for already well-calibrated images
- Experiment with methods to find optimal results
        """
        
        tk.Label(info_tab,
                text=info_text,
                font=("Segoe UI", 9),
                bg='#2c3e50',
                fg='#bdc3c7',
                justify=tk.LEFT).pack(padx=20, pady=20)
        
        # Button frame
        button_frame = tk.Frame(adv_wb_window, bg='#34495e')
        button_frame.pack(pady=20)
        
        def apply_advanced_settings():
            # Apply settings to app_controller if available
            if hasattr(self.app_controller, 'set_white_balance_params'):
                params = {
                    'enabled': self.wb_enabled_var.get(),
                    'method': self.white_balance_method.get(),
                    'reference_percentile': self.percentile_var.get(),
                    'clip_limit': clip_limit_var.get(),
                    'tile_grid_size': tile_size_var.get()
                }
                self.app_controller.set_white_balance_params(params)
            
            self.update_status("Advanced white balance settings applied")
            messagebox.showinfo("Success", "White balance settings have been updated!")
            adv_wb_window.destroy()
        
        tk.Button(button_frame,
                 text="APPLY SETTINGS",
                 command=apply_advanced_settings,
                 font=("Segoe UI", 10, "bold"),
                 bg='#2ecc71',
                 fg='white',
                 width=15,
                 height=1,
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame,
                 text="CLOSE",
                 command=adv_wb_window.destroy,
                 font=("Segoe UI", 10),
                 bg='#e74c3c',
                 fg='white',
                 width=10,
                 height=1,
                 cursor='hand2').pack(side=tk.LEFT, padx=5)
    
    def start_analysis(self):
        """Start the analysis workflow with white balance settings"""
        self.update_status("Starting analysis...")
        
        # Pass white balance settings to controller
        if hasattr(self.app_controller, 'set_white_balance_params'):
            wb_params = {
                'enabled': self.wb_enabled_var.get(),
                'method': self.white_balance_method.get(),
                'reference_percentile': self.percentile_var.get()
            }
            self.app_controller.set_white_balance_params(wb_params)
        
        self.root.withdraw()
        try:
            self.app_controller.run_analysis()
            self.update_status("Analysis complete")
            
            # Show white balance info in status
            if self.wb_enabled_var.get():
                self.update_status(f"Analysis complete with {self.white_balance_method.get()} white balance")
            else:
                self.update_status("Analysis complete (no white balance)")
                
        except Exception as e:
            self.update_status(f"Error: {str(e)}")
            messagebox.showerror("Error", f"Analysis failed: {str(e)}")
        finally:
            self.root.deiconify()
    
    def exit_application(self):
        """Exit the application with confirmation"""
        if messagebox.askyesno("Exit", "Are you sure you want to exit the application?"):
            self.update_status("Exiting application...")
            self.root.quit()
    
    def open_settings(self):
        """Open settings window"""
        self.update_status("Opening settings...")
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("400x300")
        settings_window.configure(bg='#34495e')
        settings_window.resizable(False, False)
        
        # Center the settings window
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Settings content
        tk.Label(settings_window,
                text="Analysis Settings",
                font=("Segoe UI", 16, "bold"),
                bg='#34495e',
                fg='#ecf0f1').pack(pady=20)
        
        # Example settings
        settings_frame = tk.Frame(settings_window, bg='#34495e')
        settings_frame.pack(pady=10)
        
        # Threshold setting
        threshold_var = tk.IntVar(value=50)
        tk.Label(settings_frame,
                text="Detection Threshold:",
                font=("Segoe UI", 10),
                bg='#34495e',
                fg='#bdc3c7').grid(row=0, column=0, padx=10, pady=10, sticky='w')
        
        threshold_scale = tk.Scale(settings_frame,
                                  from_=0, to=100,
                                  orient=tk.HORIZONTAL,
                                  variable=threshold_var,
                                  bg='#34495e',
                                  fg='#ecf0f1',
                                  highlightbackground='#34495e')
        threshold_scale.grid(row=0, column=1, padx=10, pady=10)
        
        # Button frame for settings window
        settings_button_frame = tk.Frame(settings_window, bg='#34495e')
        settings_button_frame.pack(pady=20)
        
        # Save settings button
        save_button = tk.Button(settings_button_frame,
                               text="SAVE SETTINGS",
                               command=lambda: self.save_settings(threshold_var.get(), settings_window),
                               font=("Segoe UI", 10, "bold"),
                               bg='#2ecc71',
                               fg='white',
                               width=15,
                               height=1)
        save_button.grid(row=0, column=0, padx=5)
        
        # Close button
        close_button = tk.Button(settings_button_frame,
                                text="CLOSE",
                                command=settings_window.destroy,
                                font=("Segoe UI", 10),
                                bg='#e74c3c',
                                fg='white',
                                width=10,
                                height=1)
        close_button.grid(row=0, column=1, padx=5)
    
    def save_settings(self, threshold, window):
        """Save settings and close window"""
        self.update_status(f"Settings saved (Threshold: {threshold}%)")
        messagebox.showinfo("Settings", "Settings saved successfully!")
        window.destroy()
    
    def update_status(self, message):
        """Update the status bar message"""
        self.status_label.config(text=message)
        self.root.update()
    
    def get_white_balance_settings(self):
        """Return current white balance settings"""
        return {
            'enabled': self.wb_enabled_var.get(),
            'method': self.white_balance_method.get(),
            'reference_percentile': self.percentile_var.get()
        }
    
    def run(self):
        """Run the GUI"""
        # Center the window on screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        self.root.mainloop()