import PyInstaller.__main__
import os

# Define paths
current_dir = os.path.dirname(os.path.abspath(__file__))
script_path = os.path.join(current_dir, "src", "main.py") # Adjust if your main.py is elsewhere
icon_path = os.path.join(current_dir, "src", "assets", "icons", "motionz.ico")

PyInstaller.__main__.run([
    script_path,
    '--onefile',                      # Create a single executable
    '--windowed',                     # No console window on startup
    f'--icon={icon_path}',            # Set the icon for the .exe file
    f'--add-data=src/assets;assets',  # Include assets folder (source;destination)
    '--name=MotionzReviewer',         # Name of the .exe
    '--clean'                         # Clean cache before building
])