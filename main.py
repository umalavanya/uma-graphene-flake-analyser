"""
Main entry point
"""
from main_gui import MainGUI
from app_controller import AppController

def main():
    """Main function"""
    controller = AppController()
    gui = MainGUI(controller)
    gui.run()

if __name__ == "__main__":
    main()