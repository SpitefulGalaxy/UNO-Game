"""
Network communication classes for Online One Game
Contains Server Connection and Client Connection 
In charge of making the Server talk to the clients and the clients talk to the server
"""

import socket
import threading
import time
import json
from game_logic import Player
from config import lock, current_player_count


class ServerConnection:
    # creates the server connection object
    
    def __init__(self, gui_callback=None):
        self.server_socket = None
        self.server_thread = None
        self.server_running = False
        self.connected_players = []
        self.gui_callback = gui_callback  # Callback to update GUI
        self.game_players = []  # List of Player objects for the game
        self.game_started = False  # Track if game has started

    def start_server(self, host='0.0.0.0', port=5050):
        # starts the server in a separate thread
        # sets the server running to true
        self.server_running = True
        # starts the server in a separate thread
        self.server_thread = threading.Thread(target=self.run_server, args=(host, port), daemon=True)
        self.server_thread.start()
        
    def run_server(self, host, port):
        # runs the server
        # tries to start the server
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((host, port))
            self.server_socket.listen()
            
            # updates the status in the GUI thread
            if self.gui_callback:
                self.gui_callback("status", f"Server Status: Running on port {port}")
            
            print(f"Server started on port {port}. Waiting for players...")
            
            # starts the keep-alive broadcast thread
            keepalive_thread = threading.Thread(target=self.keepalive_broadcast, daemon=True)
            keepalive_thread.start()
            
            # keeps the server running and accepts multiple connections
            while self.server_running:
                try:
                    conn, addr = self.server_socket.accept()
                    print(f"Player connected from {addr}")
                    
                    # enables the keep-alive on the socket
                    conn.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
                    
                    # assigns a player number to this client
                    player_number = self.assign_player_number()
                    print(f"Assigned player number {player_number} to client {addr}")
                    
                    # adds the player to the connected list with their player number
                    self.connected_players.append((conn, addr, player_number))
                    
                    # updates the player count in the GUI thread
                    if self.gui_callback:
                        self.gui_callback("player_count", len(self.connected_players))
                    
                    # handles messages from the client in a separate thread
                    client_thread = threading.Thread(
                        target=self.handle_client, 
                        args=(conn, addr), 
                        daemon=True
                    )
                    client_thread.start()
                    
                except OSError:
                    # the server socket was closed
                    break
                    
        except Exception as e:
            print(f"Server error: {e}")
            if self.gui_callback:
                self.gui_callback("status", f"Server Status: Error - {e}")
    
    def handle_client(self, conn, addr):
        # handles the client connection and messages
        # sends the welcome message and player number to the client
        try:
            # Get the player number for this client
            player_number = None
            for conn_check, addr_check, p_num in self.connected_players:
                if addr_check == addr:
                    player_number = p_num
                    break
            
            if player_number:
                welcome_msg = f"Welcome to UNO! You are Player {player_number}"
                conn.send(welcome_msg.encode())
            else:
                conn.send(b"Welcome to UNO!")
            
            # handles messages from the client
            while self.server_running:
                data = conn.recv(1024)
                # if the client is disconnected, break the loop
                if not data:
                    print(f"Player {addr} disconnected")
                    break
                
                # gets the message from the client
                msg = data.decode().strip()
                print(f"{addr} says: {msg}")
                
                # handles the PONG response to the server PING
                if msg == "PONG":
                    print(f"Received PONG from {addr}")
                    continue
                
                # Handle JSON messages from clients
                try:
                    message_data = json.loads(msg)
                    if message_data.get("type") == "player_info":
                        # Handle player info from host or client
                        player_data = message_data.get("player", {})
                        player = Player.from_dict(player_data)
                        
                        # Add/update player in the game
                        self.add_game_player(player)
                        
                        # Notify the host GUI
                        if self.gui_callback:
                            self.gui_callback("update_player", {
                                "player_number": player.player_number,
                                "icon_path": player.photo_path,
                                "player_name": player.name
                            })
                            
                    elif message_data.get("type") == "game_move":
                        # Handle game move from client
                        move_type = message_data.get("move_type")
                        player_number = message_data.get("player_number")
                        print(f"Received game move: {move_type} from player {player_number}")
                        
                        # Forward the move to the host GUI via callback
                        if self.gui_callback:
                            self.gui_callback("game_move", message_data)
                        else:
                            print("No GUI callback available for game move")
                            
                    elif message_data.get("type") in ["host", "client"]:
                        # support for old message format just in case we need to revert to it
                        print(f"Legacy {message_data.get('type')} info from {addr}")
                        # Convert to new Player object format
                        player = Player(
                            name=message_data.get("name", "Player"),
                            photo_path=message_data.get("photo_path", "Player_Icons/Missing_Icon.png"),
                            player_number=message_data.get("player_number", 2)
                        )
                        player.is_host = (message_data.get("type") == "host")
                        
                        self.add_game_player(player)
                        
                    else:
                        print("Old message detector cant recognize new message types")
                except json.JSONDecodeError:
                    # Not JSON - echo back as plain text
                    conn.send(f"Server received: {msg}".encode())
                
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError, OSError) as e:
            print(f"Player {addr} connection dropped: {e}")
        finally:
            # Remove player from connected list
            self.connected_players = [(c, a, p) for c, a, p in self.connected_players if a != addr]
            # Update player count in GUI thread
            if self.gui_callback:
                self.gui_callback("player_count", len(self.connected_players))
            conn.close()
            print(f"Closed connection to {addr}")

    def assign_player_number(self):
        # assigns the next available player number to a new client
        # Host is always player 1, clients start from player 2
        global current_player_count
        with lock:  # Thread-safe access
            current_player_count += 1
            return current_player_count + 1  # Clients start from player 2

    def keepalive_broadcast(self):
        # broadcasts the keepalive packet to all clients
        # sends the keepalive packet every 30 seconds
        while self.server_running:
            time.sleep(30)
            # If the server is not running, break the loop
            if not self.server_running:
                break
            # finds all the disconnected clients
                
            dead_clients = []
            # sends the keepalive packet to all clients
            for conn, addr, player_number in self.connected_players:
                try:
                    conn.send(b"PING")  # Small packet to keep connection alive
                except (BrokenPipeError, ConnectionResetError, OSError) as e:
                    dead_clients.append((conn, addr, player_number))
            
            # Remove dead clients
            for conn, addr, player_number in dead_clients:
                print(f"Removing disconnected client {addr}")
                self.connected_players.remove((conn, addr, player_number))
                try:
                    conn.close()
                except:
                    pass
                
                # Update player count in GUI thread
                if self.gui_callback:
                    self.gui_callback("player_count", len(self.connected_players))

    def broadcast_message(self, message):
        # broadcasts a JSON message to all clients
        # converts the message to a json object if a dict is passed
        if isinstance(message, dict):
            message = json.dumps(message)

        # sends the message to all clients
        for conn, addr, player_number in self.connected_players:
            try:
                conn.send(message.encode())
            except Exception as e:
                print(f"Error sending to {addr}: {e}")
        # prints the message that was broadcasted to all clients
        print(f"Broadcasted message to all clients: {message}")

    def stop_server(self):
        # stops the server and closes all client connections
        self.server_running = False
        if self.server_socket:
            self.server_socket.close()
        # Close all client connections
        for conn, addr, player_number in self.connected_players:
            try:
                conn.close()
            except:
                pass
        self.connected_players.clear()
        print("Server stopped and all clients disconnected")
    
    def get_connected_count(self):
        # gets the number of connected players
        # returns the number of connected players
        return len(self.connected_players)
    
    def add_game_player(self, player):
        # adds a Player object to the game
        # Check if player already exists (by player_number)
        for i, existing_player in enumerate(self.game_players):
            if existing_player.player_number == player.player_number:
                self.game_players[i] = player  # Update existing player
                print(f"Updated player: {player.name} (Player {player.player_number})")
                # Broadcast updated player list to all clients
                self.broadcast_player_list()
                return
        
        # Add new player
        self.game_players.append(player)
        print(f"Added player: {player.name} (Player {player.player_number})")
        
        # Broadcast updated player list to all clients
        self.broadcast_player_list()
    
    def remove_game_player(self, player_number):
        # removes a player from the game by player number
        self.game_players = [p for p in self.game_players if p.player_number != player_number]
        print(f"Removed player {player_number}")
        
        # Broadcast updated player list to all clients
        self.broadcast_player_list()
    
    def broadcast_player_list(self):
        # broadcasts the current list of Player objects to all clients
        if not self.game_players:
            return
            
        # Convert players to dictionaries for JSON serialization
        players_data = [player.to_dict() for player in self.game_players]
        
        message = {
            "type": "player_list",
            "players": players_data
        }
        
        self.broadcast_message(message)
    
    def start_game(self, game_instance):
        # starts the game and sets the game_started flag
        self.game_started = True
        print("Game started on server")
        
        # Broadcast game start to all clients
        self.broadcast_game_start(game_instance)
    
    def broadcast_game_start(self, game_instance):
        # broadcasts game start message to all clients with their specific hands
        if not self.connected_players:
            print("No connected clients to broadcast to")
            return
        
        print(f"Broadcasting game start to {len(self.connected_players)} clients")
        
        # Create game start message for each client
        for conn, addr, player_number in self.connected_players:
            try:
                # Find the player corresponding to this client
                client_player = None
                for player in game_instance.players:
                    if player.player_number == player_number:
                        client_player = player
                        break
                
                if client_player:
                    # Create game start message with this client's hand
                    game_start_message = {
                        "type": "game_start",
                        "game_state": {
                            "players": [p.to_dict() for p in game_instance.players],
                            "discard_pile": [game_instance.discard_pile[-1].__dict__] if game_instance.discard_pile else [],
                            "current_player": 0,  # Host starts
                            "deck_size": len(game_instance.deck)
                        },
                        "client_hand": [card.__dict__ for card in client_player.hand],
                        "client_player_number": client_player.player_number
                    }
                    
                    message = json.dumps(game_start_message)
                    conn.send(message.encode())
                    print(f"Sent game start to client {addr} (Player {client_player.player_number})")
                else:
                    print(f"No player found for client {addr}")
                    
            except Exception as e:
                print(f"Error sending game start to client {addr}: {e}")


class ClientConnection:
    # creates the client connection object
    
    def __init__(self, gui_callback=None):
        self.client_socket = None
        self.connected = False
        self.gui_callback = gui_callback  # Callback to update GUI
        self.game_players = []  # List of Player objects received from server
        self.message_buffer = ""  # Buffer for partial messages
        self.player_number = None  # This client's player number
        
    def connect_to_server(self, server_ip, port=5050):
        # connects the client to the server
        # tries to connect to the server
        try:
            # Create the client connection
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((server_ip, port))
            
            # Receive welcome message and extract player number
            welcome_msg = self.client_socket.recv(1024).decode()
            print(f"Server says: {welcome_msg}")
            
            # Extract player number from welcome message
            if "You are Player" in welcome_msg:
                try:
                    self.player_number = int(welcome_msg.split("You are Player ")[1])
                    print(f"Assigned player number: {self.player_number}")
                except:
                    self.player_number = 2  # Default fallback
            else:
                self.player_number = 2  # Default fallback
            
            self.connected = True
            
            # Start listening for server messages in a separate thread
            self.start_client_listener()
            
            if self.gui_callback:
                self.gui_callback("connected", f"Connected to server!\nServer: {welcome_msg}")
            
            return True
            
        except Exception as e:
            if self.gui_callback:
                self.gui_callback("error", f"Could not connect to server: {e}")
            return False
    
    def start_client_listener(self):
        # starts the client listener
        # listens for messages from the server
        def listen():
            while self.connected:
                try:
                    msg = self.client_socket.recv(1024).decode()
                    if not msg:
                        print("Server disconnected")
                        self.connected = False
                        break
                    
                    if msg == "PING":
                        # Respond to server PING with PONG
                        self.client_socket.send(b"PONG")
                    else:
                        # Add to message buffer
                        self.message_buffer += msg
                        
                        # Try to process complete JSON messages
                        self.process_complete_messages()
                        
                except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError, OSError) as e:
                    print(f"Connection lost: {e}")
                    self.connected = False
                    break
                except Exception as e:
                    print(f"Client listener error: {e}")
                    self.connected = False
                    break
        
        # Start listener in separate thread
        listener_thread = threading.Thread(target=listen, daemon=True)
        listener_thread.start()
    
    def process_complete_messages(self):
        # processes complete JSON messages from the buffer
        while True:
            # Look for complete JSON objects
            try:
                # Find the end of a complete JSON object
                brace_count = 0
                json_end = -1
                
                for i, char in enumerate(self.message_buffer):
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            json_end = i
                            break
                
                if json_end == -1:
                    # No complete JSON object found
                    break
                
                # Extract the complete JSON message
                complete_msg = self.message_buffer[:json_end + 1]
                self.message_buffer = self.message_buffer[json_end + 1:]
                
                # Process the complete message
                self.handle_broadcast_message(complete_msg)
                print(f"Server message received: {complete_msg}")
                
            except Exception as e:
                print(f"Error processing message: {e}")
                # Clear buffer on error
                self.message_buffer = ""
                break
    
    def send_message(self, message):
        # sends a message to the server
        if self.connected and self.client_socket:
            try:
                self.client_socket.send(message.encode())
                return True
            except Exception as e:
                print(f"Error sending message: {e}")
                return False
        return False
    
    def disconnect(self):
        # disconnects the client from the server
        self.connected = False
        if self.client_socket:
            try:
                self.client_socket.close()
                print("Client connection closed")
            except:
                pass
            self.client_socket = None
    
    def handle_broadcast_message(self, msg):
        # handles a single broadcast message from the server
        try:
            # Try to parse as JSON
            broadcast_data = json.loads(msg)
            
            # Handle different message types
            if broadcast_data.get("type") == "player_list":
                # Handle updated player list from server
                players_data = broadcast_data.get("players", [])
                self.game_players = [Player.from_dict(player_data) for player_data in players_data]
                
                print(f"Received player list with {len(self.game_players)} players:")
                for player in self.game_players:
                    print(f"  * {player.name} (Player {player.player_number})")
                
                # Update the client UI with all players
                if self.gui_callback:
                    self.gui_callback("update_player_list", self.game_players)
                else:
                    print("GUI callback not available")
                    
            elif broadcast_data.get("type") == "game_start":
                # Handle game start message from server
                print("Received game start message from server!")
                game_state = broadcast_data.get("game_state", {})
                client_hand = broadcast_data.get("client_hand", [])
                client_player_number = broadcast_data.get("client_player_number", 2)
                
                print(f"Client hand: {len(client_hand)} cards")
                print(f"Client player number: {client_player_number}")
                
                # Update the client UI to start the game
                if self.gui_callback:
                    self.gui_callback("start_game", {
                        "game_state": game_state,
                        "client_hand": client_hand,
                        "client_player_number": client_player_number
                    })
                else:
                    print("GUI callback not available")
                    
            elif broadcast_data.get("type") == "game_state_update":
                # Handle game state update from server
                print("Received game state update from server!")
                game_state = broadcast_data.get("game_state", {})
                
                # Forward to GUI callback
                if self.gui_callback:
                    self.gui_callback("game_state_update", game_state)
                else:
                    print("GUI callback not available for game state update")
                    
            elif broadcast_data.get("type") == "card_drawn":
                # Handle card drawn message (sent specifically to the client who drew)
                print("Received card drawn message!")
                card_data = broadcast_data.get("card", {})
                player_number = broadcast_data.get("player_number")
                
                # Forward to GUI callback
                if self.gui_callback:
                    self.gui_callback("card_drawn", {
                        "card": card_data,
                        "player_number": player_number
                    })
                else:
                    print("GUI callback not available for card drawn")
                    
            elif broadcast_data.get("type") == "player_info":
                # Handle player info message from server
                player_data = broadcast_data.get("player", {})
                player = Player.from_dict(player_data)
                
                print(f"Received player info: {player.name} (Player {player.player_number})")
                
                # Update the client UI with player info
                if self.gui_callback:
                    self.gui_callback("update_player", {
                        "player_number": player.player_number,
                        "icon_path": player.photo_path,
                        "player_name": player.name
                    })
                else:
                    print("GUI callback not available")
                    
            elif broadcast_data.get("type") == "host":
                # Legacy support for host info
                name = broadcast_data["name"]
                photo_path = broadcast_data["photo_path"]
                print(f"Legacy host info received: {name}, {photo_path}")

                # Update the client UI with the host info (host = player 1)
                if self.gui_callback:
                    self.gui_callback("update_player", {
                        "player_number": 1,
                        "icon_path": photo_path,
                        "player_name": name
                    })
                else:
                    print("GUI callback not available")

            elif broadcast_data.get("type") == "client":
                # Legacy support for client info
                name = broadcast_data["name"]
                photo_path = broadcast_data["photo_path"]
                player_number = broadcast_data.get("player_number", 2)  # Default to slot 2
                print(f"Legacy client info received: {name}, {photo_path}, slot {player_number}")

                # Update the client UI with the client info
                if self.gui_callback:
                    self.gui_callback("update_player", {
                        "player_number": player_number,
                        "icon_path": photo_path,
                        "player_name": name
                    })
                else:
                    print("GUI callback not available")

            else:
                print(f"Unknown message type: {broadcast_data}")

        except json.JSONDecodeError:
            # Not JSON — just print as plain text
            print(f"Non-JSON message received: {msg}")
        except Exception as e:
            print(f"Error handling broadcast message: {e}")

    def is_connected(self):
        # checks if the client is connected
        return self.connected
