"""
Game GUI for Online One Game
Contains GameGUI
Will also be used for the rules of the game
TODO:
    SKIP
    WILD
    WILD DRAW 4
    PLUS TWO
    PLUS FOUR
    REVERSE
    REMOVE A CARD FROM HAND: <><><> DONE <><><>
    ADD A CARD TO HAND
"""

import tkinter as tk
from PIL import Image, ImageTk, ImageDraw, ImageFont
from config import *
from game_logic import Card, Game

# creates game GUI
class GameGUI:
    def __init__(self, root, back_callback, game_instance=None, is_host=False, client_hand=None, client_player_number=None, client_connection=None, server_connection=None):
        self.root = root
        self.back_callback = back_callback
        self.game = game_instance or Game()
        self.is_host = is_host
        self.client_hand = client_hand or []
        self.client_player_number = client_player_number
        self.client_connection = client_connection  # Store client connection reference
        self.server_connection = server_connection  # Store server connection reference (for host)
        self.current_player_index = 0  # Start with the first player (host)
        self.pending_move = False  # Flag to prevent multiple moves before server confirmation
        
        print(f"GameGUI created - is_host: {is_host}, client_hand: {len(self.client_hand)} cards")
        
        try:
            self.create_game_content()
            # Set the host as the starting player
            self.start_with_host()
            print("GameGUI initialization completed successfully")
        except Exception as e:
            print(f"Error in GameGUI initialization: {e}")
            import traceback
            traceback.print_exc()
        
    def create_game_content(self):
        # creates the main game interface
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Set window title
        self.root.title("UNO Game")
        
        # Main game frame
        main_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR, bd=2, relief='solid')
        main_frame.pack(fill='both', expand=True)
        
        # Store references to main frames for easy redrawing
        self.main_frame = main_frame
        
        # Top frame with game info
        top_frame = tk.Frame(main_frame, bg=BACKGROUND_COLOR, bd=2, relief='solid')
        top_frame.pack(fill='x', padx=20, pady=10)
        
        # Game title
        title_label = tk.Label(
            top_frame,
            text="UNO Game",
            font=BUTTON_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        title_label.pack(side='left')
        
        # Back button
        back_button = tk.Button(
            top_frame,
            text="Back to Menu",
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
        back_button.pack(side='right')
        
        current_player_frame = tk.Frame(main_frame, bg=BACKGROUND_COLOR, bd=2, relief='solid')
        current_player_frame.pack(fill='x', padx=20, pady=10)
        
        current_player_label = tk.Label(
            current_player_frame,
            text="Current Player: ",
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        current_player_label.pack(side='left', padx=10)
        
        self.current_player_name_label = tk.Label(
            current_player_frame,
            text=self.get_current_player_name(),
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        self.current_player_name_label.pack(side='left', padx=10)

        # Draw card button
        draw_card_button = tk.Button(
            current_player_frame,
            text="Draw Card",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            command=self.draw_card
        )
        draw_card_button.pack(side='right', padx=10)

        # quit game button
        quit_game_button = tk.Button(
            current_player_frame,
            text="Quit Game",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            command=self.quit_game
        )
        quit_game_button.pack(side='right', padx=10)

        # -------------------------------- Game Area Frame --------------------------------
        # Game area frame with modern styling
        game_area = tk.Frame(main_frame, bg=BACKGROUND_COLOR, bd=0, relief='flat')
        game_area.pack(fill='both', expand=True, padx=20, pady=10)

        # -------------------------------- Players Layout --------------------------------
        # Create a main container for all players around the table
        players_container = tk.Frame(game_area, bg=BACKGROUND_COLOR, bd=2, relief='ridge')
        players_container.pack(expand=True)
        
        # Display players in the container
        self.display_players(players_container)

        # Discard pile area (center)
        self.discard_frame = tk.Frame(game_area, bg=BACKGROUND_COLOR, bd=2, relief='groove')
        self.discard_frame.pack(expand=True)
        
        discard_label = tk.Label(
            self.discard_frame,
            text="Discard Pile",
            font=LABEL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        discard_label.pack(pady=10)
        
        # Display the actual top card from discard pile
        self.display_discard_pile(self.discard_frame)
        
        # Player hands area (bottom) with modern styling
        hands_frame = tk.Frame(game_area, bg=BACKGROUND_COLOR, bd=2, relief='groove')
        hands_frame.pack(fill='x', pady=20)
        
        # Store reference to hands frame for redrawing
        self.hands_frame = hands_frame
        
        hands_label = tk.Label(
            hands_frame,
            text="Player Hands",
            font=SMALL_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        hands_label.pack(pady=(0, 10))
        
        # Display actual player hands
        if self.is_host:
            self.display_host_player_hands(hands_frame)
        else:
            self.display_client_player_hands(hands_frame, self.client_player_number)
        
    def display_discard_pile(self, parent_frame):
        # displays the top card from the discard pile with modern styling (display only, not clickable)
        try:
            # Clear any existing discard card display
            if hasattr(self, 'discard_card_button'):
                try:
                    self.discard_card_button.destroy()
                except:
                    pass
                delattr(self, 'discard_card_button')
            if hasattr(self, 'discard_card_label'):
                try:
                    self.discard_card_label.destroy()
                except:
                    pass
                delattr(self, 'discard_card_label')
            
            print(f"Displaying discard pile - has {len(self.game.discard_pile) if self.game.discard_pile else 0} cards")
            if self.game.discard_pile and len(self.game.discard_pile) > 0:
                top_card = self.game.discard_pile[-1]  # Get the last (top) card
                print(f"Top discard card: {top_card.color} {top_card.value}")
                
                # Load the card image
                card_image = self.load_card_image(top_card)
                
                # Create a label (not a button) for the discard pile - display only
                self.discard_card_label = tk.Label(
                    parent_frame,
                    image=card_image,
                    bg=BACKGROUND_COLOR,
                    relief='flat',
                    bd=0
                )
                self.discard_card_label.image = card_image  # Keep a reference to prevent garbage collection
                self.discard_card_label.pack(pady=15, padx=15)
                print(f"Discard pile card displayed in frame")
            else:
                print("Discard pile is empty, showing placeholder")
                # Create placeholder for empty discard pile
                self.discard_card_label = tk.Label(
                    parent_frame,
                    text="No cards yet",
                    font=SMALL_FONT,
                    bg=BACKGROUND_COLOR,
                    fg=TEXT_COLOR,
                    width=15,
                    height=4,
                    relief='flat',
                    bd=0
                )
                self.discard_card_label.pack(pady=15)
        except Exception as e:
            print(f"Error displaying discard pile: {e}")
            import traceback
            traceback.print_exc()
            if hasattr(self, 'discard_card_label'):
                try:
                    self.discard_card_label.destroy()
                except:
                    pass
            self.discard_card_label = tk.Label(
                parent_frame,
                text="Error loading discard pile",
                font=SMALL_FONT,
                bg=BACKGROUND_COLOR,
                fg=TEXT_COLOR,
                relief='flat',
                bd=0
            )
            self.discard_card_label.pack(pady=15)
        
    def display_host_player_hands(self, parent_frame):
        # displays the host's own hand and other players' hand sizes
        try:
            print(f"Host view: displaying {len(self.game.players)} players")
            
            # Find the host player (player 1)
            host_player_index = None
            for i, player in enumerate(self.game.players):
                if player.player_number == 1:
                    host_player_index = i
                    break
            
            for player_num in range(len(self.game.players)):
                # Create player frame with modern styling
                player_frame = tk.Frame(parent_frame, bg=BACKGROUND_COLOR, bd=2, relief='flat')
                player_frame.pack(fill='x', padx=10, pady=8)
                
                # Add subtle border effect
                border_frame = tk.Frame(player_frame, bg='#94D2E3', height=2)
                border_frame.pack(fill='x')
                
                # Player content frame
                player_content = tk.Frame(player_frame, bg=BACKGROUND_COLOR)
                player_content.pack(fill='x', padx=15, pady=12)
                
                # Player label
                player_name = self.game.players[player_num].name
                if player_num == host_player_index:
                    player_name = f"Your Hand ({player_name})"
                player_label = tk.Label(
                    player_content,
                    text=player_name,
                    font=LABEL_FONT,
                    bg=BACKGROUND_COLOR,
                    fg=TEXT_COLOR
                )
                player_label.pack(side='left', padx=10)
                
                # Hand size
                hand_size = len(self.game.players[player_num].hand)
                hand_size_label = tk.Label(
                    player_content,
                    text=f"{hand_size} cards",
                    font=SMALL_FONT,
                    bg=BACKGROUND_COLOR,
                    fg=TEXT_COLOR
                )
                hand_size_label.pack(side='left', padx=10)
                
                # Display cards only for the host's own hand
                if player_num == host_player_index:
                    # Show actual cards for host
                    cards_frame = tk.Frame(player_content, bg=BACKGROUND_COLOR)
                    cards_frame.pack(side='left', padx=10)
                    
                    for card in self.game.players[player_num].hand:
                        card_button = self.create_card_button(card, cards_frame)
                        card_button.pack(side='left', padx=2, pady=2)
                else:
                    # Show placeholders for other players' cards
                    placeholder_frame = tk.Frame(player_content, bg=BACKGROUND_COLOR)
                    placeholder_frame.pack(side='left', padx=10)
                    
                    for _ in range(min(hand_size, 5)):  # Show up to 5 card placeholders
                        placeholder = tk.Label(
                            placeholder_frame,
                            text="?",
                            font=SMALL_FONT,
                            bg='#E0E0E0',
                            fg='#666666',
                            width=3,
                            height=2,
                            relief='raised',
                            bd=1
                        )
                        placeholder.pack(side='left', padx=1)
 
        except Exception as e:
            print(f"Error displaying player hands: {e}")
            # Fallback display
            fallback_label = tk.Label(
                parent_frame,
                text="Error loading player hands",
                font=SMALL_FONT,
                bg=BACKGROUND_COLOR,
                fg=TEXT_COLOR
            )
            fallback_label.pack(pady=10)
                
    def display_client_player_hands(self, parent_frame, player_number):
        # displays the client's own hand and other players' hand sizes
        try:
            print(f"Client view: displaying hand for player {player_number}")
            
            # Show all players but only display cards for the client's own hand
            for player_num in range(len(self.game.players)):
                # Create player frame with modern styling
                player_frame = tk.Frame(parent_frame, bg=BACKGROUND_COLOR, bd=2, relief='flat')
                player_frame.pack(fill='x', padx=10, pady=8)
                
                # Add subtle border effect
                border_frame = tk.Frame(player_frame, bg='#94D2E3', height=2)
                border_frame.pack(fill='x')
                
                # Player content frame
                player_content = tk.Frame(player_frame, bg=BACKGROUND_COLOR)
                player_content.pack(fill='x', padx=15, pady=12)
                
                # Player label
                player_name = self.game.players[player_num].name
                if player_num + 1 == player_number:
                    player_name = f"Your Hand ({player_name})"
                player_label = tk.Label(
                    player_content,
                    text=player_name,
                    font=LABEL_FONT,
                    bg=BACKGROUND_COLOR,
                    fg=TEXT_COLOR
                )
                player_label.pack(side='left', padx=10)
                
                # Hand size
                if player_num + 1 == player_number:
                    # Show actual hand size for client
                    hand_size = len(self.client_hand)
                else:
                    # Show hand size from game state for other players
                    hand_size = len(self.game.players[player_num].hand)
                hand_size_label = tk.Label(
                    player_content,
                    text=f"{hand_size} cards",
                    font=SMALL_FONT,
                    bg=BACKGROUND_COLOR,
                    fg=TEXT_COLOR
                )
                hand_size_label.pack(side='left', padx=10)
                
                # Display cards only for the client's own hand
                if player_num + 1 == player_number and self.client_hand:
                    cards_frame = tk.Frame(player_content, bg=BACKGROUND_COLOR)
                    cards_frame.pack(side='left', padx=10)
                    
                    for i, card_data in enumerate(self.client_hand):
                        # Convert card data back to Card object
                        print(f"Creating card {i+1}: {card_data}")
                        # Filter out image-related fields that Card constructor doesn't accept
                        filtered_card_data = {k: v for k, v in card_data.items() if k in ['color', 'value', 'special']}
                        card = self.create_card_from_data(filtered_card_data)
                        card_button = self.create_card_button(card, cards_frame)
                        card_button.pack(side='left', padx=2, pady=2)
                else:
                    # Show placeholder for other players' cards
                    placeholder_frame = tk.Frame(player_content, bg=BACKGROUND_COLOR)
                    placeholder_frame.pack(side='left', padx=10)
                    
                    for _ in range(min(hand_size, 5)):  # Show up to 5 card placeholders
                        placeholder = tk.Label(
                            placeholder_frame,
                            text="?",
                            font=SMALL_FONT,
                            bg='#E0E0E0',
                            fg='#666666',
                            width=3,
                            height=2,
                            relief='raised',
                            bd=1
                        )
                        placeholder.pack(side='left', padx=1)
            
        except Exception as e:
            print(f"Error displaying client player hands: {e}")
            # Fallback display
            fallback_label = tk.Label(
                parent_frame,
                text="Error loading player hands",
                font=SMALL_FONT,
                bg=BACKGROUND_COLOR,
                fg=TEXT_COLOR
            )
            fallback_label.pack(pady=10)

    def get_player_name(self, player_num):
        # gets the name of the player
        return self.game.players[player_num].name

    def get_player_photo(self, player_num):
        # gets the photo of the player
        return self.game.players[player_num].photo
    
    def get_current_player_name(self):
        # gets the name of the current player
        if self.game.players and 0 <= self.current_player_index < len(self.game.players):
            return self.game.players[self.current_player_index].name
        return "No Player"
    
    def get_current_player(self):
        # gets the current player object
        if self.game.players and 0 <= self.current_player_index < len(self.game.players):
            return self.game.players[self.current_player_index]
        return None
    
    def update_current_player_display(self):
        # updates the current player display
        if hasattr(self, 'current_player_name_label') and self.current_player_name_label.winfo_exists():
            self.current_player_name_label.config(text=self.get_current_player_name())
    
    def next_player(self):
        # moves to the next player's turn
        if self.game.players:
            self.current_player_index = (self.current_player_index + 1) % len(self.game.players)
            self.update_current_player_display()
            print(f"Current player is now: {self.get_current_player_name()}")
    
    def set_current_player(self, player_index):
        # sets the current player by index
        if 0 <= player_index < len(self.game.players):
            self.current_player_index = player_index
            self.update_current_player_display()
            print(f"Current player set to: {self.get_current_player_name()}")
    
    def start_with_host(self):
        # ensures the game starts with the host as the current player
        # Find the host player (is_host = True)
        for i, player in enumerate(self.game.players):
            if player.is_host:
                self.set_current_player(i)
                print(f"Game started with host: {player.name}")
                return
        # If no host found, start with player 0
        self.set_current_player(0)
        print(f"Game started with first player: {self.get_current_player_name()}")
    
    def play_card(self, card):
        # handles playing a card
        current_player = self.get_current_player()
        if not current_player:
            print("No current player")
            return
        
        # Check if there's a pending move (client waiting for server confirmation)
        if not self.is_host and self.pending_move:
            print("Waiting for server to process previous move...")
            return
        
        # Check if it's the current player's turn
        is_current_turn = False
        if self.is_host:
            # Host: check if current player matches
            is_current_turn = (current_player.player_number == self.game.players[self.current_player_index].player_number)
        else:
            # Client: check if it's their turn (current_player_index is 0-based, player_number is 1-based)
            current_player_num = self.game.players[self.current_player_index].player_number if self.game.players else None
            is_current_turn = (self.client_player_number == current_player_num)
        
        if not is_current_turn:
            print(f"Not {current_player.name}'s turn")
            return
        
        # Check if card is in hand (different for host vs client)
        card_in_hand = False
        if self.is_host:
            card_in_hand = card in current_player.hand
        else:
            # Client: check in client_hand (handle both dict and Card objects)
            for c in self.client_hand:
                if isinstance(c, dict):
                    # It's a dictionary from JSON
                    if c.get('color') == card.color and c.get('value') == card.value:
                        card_in_hand = True
                        break
                else:
                    # It's a Card object
                    if c.color == card.color and c.value == card.value:
                        card_in_hand = True
                        break
        
        if not card_in_hand:
            print(f"Card not in {current_player.name}'s hand")
            return
        
        # If client, send move to server
        if not self.is_host and self.client_connection:
            import json
            # Set pending move flag to prevent multiple moves
            self.pending_move = True
            
            # Remove card from client_hand optimistically
            card_to_remove = None
            for c in self.client_hand:
                if isinstance(c, dict):
                    # It's a dictionary from JSON
                    if c.get('color') == card.color and c.get('value') == card.value:
                        card_to_remove = c
                        break
                else:
                    # It's a Card object
                    if c.color == card.color and c.value == card.value:
                        card_to_remove = c
                        break
            if card_to_remove:
                self.client_hand.remove(card_to_remove)
            
            move_message = {
                "type": "game_move",
                "move_type": "play_card",
                "card": {
                    "color": card.color,
                    "value": card.value,
                    "special": card.special
                },
                "player_number": self.client_player_number
            }
            self.client_connection.send_message(json.dumps(move_message))
            print(f"Sent play_card move to server")
            # Refresh display immediately to show card removed
            self.refresh_game_display()
            return  # Wait for server to broadcast update
        
        # Host: process the move locally and broadcast
        print(f"{current_player.name} plays: {card.color} {card.value}")
        # Remove card from player's hand
        current_player.hand.remove(card)
        # Add card to discard pile
        self.game.discard_pile.append(card)
        # Update discard pile display immediately
        if hasattr(self, 'discard_frame'):
            self.display_discard_pile(self.discard_frame)
        # Move to next player
        self.next_player()
        
        # Broadcast the move to all clients
        if self.server_connection:
            self.broadcast_game_state_update()
        
        # Refresh the entire game display to remove the played card
        self.refresh_game_display()
    
    def draw_card(self):
        # handles drawing a card from the deck
        current_player = self.get_current_player()
        if not current_player:
            print("No current player to draw card")
            return
        
        # Check if it's the current player's turn
        is_current_turn = False
        if self.is_host:
            is_current_turn = (current_player.player_number == self.game.players[self.current_player_index].player_number)
        else:
            # Client: check if it's their turn (current_player_index is 0-based, player_number is 1-based)
            current_player_num = self.game.players[self.current_player_index].player_number if self.game.players else None
            is_current_turn = (self.client_player_number == current_player_num)
        
        if not is_current_turn:
            print(f"Not {current_player.name}'s turn")
            return
        
        # If client, send move to server
        if not self.is_host and self.client_connection:
            import json
            # Set pending move flag to prevent multiple moves
            self.pending_move = True
            
            move_message = {
                "type": "game_move",
                "move_type": "draw_card",
                "player_number": self.client_player_number
            }
            self.client_connection.send_message(json.dumps(move_message))
            print(f"Sent draw_card move to server")
            return  # Wait for server to broadcast update
        
        # Host: process the move locally
        # Check if deck has cards
        if not self.game.deck:
            print("Deck is empty! Cannot draw card.")
            return
        
        # Draw a card from the deck
        drawn_card = self.game.deck.pop()
        current_player.hand.append(drawn_card)
        print(f"{current_player.name} drew a card: {drawn_card.color} {drawn_card.value}")
        
        # Broadcast the move to all clients
        if self.server_connection:
            self.broadcast_game_state_update()
        
        # Refresh the game display to show the new card
        self.refresh_game_display()
    
    def quit_game(self):
        # quits the game and returns to menu
        self.back_to_menu()

    def update_game_display(self):
        # updates the game display after a move
        # This method can be expanded to update cards, scores, etc.
        self.update_current_player_display()
    
    def refresh_game_display(self):
        # refreshes the game display by redrawing the hands area
        # This ensures that played cards are removed from the GUI
        try:
            if hasattr(self, 'hands_frame'):
                # Clear existing player hands (keep the label)
                for widget in self.hands_frame.winfo_children():
                    if isinstance(widget, tk.Frame):
                        widget.destroy()
                
                # Redraw player hands
                if self.is_host:
                    self.display_host_player_hands(self.hands_frame)
                else:
                    self.display_client_player_hands(self.hands_frame, self.client_player_number)
                
                print("Game display refreshed - played card removed from GUI")
        except Exception as e:
            print(f"Error refreshing game display: {e}")

    def display_players(self, parent_frame):
        # displays the actual players
        try:
            # Create a frame for each player
            for player_num in range(len(self.game.players)):
                # Create player frame with modern styling
                player_frame = tk.Frame(parent_frame, bg=BACKGROUND_COLOR, bd=2, relief='ridge')
                player_frame.pack(side='left', padx=10, pady=8)
                
                # Player content frame
                player_content = tk.Frame(player_frame, bg=BACKGROUND_COLOR)
                player_content.pack(side='left', padx=15, pady=12)
                
                # Player label
                player_label = tk.Label(
                    player_content,
                    text=self.get_player_name(player_num),
                    font=SMALL_FONT,
                    bg=BACKGROUND_COLOR,
                    fg=TEXT_COLOR
                )
                player_label.pack(side='top', padx=10)
                
                # Load and display player photo
                player = self.game.players[player_num]
                if player.photo_path and player.photo_path != "Player_Icons/Missing_Icon.png":
                    # Load the photo if it hasn't been loaded yet
                    if not player.photo:
                        player.load_photo()
                    
                    if player.photo:
                        player_photo = tk.Label(
                            player_content,
                            image=player.photo,
                            relief='flat',
                            bd=0,
                            bg=BACKGROUND_COLOR,
                            activebackground=BACKGROUND_COLOR
                        )
                        player_photo.pack(side='top', padx=10)
                    else:
                        # Show placeholder if photo failed to load
                        photo_placeholder = tk.Label(
                            player_content,
                            text="Photo",
                            font=SMALL_FONT,
                            bg=BACKGROUND_COLOR,
                            fg=TEXT_COLOR
                        )
                        photo_placeholder.pack(side='top', padx=10)
                else:
                    # Show placeholder for missing icon
                    photo_placeholder = tk.Label(
                        player_content,
                        text="No Photo",
                        font=SMALL_FONT,
                        bg=BACKGROUND_COLOR,
                        fg=TEXT_COLOR
                    )
                    photo_placeholder.pack(side='top', padx=10)

                # Hand size
                hand_size = len(self.game.players[player_num].hand)
                hand_size_label = tk.Label(
                    player_content,
                    text=f"{hand_size} cards",
                    font=SMALL_FONT,
                    bg=BACKGROUND_COLOR,
                    fg=TEXT_COLOR
                )
                hand_size_label.pack(side='top', padx=10)
                
        except Exception as e:
            print(f"Error displaying players: {e}")
            # Fallback display
            fallback_label = tk.Label(
                parent_frame,
                text="Error loading players",
                font=SMALL_FONT,
                bg=BACKGROUND_COLOR,
                fg=TEXT_COLOR
            )
            fallback_label.pack(pady=10)

    def create_card_button(self, card, parent):
        # creates a card button using the actual card image
        # Load the card image
        card_image = self.load_card_image(card)
        
        # Create button with image and modern styling
        button = tk.Button(parent,
                          image=card_image,
                          relief='flat',
                          bd=0,
                          bg=BACKGROUND_COLOR,
                          activebackground=BACKGROUND_COLOR,
                          cursor='hand2',
                          command=lambda: self.play_card(card))
        
        # Add hover effect
        button.bind('<Enter>', lambda e: self.add_card_hover_effect(button, card_image))
        button.bind('<Leave>', lambda e: button.config(image=card_image))
        
        return button
    
    def load_card_image(self, card):
        # loads and caches card image
        image_path = card.get_image_path()
        
        # Check if image is already cached
        if not hasattr(self, 'image_cache'):
            self.image_cache = {}
        
        if image_path in self.image_cache:
            return self.image_cache[image_path]
        
        try:
            # Load and resize the image
            image = Image.open(image_path)
            image = image.resize((CARD_WIDTH, CARD_HEIGHT), Image.Resampling.LANCZOS)
            
            # Create PhotoImage
            photo = ImageTk.PhotoImage(image)
            
            # Cache the image
            self.image_cache[image_path] = photo
            return photo
        except Exception as e:
            print(f"Error loading image {image_path}: {e}")
            # Return a placeholder if image fails to load
            return self.create_placeholder_image(card)
    
    def create_placeholder_image(self, card):
        # creates a placeholder image if card image fails to load
        # Create a simple colored rectangle as placeholder
        img = Image.new('RGB', (CARD_WIDTH, CARD_HEIGHT), (149, 165, 166))  # Gray color
        draw = ImageDraw.Draw(img)
        
        # Add text
        try:
            font = ImageFont.truetype("arial.ttf", 12)
        except:
            font = ImageFont.load_default()
        
        text = f"{card.color}\n{card.value}"
        draw.text((10, 50), text, fill='white', font=font)
        
        photo = ImageTk.PhotoImage(img)
        return photo
    
    def create_card_from_data(self, card_data):
        # converts card data dictionary back to Card object
        return Card(
            color=card_data.get('color'),
            value=card_data.get('value'),
            special=card_data.get('special')
        )
    
    def add_card_hover_effect(self, button, original_image):
        # adds hover effect to card button
        # For now, just keep the original image
        button.config(image=original_image)

    def broadcast_game_state_update(self):
        # broadcasts the current game state to all clients
        if not self.server_connection:
            return
        
        import json
        # Create game state update message
        game_state_message = {
            "type": "game_state_update",
            "game_state": {
                "players": [p.to_dict() for p in self.game.players],
                "discard_pile": [self.game.discard_pile[-1].__dict__] if self.game.discard_pile else [],
                "current_player_index": self.current_player_index,
                "deck_size": len(self.game.deck)
            }
        }
        self.server_connection.broadcast_message(game_state_message)
    
    def handle_client_move(self, move_data):
        # handles a game move from a client (called on host side)
        try:
            move_type = move_data.get("move_type")
            player_number = move_data.get("player_number")
            
            # Find the player
            player = None
            for p in self.game.players:
                if p.player_number == player_number:
                    player = p
                    break
            
            if not player:
                print(f"Player {player_number} not found")
                return
            
            # Check if it's this player's turn
            current_player = self.get_current_player()
            if not current_player or current_player.player_number != player_number:
                print(f"Not player {player_number}'s turn")
                return
            
            if move_type == "play_card":
                # Get the card data
                card_data = move_data.get("card", {})
                card_color = card_data.get("color")
                card_value = card_data.get("value")
                card_special = card_data.get("special")
                
                # Find the matching card in player's hand by comparing attributes
                card_to_play = None
                for hand_card in player.hand:
                    if (hand_card.color == card_color and 
                        hand_card.value == card_value and 
                        hand_card.special == card_special):
                        card_to_play = hand_card
                        break
                
                if not card_to_play:
                    print(f"Card not in player {player_number}'s hand: {card_color} {card_value}")
                    print(f"Player {player_number} hand has {len(player.hand)} cards")
                    # Print first few cards for debugging
                    if player.hand:
                        for i, c in enumerate(player.hand[:3]):
                            print(f"  Card {i}: {c.color} {c.value}")
                    return
                
                # Process the move
                print(f"{player.name} plays: {card_to_play.color} {card_to_play.value}")
                player.hand.remove(card_to_play)
                self.game.discard_pile.append(card_to_play)
                # Update discard pile display immediately
                if hasattr(self, 'discard_frame'):
                    self.display_discard_pile(self.discard_frame)
                self.next_player()
                
            elif move_type == "draw_card":
                # Check if deck has cards
                if not self.game.deck:
                    print("Deck is empty! Cannot draw card.")
                    return
                
                # Draw a card
                drawn_card = self.game.deck.pop()
                player.hand.append(drawn_card)
                print(f"{player.name} drew a card: {drawn_card.color} {drawn_card.value}")
                # Note: Drawing a card doesn't automatically end the turn in UNO
                # The player can still play a card or end their turn
                # For now, we'll move to next player after drawing
                self.next_player()
                
                # Send the drawn card specifically to this client
                if self.server_connection:
                    import json
                    # Find the client connection for this player
                    for conn, addr, p_num in self.server_connection.connected_players:
                        if p_num == player_number:
                            card_message = {
                                "type": "card_drawn",
                                "card": drawn_card.__dict__,
                                "player_number": player_number
                            }
                            try:
                                conn.send(json.dumps(card_message).encode())
                                print(f"Sent drawn card to client {addr}")
                            except Exception as e:
                                print(f"Error sending drawn card: {e}")
                            break
            
            # Broadcast the updated game state
            self.broadcast_game_state_update()
            
            # Refresh the display
            self.refresh_game_display()
            
        except Exception as e:
            print(f"Error handling client move: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_card_drawn(self, card_data):
        # handles a card drawn message (for clients)
        try:
            from game_logic import Card
            # Clear pending move flag when we receive a drawn card
            self.pending_move = False
            
            card_info = card_data.get("card", {})
            filtered_card_data = {k: v for k, v in card_info.items() if k in ['color', 'value', 'special']}
            drawn_card = Card(**filtered_card_data)
            self.client_hand.append(drawn_card)
            print(f"Added drawn card to client hand: {drawn_card.color} {drawn_card.value}")
            self.refresh_game_display()
        except Exception as e:
            print(f"Error handling card drawn: {e}")
            import traceback
            traceback.print_exc()
    
    def handle_game_state_update(self, game_state_data):
        # handles incoming game state update from server
        try:
            # game_state_data is the game_state dict directly (not wrapped)
            game_state = game_state_data if isinstance(game_state_data, dict) else {}
            
            # Clear pending move flag when we receive a game state update
            self.pending_move = False
            
            # Update current player index
            new_current_player_index = game_state.get("current_player_index", 0)
            if new_current_player_index != self.current_player_index:
                self.current_player_index = new_current_player_index
                self.update_current_player_display()
            
            # Update discard pile
            discard_pile_data = game_state.get("discard_pile", [])
            if discard_pile_data:
                from game_logic import Card
                filtered_card_data = {k: v for k, v in discard_pile_data[0].items() if k in ['color', 'value', 'special']}
                new_discard_card = Card(**filtered_card_data)
                # Check if discard pile needs updating
                needs_update = False
                if not self.game.discard_pile:
                    needs_update = True
                else:
                    # Compare the top card
                    top_card = self.game.discard_pile[-1]
                    if (top_card.color != new_discard_card.color or 
                        top_card.value != new_discard_card.value or 
                        top_card.special != new_discard_card.special):
                        needs_update = True
                
                if needs_update:
                    self.game.discard_pile = [new_discard_card]
                    # Update discard pile display using stored reference
                    if hasattr(self, 'discard_frame'):
                        self.display_discard_pile(self.discard_frame)
            
            # Update player hand sizes (for non-client players)
            players_data = game_state.get("players", [])
            for player_data in players_data:
                player_num = player_data.get("player_number", 0)
                hand_size = player_data.get("hand_size", 0)
                # Update the corresponding player's hand size in game.players
                for player in self.game.players:
                    if player.player_number == player_num:
                        # Update hand size (but don't modify actual cards for other players)
                        if player_num != self.client_player_number:
                            # For other players, just update the size
                            player.hand = [None] * hand_size
                        break
            
            # Refresh the display
            self.refresh_game_display()
            print(f"Game state updated - current player: {self.get_current_player_name()}")
        except Exception as e:
            print(f"Error handling game state update: {e}")
            import traceback
            traceback.print_exc()

    def back_to_menu(self):
        # returns to the main menu
        self.back_callback()
