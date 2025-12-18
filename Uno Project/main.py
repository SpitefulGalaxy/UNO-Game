"""
Main entry point for Online One Game
This is the refactored version of Online_One_GUI.py split into separate files
BC it got really long and hard to read
"""

# Install requirements before importing other modules
if __name__ == "__main__":
    import subprocess
    import sys
    import os
    
    def install_requirements():
        """Automatically install required packages from requirements.txt"""
        requirements_file = os.path.join(os.path.dirname(__file__), "requirements.txt")
        
        if not os.path.exists(requirements_file):
            print("Warning: requirements.txt not found. Skipping auto-install.")
            return
        
        try:
            # Read requirements.txt
            with open(requirements_file, 'r') as f:
                requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
            
            # Map package names to their import names
            package_import_map = {
                'pygame': 'pygame',
                'pillow': 'PIL',
                'pyperclip': 'pyperclip'
            }
            
            # Check which packages are missing
            missing_packages = []
            for requirement in requirements:
                package_name = requirement.split('>=')[0].split('==')[0].strip().lower()
                import_name = package_import_map.get(package_name, package_name)
                
                try:
                    __import__(import_name)
                except ImportError:
                    missing_packages.append(requirement)
            
            # Install missing packages
            if missing_packages:
                print("Installing missing packages...")
                for package in missing_packages:
                    print(f"Installing {package}...")
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
                print("All packages installed successfully!")
            else:
                print("All required packages are already installed.")
        except Exception as e:
            print(f"Error installing packages: {e}")
            print("Please install packages manually using: pip install -r requirements.txt")
            sys.exit(1)
    
    install_requirements()

import tkinter as tk
from pygame import mixer
from config import background_Music_Path
from gui_menu import MenuGUI

# main function to start the game
def main():
    # Initialize audio
    mixer.init()
    mixer.music.load(background_Music_Path)
    # Loops the music for forever
    mixer.music.play(loops=-1)
    
    # Create the main window
    root = tk.Tk()
    
    # Create and start the menu GUI
    app = MenuGUI(root)
    
    # Start the main loop
    root.mainloop()


if __name__ == "__main__":
    main()
