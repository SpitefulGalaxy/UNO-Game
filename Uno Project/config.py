"""
Configuration file for Online One Game
Contains global variables and constants (basically the CSS file for the game plus extras)
"""

# ----------- Global Variables -----------
host_player_name = "host"  # default host player name
host_player_photo_path = "Player_Icons/Missing_Icon.png"  # default host player photo path

# Player icon paths
Player_Icon_Paths = [
    "Player_Icons/Cat_Icon_One.png",
    "Player_Icons/Cat_Icon_Two.png",
    "Player_Icons/Dog_Icon_One.png",
    "Player_Icons/Dog_Icon_Two.png",
    "Player_Icons/Frog_Icon.png",
    "Player_Icons/Kangaroo_Icon.png",
    "Player_Icons/Unicorn_Icon.png"
]

# Legacy variables (kept for compatibility)
clients = []  # list of client connections
clients_names = []  # list of client names
clients_photos = []  # list of client photos

# Threading
import threading
lock = threading.Lock()

# Audio
# Can add more music files to the Audio folder and change the path to the music file you want to play
background_Music_Path = "Audio/UNO_Song.mp3"

# Global player tracking (will change)
current_player_count = 0

# ----------- Game Configuration -----------
# Default game settings
DEFAULT_PORT = 5050 
DEFAULT_CARDS_PER_PLAYER = 7
MAX_PLAYERS = 4

# UI Configuration
WINDOW_TITLE = "Online One"
DEFAULT_WINDOW_SIZE = "1280x720"
BACKGROUND_COLOR = '#99D9EA'
TEXT_COLOR = '#3F48CC'
HOVER_COLOR = '#373FB3'

# Card Configuration
CARD_WIDTH = 80
CARD_HEIGHT = 120
PLAYER_ICON_SIZE = 50

# Font Configuration
TITLE_FONT = ('Trebuchet MS', 120, 'bold')
MENU_FONT = ('Trebuchet MS', 34)
BUTTON_FONT = ('Trebuchet MS', 24)
LABEL_FONT = ('Trebuchet MS', 20)
SMALL_FONT = ('Trebuchet MS', 14)
