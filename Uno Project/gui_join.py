"""
Join GUI for Online One Game
Contains JoinGUI
"""

import tkinter as tk
from tkinter import messagebox
import json
from PIL import Image, ImageTk
from config import *
from network import ClientConnection
from game_logic import Player


class JoinGUI:
    # creates join GUI
    
    def __init__(self, root, back_callback):
        self.root = root
        self.back_callback = back_callback
        self.client_connection = ClientConnection(self.client_callback)
        self.create_join_content()

    def client_callback(self, callback_type, data):
        # callback method to handle client updates in GUI thread
        if callback_type == "connected":
            messagebox.showinfo("Success", data)
        elif callback_type == "error":
            messagebox.showerror("Connection Failed", data)
        elif callback_type == "update_player":
            # Handle player info updates from server
            player_number = data["player_number"]
            icon_path = data["icon_path"]
            player_name = data["player_name"]
            self.update_player_info(player_number, icon_path, player_name)
        elif callback_type == "update_player_list":
            # Handle updated player list from server
            players = data
            self.update_all_players(players)
        elif callback_type == "start_game":
            # Handle game start from server
            print("Starting game on client side...")
            self.start_client_game(data)
        elif callback_type == "game_state_update":
            # Handle game state update from server
            if hasattr(self, 'current_game_gui') and self.current_game_gui:
                self.current_game_gui.handle_game_state_update(data)
        elif callback_type == "card_drawn":
            # Handle card drawn message
            if hasattr(self, 'current_game_gui') and self.current_game_gui:
                self.current_game_gui.handle_card_drawn(data)

    def create_join_content(self):
        """Create the content for the joining GUI"""
        self.root.title("Join Game")
        
        # Title label
        title_label = tk.Label(
            self.root, 
            text="Join a Game", 
            font=BUTTON_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        title_label.pack(pady=50)
        
        # IP entry frame
        entry_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        entry_frame.pack(pady=20)
        
        # IP address label
        ip_label = tk.Label(
            entry_frame,
            text="Enter Server IP Address:",
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        ip_label.pack(pady=10)
        
        # IP entry field
        self.ip_entry = tk.Entry(
            entry_frame,
            font=SMALL_FONT,
            width=30,
            justify='center'
        )
        self.ip_entry.pack(pady=10)
        self.ip_entry.insert(0, "99.85.80.35")  # Default to your public IP
        
        # Button frame
        button_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        button_frame.pack(pady=30)
        
        # Connect button
        connect_button = tk.Button(
            button_frame,
            text="Connect",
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
            command=self.connect_to_server
        )
        connect_button.pack(side='left', padx=10)
        
        # Back button
        back_button = tk.Button(
            button_frame,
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
        back_button.pack(side='left', padx=10)

        # -------------------------------- Client Player Info Frame --------------------------------
        # Create Frame to hold client player info
        client_player_info_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR, bd=5, relief='ridge')
        client_player_info_frame.pack(fill='x', padx=50)

        Client_title_frame = tk.Frame(client_player_info_frame, bg=BACKGROUND_COLOR)
        Client_title_frame.pack(fill='x')

        # Create a label for the client player info
        client_player_info_label = tk.Label(Client_title_frame, text="Client Player Info", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        client_player_info_label.pack(side='left')

        # Create button to save client player info
        save_client_player_info_button = tk.Button(client_player_info_frame, text="Save", font=BUTTON_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR, relief='flat', bd=0, padx=0, pady=0, cursor='hand2', activebackground=BACKGROUND_COLOR, activeforeground=HOVER_COLOR, command=self.save_client_player_info)
        save_client_player_info_button.pack(side='bottom')

        # -------------------------------- Client Player Name Frame --------------------------------
        client_name_frame = tk.Frame(client_player_info_frame, bg=BACKGROUND_COLOR)
        client_name_frame.pack(fill='x', pady=10)

        # Create a label for the client player name
        client_player_name_label = tk.Label(client_name_frame, text="Client Player Name:", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        client_player_name_label.pack(side='left')

        # Create text entry for client player name
        self.client_player_name_entry = tk.Entry(client_name_frame, font=SMALL_FONT, width=30, justify='center')
        self.client_player_name_entry.pack(side='left', padx=10)

        # -------------------------------- Client Player Photo Frame --------------------------------
        client_photo_frame = tk.Frame(client_player_info_frame, bg=BACKGROUND_COLOR)
        client_photo_frame.pack(fill='x')

        # Create a label for the client player photo
        client_player_photo_label = tk.Label(client_photo_frame, text="Client Player Photo:", font=SMALL_FONT, bg=BACKGROUND_COLOR, fg=TEXT_COLOR)
        client_player_photo_label.pack(side='left')

        # Create menu for client player photo
        self.client_player_photo_var = tk.StringVar(value=host_player_photo_path)
        client_player_photo_menu = tk.OptionMenu(client_photo_frame, self.client_player_photo_var, *Player_Icon_Paths)
        client_player_photo_menu.pack(side='left', padx=10)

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
        list_players_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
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

    def load_missing_icons(self):
        """Load missing icon for all players"""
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
            
            print("Missing icons loaded for all players")
            
        except Exception as e:
            print(f"Error loading missing icons: {e}")
            # If missing icon fails to load, show "Missing" text
            self.player_one_photo_label.config(text="Missing")
            self.player_two_photo_label.config(text="Missing")
            self.player_three_photo_label.config(text="Missing")
            self.player_four_photo_label.config(text="Missing")

    def update_player_info(self, player_number, icon_path, player_name="Player"):
        """Update the player icon in the client UI"""
        print(f"Updating player {player_number} icon...")

        try:
            # Load and resize the image
            photo_image = Image.open(icon_path)
            photo_image = photo_image.resize((PLAYER_ICON_SIZE, PLAYER_ICON_SIZE), Image.Resampling.LANCZOS)
            player_icon_image = ImageTk.PhotoImage(photo_image)
            
            # Update the appropriate player's image and name display
            if player_number == 1:
                if hasattr(self, 'player_one_photo_label') and self.player_one_photo_label.winfo_exists():
                    # Always update the display (remove the empty slot check)
                    self.player_one_photo_label.config(image=player_icon_image, text="")
                    self.player_one_name_display.config(text=player_name or "Player 1")
                    self.player_one_photo_image = player_icon_image  # keep reference
                    print(f"Updated player 1 slot with: {player_name}")
            elif player_number == 2:
                if hasattr(self, 'player_two_photo_label') and self.player_two_photo_label.winfo_exists():
                    # Always update the display (remove the empty slot check)
                    self.player_two_photo_label.config(image=player_icon_image, text="")
                    self.player_two_name_display.config(text=player_name or "Player 2")
                    self.player_two_photo_image = player_icon_image
                    print(f"Updated player 2 slot with: {player_name}")
            elif player_number == 3:
                if hasattr(self, 'player_three_photo_label') and self.player_three_photo_label.winfo_exists():
                    # Always update the display (remove the empty slot check)
                    self.player_three_photo_label.config(image=player_icon_image, text="")
                    self.player_three_name_display.config(text=player_name or "Player 3")
                    self.player_three_photo_image = player_icon_image
                    print(f"Updated player 3 slot with: {player_name}")
            elif player_number == 4:
                if hasattr(self, 'player_four_photo_label') and self.player_four_photo_label.winfo_exists():
                    # Always update the display (remove the empty slot check)
                    self.player_four_photo_label.config(image=player_icon_image, text="")
                    self.player_four_name_display.config(text=player_name or "Player 4")
                    self.player_four_photo_image = player_icon_image
                    print(f"Updated player 4 slot with: {player_name}")
            else:
                print(f"Unknown player number: {player_number}")
                return

            print(f"Player {player_number} icon update attempt completed.")
                
        except Exception as e:
            print(f"Error updating player {player_number} icon: {e}")

    def save_client_player_info(self):
        """Save the client player info to the global variables"""
        print("Saving client player info...")
        client_player_name = self.client_player_name_entry.get()
        client_player_photo_path = self.client_player_photo_var.get()
        print(f"Client player name: {client_player_name}")
        print(f"Client player photo path: {client_player_photo_path}")
        
        # Use the assigned player number from the server
        if hasattr(self.client_connection, 'player_number') and self.client_connection.player_number:
            slot_number = self.client_connection.player_number
            print(f"Client assigned to slot {slot_number}")
            self.update_player_info(slot_number, client_player_photo_path, client_player_name)
            
            # Create Player object for client
            client_player = Player(
                name=client_player_name,
                photo_path=client_player_photo_path,
                player_number=slot_number
            )
            client_player.is_host = False
            
            # Send client info to server using new Player object format
            client_player_info = {
                "type": "player_info",
                "player": client_player.to_dict()
            }
            message = json.dumps(client_player_info)
            self.client_connection.send_message(message)
            print(f"Sent client player info to server: {message}")
        else:
            print("No available slots!")

    def update_all_players(self, players):
        """Update all player slots with the current player list"""
        print(f"Updating all players with {len(players)} players")
        
        # Clear all slots first
        self.clear_all_player_slots()
        
        # Update each player slot
        for player in players:
            if player.player_number <= 4:  # Only update slots 1-4
                self.update_player_info(player.player_number, player.photo_path, player.name)
    
    def clear_all_player_slots(self):
        """Clear all player slots"""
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
    
    def is_slot_empty(self, player_number):
        """Check if a specific player slot is empty"""
        if player_number == 1:
            current_name = self.player_one_name_display.cget("text")
            return current_name.lower() in ["player 1", "player1"]
        elif player_number == 2:
            current_name = self.player_two_name_display.cget("text")
            return current_name.lower() in ["player 2", "player2"]
        elif player_number == 3:
            current_name = self.player_three_name_display.cget("text")
            return current_name.lower() in ["player 3", "player3"]
        elif player_number == 4:
            current_name = self.player_four_name_display.cget("text")
            return current_name.lower() in ["player 4", "player4"]
        return False

    def connect_to_server(self):
        """Connect to the server using the entered IP"""
        # gets the entered IP address
        server_ip = self.ip_entry.get().strip()
        # if no IP address is entered, show an error message
        if not server_ip:
            messagebox.showerror("Error", "Please enter a server IP address")
            return
        
        # Use the ClientConnection class to connect
        success = self.client_connection.connect_to_server(server_ip)
        if success:
            # Send a test message
            self.client_connection.send_message("Hi host!")

    def cleanup_client_connection(self):
        """Clean up client connection"""
        self.client_connection.disconnect()

    def start_client_game(self, game_data):
        """Start the game on the client side with the received game data"""
        try:
            game_state = game_data.get("game_state", {})
            client_hand = game_data.get("client_hand", [])
            client_player_number = game_data.get("client_player_number", 2)
            
            print(f"Starting client game with {len(client_hand)} cards for player {client_player_number}")
            print(f"Game state players: {game_state.get('players', [])}")
            
            # Create a game instance and populate it with the game state
            from game_logic import Game, Player
            game_instance = Game()
            
            # Recreate players from the game state
            players_data = game_state.get("players", [])
            game_instance.players = []
            for player_data in players_data:
                player = Player.from_dict(player_data)
                # Set up the hand with the correct size
                hand_size = player_data.get('hand_size', 0)
                player.hand = [None] * hand_size  # Create placeholder cards for the correct size
                game_instance.players.append(player)
            
            # Set up the discard pile
            discard_pile_data = game_state.get("discard_pile", [])
            if discard_pile_data:
                from game_logic import Card
                # Filter out image-related fields that Card constructor doesn't accept
                filtered_cards = []
                for card_data in discard_pile_data:
                    filtered_card_data = {k: v for k, v in card_data.items() if k in ['color', 'value', 'special']}
                    filtered_cards.append(Card(**filtered_card_data))
                game_instance.discard_pile = filtered_cards
            
            # Set current player and direction
            game_instance.current_player = game_state.get("current_player", 0)
            game_instance.direction = game_state.get("direction", 1)
            
            # Set deck size (we don't need the actual deck on client)
            game_instance.deck = []  # Empty deck on client side
            
            print(f"Created game with {len(game_instance.players)} players:")
            for i, player in enumerate(game_instance.players):
                hand_size = len(player.hand) if hasattr(player, 'hand') else 0
                print(f"  Player {i+1}: {player.name} (Player {player.player_number}) - {hand_size} cards")
            
            # Clear the join window
            self.clear_join_window()
            
            # Create the GameGUI directly (this will replace the current window content)
            from gui_game import GameGUI
            self.current_game_gui = GameGUI(
                self.root, 
                self.back_to_menu, 
                game_instance, 
                is_host=False,
                client_hand=client_hand,
                client_player_number=client_player_number,
                client_connection=self.client_connection
            )
            
            print("GameGUI created successfully for client")
            
        except Exception as e:
            print(f"Error starting client game: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Game Start Error", f"Failed to start game: {e}")
    
    def clear_join_window(self):
        """Clear all widgets from the join window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def back_to_menu(self):
        """Return to the main menu"""
        self.cleanup_client_connection()
        self.back_callback()
