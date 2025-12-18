"""
Game logic for Online One Game
Contains Card, Player, and Game classes
"""

import random
from PIL import Image, ImageTk, ImageDraw, ImageFont

# creates card objects with a color, value, and special
# special means wild and wild draw 4 cards
class Card:
    
    def __init__(self, color, value, special=None):
        self.color = color
        self.value = value
        self.special = special
        self.image = None
        self.image_path = None

    def get_image_path(self):
        # gets the file path for the card's image
        if self.image_path:
            return self.image_path
        
        # maps the color to the folder name
        color_map = {
            'Pink': 'Pink',
            'Light Blue': 'LBlue',
            'Purple': 'Purple',
            'Dark Blue': 'DBlue',
            'Wild': 'wild'
        }

        # gets the folder name for the card image
        folder_name = color_map.get(self.color, 'Pink')

        # wild cards arent in a folder they are just in the main folder for cards
        if self.color == 'Wild':  # Wild cards
            if self.value == 'wild':
                return 'Cards/Wild.png'
            elif self.value == 'wild_draw4':
                return 'Cards/Wild_Plus_Four.png'  # Using same image for both wild cards
        else:
            # Map values to image names
            if self.value == 'skip':
                value_name = 'Skip'
            elif self.value == 'reverse':
                value_name = 'Reverse'
            elif self.value == 'draw2':
                value_name = 'Plus_Two'
            else:
                # Convert numbers to spelled-out names (thats the name that show up on the card images)
                number_names = {
                    1: 'One', 2: 'Two', 3: 'Three', 4: 'Four',
                    5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine'
                }
                # gets the number part of the name of the card
                value_name = number_names.get(self.value, str(self.value).title())
        
        # actually gives the path to the card image
        return f'Cards/{folder_name}_Cards/{folder_name}_{value_name}.png'


class Player:
    # creates player objects with a name, photo path, player number, hand, photo, and is host
    
    def __init__(self, name="Player", photo_path="Player_Icons/Missing_Icon.png", player_number=1):
        self.name = name
        self.photo_path = photo_path
        self.player_number = player_number
        self.hand = []  # List of cards
        self.photo = None  # Will store the loaded photo image
        self.is_host = False  # Track if this player is the host
        
    def load_photo(self):
        # loads the player's photo image
        if self.photo_path:
            try:
                from PIL import Image, ImageTk
                photo_image = Image.open(self.photo_path)
                photo_image = photo_image.resize((50, 50), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(photo_image)
                return self.photo
            except Exception as e:
                print(f"Error loading photo for {self.name}: {e}")
                self.photo = None
                return None
        else:
            print(f"No photo path for {self.name}")
            return None
    
    def to_dict(self):
        # converts player to dictionary for JSON serialization
        return {
            'name': self.name,
            'photo_path': self.photo_path,
            'player_number': self.player_number,
            'is_host': self.is_host,
            'hand_size': len(self.hand)  # Don't serialize actual cards for network efficiency
        }
    
    @classmethod
    def from_dict(cls, data):
        # creates player from dictionary
        player = cls(
            name=data.get('name', 'Player'),
            photo_path=data.get('photo_path', 'Player_Icons/Missing_Icon.png'),
            player_number=data.get('player_number', 1)
        )
        player.is_host = data.get('is_host', False)
        return player


class Game:
    # creates game objects with players, current player, direction, deck, and discard pile
    
    def __init__(self):
        self.players = []  # Will store Player objects
        # the player that is currently playing (starts with player 1 or the host)
        self.current_player = 0
        # 1 for clockwise, -1 for counterclockwise (matters for reverse cards and whos up next)
        self.direction = 1
        # the pile of cards that have not been played
        self.deck = []
        # the pile of cards that have been played
        self.discard_pile = []
        # define the colors for Uno cards
        self.colors = ['Pink', 'Light Blue', 'Purple', 'Dark Blue']

    def create_deck(self):
        # creates a shuffled deck
        # creates an empty deck
        self.deck = []

        # 4 colors in uno 
        for color in self.colors:
            # Two of each 1-9 for each color
            for value in range(1, 10):
                self.deck.append(Card(color, value))
                self.deck.append(Card(color, value))

            """ Holding all the special cards for now till i add the functionality to the game

            for special in ['skip', 'reverse', 'draw2']:
                self.deck.append(Card(color, special))
                self.deck.append(Card(color, special))
        # 4 wild cards in uno of wild and wild draw 4
        for _ in range(4):
            self.deck.append(Card('Wild', 'wild'))
            self.deck.append(Card('Wild', 'wild_draw4'))

            """
        # shuffles the deck
        random.shuffle(self.deck)

    def deal_cards(self, players_list=None, cards_per_player=7):
        # deals cards to players
        # Use provided players list or create default players
        if players_list:
            self.players = players_list
        else:
            # creates Player objects for each player
            self.players = []
            for i in range(4):  # Default to 4 players
                player = Player(name=f"Player {i+1}", player_number=i+1)
                self.players.append(player)
        
        # deals cards to each player
        for i in range(cards_per_player):
            for player in range(len(self.players)):
                # if the deck is not empty, deal a card to the player
                if self.deck:
                    self.players[player].hand.append(self.deck.pop())

    def start_game(self):
        # starts a new game
        # creates the deck and deals the cards
        self.create_deck()
        self.deal_cards()
        self.discard_pile.append(self.deck.pop())
