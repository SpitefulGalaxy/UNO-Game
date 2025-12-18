"""
Hosting GUI for Online One Game
Contains HostingGUI
"""

import tkinter as tk
from tkinter import messagebox
import socket
import pyperclip
import json
from PIL import Image, ImageTk
from config import *
from network import ServerConnection
from game_logic import Game, Player


class HostingGUI:
    # creates hosting GUI
    
    def __init__(self, root, back_callback, gui_manager=None):
        self.root = root
        self.back_callback = back_callback
        self.gui_manager = gui_manager  # Reference to MenuGUI for navigation
        self.server_connection = ServerConnection(self.server_callback)
        self.create_host_content()
        self.server_connection.start_server()

    def server_callback(self, callback_type, data):
        # callback method to handle server updates in GUI thread
        try:
            if callback_type == "status":
                if hasattr(self, 'status_label') and self.status_label.winfo_exists():
                    self.status_label.config(text=data)
            elif callback_type == "player_count":
                if hasattr(self, 'players_count_label') and self.players_count_label.winfo_exists():
                    self.players_count_label.config(
                        font=SMALL_FONT,
                        bg=BACKGROUND_COLOR,
                        fg=TEXT_COLOR,
                        text=f"Connected Players: {data}"
                    )
            elif callback_type == "update_player":
                # Handle player info updates from clients
                player_number = data["player_number"]
                icon_path = data["icon_path"]
                player_name = data["player_name"]
                self.update_clients_info(player_number, icon_path, player_name)
            elif callback_type == "update_player_list":
                # Handle updated player list from server
                players = data
                self.update_all_players(players)
            elif callback_type == "game_move":
                # Handle game move from client - forward to GameGUI
                if hasattr(self, 'current_game_gui') and self.current_game_gui:
                    self.current_game_gui.handle_client_move(data)
        except Exception as e:
            # GUI elements may have been destroyed, just log the error
            print(f"GUI update failed (window may be closed): {e}")

    def create_host_content(self):
        # creates the content for the hosting GUI
        public_ip = self.get_ipv6_address()
        local_ip = self.get_local_ip()

        # -------------------------------- Top Row --------------------------------
        # Create a horizontal frame for all elements
        top_row_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        top_row_frame.pack(fill='x', padx=20, pady=10)
        
        # Title label
        title_label = tk.Label(
            top_row_frame, 
            text="Your Game Codes:", 
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        title_label.pack(side='left', padx=10)

        # Back button in top right
        back_button = tk.Button(
            top_row_frame,
            text="Back",
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            relief='flat',
            bd=0,
            padx=20,
            pady=10,
            cursor='hand2',
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR,
            command=self.back_to_menu
        )
        back_button.pack(side='right', padx=0, pady=0)

        # Server status label comes after the back button so its packed right but not before the back button
        self.status_label = tk.Label(
            top_row_frame,
            text="Server Status: Starting...",
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        self.status_label.pack(side='right', padx=0, pady=0)

        # -------------------------------- IP Frame --------------------------------
        # Main content frame
        IP_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        IP_frame.pack(fill='x', padx=20, pady=10)
        
        # -------------------------------- Public IP Frame --------------------------------
        # Public IP section (left side)
        public_section = tk.Frame(IP_frame, bg=BACKGROUND_COLOR)
        public_section.pack(side='left', padx=20)
        
        # Public IP label
        public_label = tk.Label(
            public_section,
            text="Internet Connection (Public IP):",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        public_label.pack(pady=10)
        
        # Public IP address
        public_ip_label = tk.Label(
            public_section, 
            text=public_ip, 
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg='#000000',
            wraplength=400,
            justify='center'
        )
        public_ip_label.pack(pady=5)
        
        # Public IP instructions
        public_instructions = tk.Label(
            public_section,
            text="For players outside your network\n(requires internet connection)",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg='#666666',
            justify='center'
        )
        public_instructions.pack(pady=5)
        
        # Public IP copy button
        copy_public_button = tk.Button(
            public_section,
            text="Copy Public IP",
            font=SMALL_FONT, 
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            relief='flat',
            bd=0,
            padx=0,
            pady=0,
            cursor='hand2',
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR,
            command=lambda: self.copy_to_clipboard(public_ip)
        )
        copy_public_button.pack(pady=20)

        # -------------------------------- Local IP Frame --------------------------------
        # Local IP section (right side)
        local_section = tk.Frame(IP_frame, bg=BACKGROUND_COLOR)
        local_section.pack(side='left', padx=20)
        
        # Local IP label
        local_label = tk.Label(
            local_section,
            text="LAN Connection (Local IP):",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        local_label.pack(pady=10)
        
        # Local IP address
        local_ip_label = tk.Label(
            local_section, 
            text=local_ip, 
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg='#000000',
            wraplength=400,
            justify='center'
        )
        local_ip_label.pack(pady=5)
        
        # Local IP instructions
        local_instructions = tk.Label(
            local_section,
            text="For players on the same WiFi/LAN\n(faster, more reliable)",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg='#666666',
            justify='center'
        )
        local_instructions.pack(pady=5)
        
        # Local IP copy button
        copy_local_button = tk.Button(
            local_section,
            text="Copy Local IP",
            font=SMALL_FONT, 
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            relief='flat',
            bd=0,
            padx=0,
            pady=0,
            cursor='hand2',
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR,
            command=lambda: self.copy_to_clipboard(local_ip)
        )
        copy_local_button.pack(pady=20)

        # -------------------------------- Host Player Info Frame --------------------------------
        # Create Frame to hold host player info
        host_player_info_frame = tk.Frame(IP_frame, bg=BACKGROUND_COLOR, bd=5, relief='ridge')
        host_player_info_frame.pack(fill='x', padx=50)

        Host_title_frame = tk.Frame(host_player_info_frame, bg=BACKGROUND_COLOR)
        Host_title_frame.pack(fill='x')

        # Create a label for the host player info
        host_player_info_label = tk.Label(Host_title_frame, text="Host Player Info", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        host_player_info_label.pack(side='left')

        # Create button to save host player info
        save_host_player_info_button = tk.Button(host_player_info_frame, text="Save", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR, relief='flat', bd=0, padx=0, pady=0, cursor='hand2', activebackground=BACKGROUND_COLOR, activeforeground=HOVER_COLOR, command=self.save_host_player_info)
        save_host_player_info_button.pack(side='bottom')

        # -------------------------------- Host Player Name Frame --------------------------------
        host_name_frame = tk.Frame(host_player_info_frame, bg=BACKGROUND_COLOR)
        host_name_frame.pack(fill='x', pady=10)

        # Create a label for the host player name
        host_player_name_label = tk.Label(host_name_frame, text="Host Player Name:", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        host_player_name_label.pack(side='left')

        # Create text entry for host player name
        self.host_player_name_entry = tk.Entry(host_name_frame, font=SMALL_FONT, width=30, justify='center')
        self.host_player_name_entry.pack(side='left', padx=10)

        # -------------------------------- Host Player Photo Frame --------------------------------
        host_photo_frame = tk.Frame(host_player_info_frame, bg=BACKGROUND_COLOR)
        host_photo_frame.pack(fill='x')

        # Create a label for the host player photo
        host_player_photo_label = tk.Label(host_photo_frame, text="Host Player Photo:", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        host_player_photo_label.pack(side='left')

        # Create menu for host player photo
        self.host_player_photo_var = tk.StringVar(value=host_player_photo_path)
        host_player_photo_menu = tk.OptionMenu(host_photo_frame, self.host_player_photo_var, *Player_Icon_Paths)
        host_player_photo_menu.pack(side='left', padx=10)

        # -------------------------------- Players Frame --------------------------------
        players_all_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR, bd=5, relief='ridge')
        players_all_frame.pack(fill='x', padx=20, pady=10)

        # Create Frame to hold players and their name and photo
        players_frame = tk.Frame(players_all_frame, bg=BACKGROUND_COLOR)
        players_frame.pack(fill='x', padx=20, pady=10)
        
        # Create a label for the players
        players_label = tk.Label(players_frame, text="Players:", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        players_label.pack(side='left', padx=10, pady=5)
        
        # Connected players count
        self.players_count_label = tk.Label(
            players_frame,
            text="Connected Players: 0",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        self.players_count_label.pack(side='right', padx=10, pady=5)

        # -------------------------------- List Players Frame --------------------------------
        # Create Frame to hold players and their name and photo
        list_players_frame = tk.Frame(players_all_frame, bg=BACKGROUND_COLOR)
        list_players_frame.pack(fill='x', padx=20, pady=10)

        # -------------------------------- Player One and Two Frame --------------------------------
        # Create Frame to hold players one and two
        player_one_and_two_frame = tk.Frame(list_players_frame, bg=BACKGROUND_COLOR)
        player_one_and_two_frame.pack(fill='x')

        # -------------------------------- Player One Frame (Host Player) --------------------------------
        player_one_frame = tk.Frame(player_one_and_two_frame, bg=BACKGROUND_COLOR)
        player_one_frame.pack(side='left', padx=10, pady=5)

        # Create photo display for player one (host) photo
        self.player_one_photo_label = tk.Label(player_one_frame, text="Photo", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_one_photo_label.pack(side='left', padx=10)

        # Create text display for player one's name 
        self.player_one_name_display = tk.Label(player_one_frame, text="player 1", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_one_name_display.pack(side='left', padx=10)

        # -------------------------------- Player Two Frame --------------------------------
        player_two_frame = tk.Frame(player_one_and_two_frame, bg=BACKGROUND_COLOR)
        player_two_frame.pack(side='right', padx=10, pady=5)

        # Create photo display for player two photo
        self.player_two_photo_label = tk.Label(player_two_frame, text="Photo", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_two_photo_label.pack(side='left', padx=10)

        # Create text display for player two's name 
        self.player_two_name_display = tk.Label(player_two_frame, text="player 2", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_two_name_display.pack(side='left', padx=10)

        # -------------------------------- Player Three and Four Frame --------------------------------
        player_three_and_four_frame = tk.Frame(list_players_frame, bg=BACKGROUND_COLOR)
        player_three_and_four_frame.pack(fill='x')

        # -------------------------------- Player Three Frame --------------------------------
        player_three_frame = tk.Frame(player_three_and_four_frame, bg=BACKGROUND_COLOR)
        player_three_frame.pack(side='left', padx=10, pady=5)

        # Create photo display for player three photo
        self.player_three_photo_label = tk.Label(player_three_frame, text="Photo", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_three_photo_label.pack(side='left', padx=10)

        # Create text display for player three's name 
        self.player_three_name_display = tk.Label(player_three_frame, text="player 3", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_three_name_display.pack(side='left', padx=10)

        # -------------------------------- Player Four Frame --------------------------------
        player_four_frame = tk.Frame(player_three_and_four_frame, bg=BACKGROUND_COLOR)
        player_four_frame.pack(side='right', padx=10, pady=5)
        
        # Create photo display for player four photo
        self.player_four_photo_label = tk.Label(player_four_frame, text="Photo", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_four_photo_label.pack(side='left', padx=10)

        # Create text display for player four's name 
        self.player_four_name_display = tk.Label(player_four_frame, text="player 4", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        self.player_four_name_display.pack(side='left', padx=10)
        
        # Load missing icons for all players
        self.load_missing_icons()

        # -------------------------------- Start Game Frame --------------------------------
        # Create Frame to hold players and their name and photo
        start_game_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        start_game_frame.pack(fill='x', padx=20, pady=10)

        # Create button to start the game
        start_game_button = tk.Button(
            start_game_frame,
            text="Start Game",
            font=BUTTON_FONT, 
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            relief='flat',
            bd=0,
            padx=0,
            pady=0,
            cursor='hand2',
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR,
            command=self.start_game
        )
        start_game_button.pack(pady=20)

    def stop_server(self):
        # stops the server and closes all client connections
        self.server_connection.stop_server()

    def back_to_menu(self):
        # returns to the main menu
        self.stop_server()
        self.back_callback()

    def copy_to_clipboard(self, text):
        # copies text to clipboard
        try:
            pyperclip.copy(text)
            # Show a brief confirmation message
            messagebox.showinfo("Copied!", "IPv6 address copied to clipboard!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy to clipboard: {e}")

    def get_ipv6_address(self):
        # gets the public IP address
        try:
            # Get public IP from web service
            import urllib.request
            response = urllib.request.urlopen('http://ipv4.icanhazip.com', timeout=5)
            return response.read().decode().strip()
        except:
            return "Public IP address not available"
    
    def get_local_ip(self):
        # gets the local LAN IP address
        try:
            # Connect to a remote address to get local IP
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))  # Google's DNS
                return s.getsockname()[0]
        except:
            return "192.168.1.110"  # Your known local IP as fallback

    def start_game(self):
        # starts the game
        print("Starting game...")
        # Create a new Game instance with the current players
        game_instance = Game()
        
        # Create the deck first
        game_instance.create_deck()
        
        # Use the players from the server connection
        if hasattr(self.server_connection, 'game_players') and self.server_connection.game_players:
            print(f"Using {len(self.server_connection.game_players)} players from server")
            # Use the actual players from the server, even if there's only 1 (host)
            game_instance.deal_cards(players_list=self.server_connection.game_players)
        else:
            print("No players from server, using default game setup")
            game_instance.start_game()
        
        # Add a card to the discard pile
        if game_instance.deck:
            game_instance.discard_pile.append(game_instance.deck.pop())
        
        print(f"Game started with {len(game_instance.players)} players")
        for i, player in enumerate(game_instance.players):
            print(f"  Player {i+1}: {player.name} (Player {player.player_number}) has {len(player.hand)} cards")
        
        # Start the game on the server
        self.server_connection.start_game(game_instance)
        
        # Clear the hosting window
        self.clear_hosting_window()
        
        # Switch to GameGUI using the gui_manager (host sees all cards)
        if self.gui_manager:
            from gui_game import GameGUI
            self.current_game_gui = GameGUI(self.root, self.back_to_menu, game_instance, is_host=True, server_connection=self.server_connection)
            self.gui_manager.current_gui = self.current_game_gui
        else:
            # Fallback if no gui_manager
            from gui_game import GameGUI
            self.current_game_gui = GameGUI(self.root, self.back_to_menu, game_instance, is_host=True, server_connection=self.server_connection)
            self.current_gui = self.current_game_gui


    def load_missing_icons(self):
        # loads missing icon for all players
        try:
            missing_icon_path = "Player_Icons/Missing_Icon.png"
            
            # Load the missing icon image
            missing_image = Image.open(missing_icon_path)
            missing_image = missing_image.resize((PLAYER_ICON_SIZE, PLAYER_ICON_SIZE), Image.Resampling.LANCZOS)
            self.missing_icon_image = ImageTk.PhotoImage(missing_image)
            
            # Set missing icon for all players
            self.player_one_photo_label.config(image=self.missing_icon_image, text="")
            self.player_two_photo_label.config(image=self.missing_icon_image, text="")
            self.player_three_photo_label.config(image=self.missing_icon_image, text="")
            self.player_four_photo_label.config(image=self.missing_icon_image, text="")
            
        except Exception as e:
            print(f"Error loading missing icons: {e}")
            # If missing icon fails to load, show "Missing" text
            self.player_one_photo_label.config(text="Missing")
            self.player_two_photo_label.config(text="Missing")
            self.player_three_photo_label.config(text="Missing")
            self.player_four_photo_label.config(text="Missing")

    def update_clients_info(self, player_number, icon_path, player_name):
        # updates the player icon in the client UI
        try:
            # Load the image
            photo_image = Image.open(icon_path)
            photo_image = photo_image.resize((PLAYER_ICON_SIZE, PLAYER_ICON_SIZE), Image.Resampling.LANCZOS)
            player_icon_image = ImageTk.PhotoImage(photo_image)
            
            # Update the correct player's icon and name, store reference to prevent garbage collection
            if player_number == 1:
                if (hasattr(self, 'player_one_photo_label') and self.player_one_photo_label.winfo_exists() and
                    hasattr(self, 'player_one_name_display') and self.player_one_name_display.winfo_exists()):
                    # Always update the display (remove the empty slot check)
                    self.player_one_photo_label.config(image=player_icon_image, text="")
                    self.player_one_name_display.config(text=player_name or "Player 1")
                    self.player_one_photo_image = player_icon_image  # Keep reference!
                    print(f"Updated player 1 slot with: {player_name}")
            elif player_number == 2:
                if (hasattr(self, 'player_two_photo_label') and self.player_two_photo_label.winfo_exists() and
                    hasattr(self, 'player_two_name_display') and self.player_two_name_display.winfo_exists()):
                    # Always update the display (remove the empty slot check)
                    self.player_two_photo_label.config(image=player_icon_image, text="")
                    self.player_two_name_display.config(text=player_name or "Player 2")
                    self.player_two_photo_image = player_icon_image  # Keep reference!
                    print(f"Updated player 2 slot with: {player_name}")
            elif player_number == 3:
                if (hasattr(self, 'player_three_photo_label') and self.player_three_photo_label.winfo_exists() and
                    hasattr(self, 'player_three_name_display') and self.player_three_name_display.winfo_exists()):
                    # Always update the display (remove the empty slot check)
                    self.player_three_photo_label.config(image=player_icon_image, text="")
                    self.player_three_name_display.config(text=player_name or "Player 3")
                    self.player_three_photo_image = player_icon_image  # Keep reference!
                    print(f"Updated player 3 slot with: {player_name}")
            elif player_number == 4:
                if (hasattr(self, 'player_four_photo_label') and self.player_four_photo_label.winfo_exists() and
                    hasattr(self, 'player_four_name_display') and self.player_four_name_display.winfo_exists()):
                    # Always update the display (remove the empty slot check)
                    self.player_four_photo_label.config(image=player_icon_image, text="")
                    self.player_four_name_display.config(text=player_name or "Player 4")
                    self.player_four_photo_image = player_icon_image  # Keep reference!
                    print(f"Updated player 4 slot with: {player_name}")
                
        except Exception as e:
            print(f"Error updating player {player_number} icon: {e}")

    def save_host_player_info(self):
        # saves the host player info to the global variables
        print("Saving host player info...")
        host_player_name = self.host_player_name_entry.get()
        host_player_photo_path = self.host_player_photo_var.get()
        print(f"Host player name: {host_player_name}")
        print(f"Host player photo path: {host_player_photo_path}")
        
        # Create Player object for host
        host_player = Player(
            name=host_player_name,
            photo_path=host_player_photo_path,
            player_number=1
        )
        host_player.is_host = True
        
        # Update the display with the host's chosen name
        self.player_one_name_display.config(text=host_player_name)
        
        # Load and display the host's chosen photo
        try:
            # Load the image
            photo_image = Image.open(host_player_photo_path)
            # Resize to a reasonable size for display
            photo_image = photo_image.resize((PLAYER_ICON_SIZE, PLAYER_ICON_SIZE), Image.Resampling.LANCZOS)
            # Convert to PhotoImage for tkinter
            self.host_photo_image = ImageTk.PhotoImage(photo_image)
            # Update the label with the image
            self.player_one_photo_label.config(image=self.host_photo_image, text="")
        except Exception as e:
            print(f"Error loading photo: {e}")
            # If image fails to load, show the filename
            self.player_one_photo_label.config(text=host_player_photo_path.split('/')[-1])

        # Add host player to server's player list
        self.server_connection.add_game_player(host_player)
        print(f"Added host player to server: {host_player.name}")
        
        # Update the host's own display using the same method as clients
        self.update_clients_info(host_player.player_number, host_player.photo_path, host_player.name)
        
        # Send host player info to server using new Player object format
        host_player_info = {
            "type": "player_info",
            "player": host_player.to_dict()
        }
        # sends the host player info through the server to all clients
        message = json.dumps(host_player_info)
        self.server_connection.broadcast_message(message)
        print(f"Sent host player info to server: {message}")

    def clear_hosting_window(self):
        # clears all widgets from the host window
        for widget in self.root.winfo_children():
            widget.destroy()

    def update_all_players(self, players):
        # updates all player slots with the current player list
        try:
            print(f"Updating all players with {len(players)} players")
            
            # Clear all slots first
            self.clear_all_player_slots()
            
            # Update each player slot
            for player in players:
                if player.player_number <= 4:  # Only update slots 1-4
                    self.update_clients_info(player.player_number, player.photo_path, player.name)
        except Exception as e:
            print(f"Error updating all players: {e}")
    
    def clear_all_player_slots(self):
        # clears all player slots
        try:
            # Reset all player displays to default
            if hasattr(self, 'player_one_name_display') and self.player_one_name_display.winfo_exists():
                self.player_one_name_display.config(text="player 1")
            if hasattr(self, 'player_two_name_display') and self.player_two_name_display.winfo_exists():
                self.player_two_name_display.config(text="player 2")
            if hasattr(self, 'player_three_name_display') and self.player_three_name_display.winfo_exists():
                self.player_three_name_display.config(text="player 3")
            if hasattr(self, 'player_four_name_display') and self.player_four_name_display.winfo_exists():
                self.player_four_name_display.config(text="player 4")
            
            # Reset all player photos to missing icon
            self.load_missing_icons()
        except Exception as e:
            print(f"Error clearing player slots: {e}")
