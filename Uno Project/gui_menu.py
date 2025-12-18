"""
Main menu GUI for Online One Game
Contains MenuGUI
TODO:
    NEED TO ADD RULES GUI OR FUNCTIONALITY TO THE RULES BUTTON: DONE I have turned it into a credits screen and its fully working
"""

import tkinter as tk
from PIL import Image, ImageTk
from config import *


class MenuGUI:
    # creates main menu interface
    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.attributes('-fullscreen', True)
        self.root.minsize(1280, 720)
        self.max_logo_size = 700
        self.logo_label = None  # Store reference to logo label
        self.current_gui = None  # Track current GUI
        self.root.configure(bg=BACKGROUND_COLOR)

        Title_Frame = tk.Label(self.root, bg=BACKGROUND_COLOR, text="ONLINE ONE", fg=TEXT_COLOR, font=TITLE_FONT)
        Title_Frame.place(x=50, y=50)
        
        # Load and display the logo
        self.display_logo(self.max_logo_size)
        
        # Bind escape key to exit fullscreen
        self.root.bind('<Escape>', self.exit_fullscreen)

        self.create_menu_widgets()

    def display_logo(self, max_size):
        # loads and displays the logo
        try:
            logo_image = Image.open('Cards/Logo.png')
            
            # Get original dimensions
            original_width, original_height = logo_image.size
            
            # Calculate aspect ratio
            aspect_ratio = original_width / original_height
            
            # Calculate new dimensions while maintaining aspect ratio
            if original_width > original_height:
                # Image is wider than tall
                new_width = max_size
                new_height = int(max_size / aspect_ratio)
            else:
                # Image is taller than wide or square
                new_height = max_size
                new_width = int(max_size * aspect_ratio)
            
            # Resize the logo while maintaining aspect ratio
            logo_image = logo_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(logo_image)
            
            # Update existing label or create new one
            if self.logo_label:
                # Update existing label
                self.logo_label.configure(image=self.logo_photo)
            else:
                # Create a new label for the logo and place it on the middle right
                self.logo_label = tk.Label(self.root, image=self.logo_photo, bg=BACKGROUND_COLOR)
                self.logo_label.place(relx=0.7, rely=0.5, anchor='center')  # Middle right position
        except FileNotFoundError:
            print("Logo.png not found in Cards folder")
        except Exception as e:
            print(f"Error loading logo: {e}")

    def exit_fullscreen(self, event=None):
        # exits fullscreen and sets the window to 1200x900 and centers it on the screen and resets the logo size to 300
        self.root.attributes('-fullscreen', False)
        self.root.geometry(DEFAULT_WINDOW_SIZE)
        self.center_window()  # centers the window on the screen
        self.max_logo_size = 300  # resets the logo size to 300 when exiting fullscreen
        self.display_logo(self.max_logo_size)  # displays the logo at the new size

    def center_window(self):
        # centers the window on the screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def create_menu_widgets(self):
        # creates the menu widgets
        # Create a frame under the title on the left side
        self.menu_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR, bd=0)
        self.menu_frame.place(x=50, y=250, width=400, height=600)
        
        # Add a button that looks like plain text, left-aligned
        Host_button = tk.Button(
            self.menu_frame, 
            text="Host Game", 
            font=MENU_FONT, 
            bg=BACKGROUND_COLOR,  # Match frame background
            fg=TEXT_COLOR,  # Text color
            relief='flat',  # No border
            bd=0,  # No border width
            padx=2,  # Reduced left padding
            pady=0,  # Vertical padding
            cursor='hand2',  # Hand cursor on hover
            anchor='w',  # Left align text within button
            justify='left',  # Left justify text
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR
        )
        Host_button.pack(anchor='w', pady=5)  # Pack to the left side of frame
        Host_button.bind('<Button-1>', self.on_host_click)  # Bind click event
        
        # Add a button that looks like plain text, left-aligned
        Join_button = tk.Button(
            self.menu_frame, 
            text="Join Game", 
            font=MENU_FONT, 
            bg=BACKGROUND_COLOR,  # Match frame background
            fg=TEXT_COLOR,  # Text color
            relief='flat',  # No border
            bd=0,  # No border width
            padx=2,  # Reduced left padding
            pady=-100,  # Vertical padding
            cursor='hand2',  # Hand cursor on hover
            anchor='w',  # Left align text within button
            justify='left',  # Left justify text
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR
        )
        Join_button.pack(anchor='w', pady=5)  # Pack to the left side of frame
        Join_button.bind('<Button-1>', self.on_join_click)

        Credits_button = tk.Button(
            self.menu_frame, 
            text="Credits", 
            font=MENU_FONT, 
            bg=BACKGROUND_COLOR,  # Match frame background
            fg=TEXT_COLOR,  # Text color
            relief='flat',  # No border
            bd=0,  # No border width
            padx=2,  # Reduced left padding
            pady=-10,  # Vertical padding
            cursor='hand2',  # Hand cursor on hover
            anchor='w',  # Left align text within button
            justify='left',  # Left justify text
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR,
            command=self.show_credits
        )
        Credits_button.pack(anchor='w', pady=5)  # Pack to the left side of frame

        Quit_button = tk.Button(
            self.menu_frame, 
            text="Quit", 
            font=MENU_FONT, 
            bg=BACKGROUND_COLOR,  # Match frame background
            fg=TEXT_COLOR,  # Text color
            relief='flat',  # No border
            bd=0,  # No border width
            padx=2,  # Reduced left padding
            pady=-10,  # Vertical padding
            cursor='hand2',  # Hand cursor on hover
            anchor='w',  # Left align text within button
            justify='left',  # Left justify text
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR,
            command=self.root.quit
        )
        Quit_button.pack(anchor='w', pady=5)  # Pack to the left side of frame

    def on_host_click(self, event):
        # handles host button click - switch to hosting GUI
        # Import here to avoid circular imports
        from gui_hosting import HostingGUI
        
        # Clear the main window content
        self.clear_main_window()
        
        # Update window title
        self.root.title("Host Game - Game Code")
        
        # Create the hosting GUI
        self.current_gui = HostingGUI(self.root, self.back_to_menu, self)

        # Bind window close event to cleanup
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_join_click(self, event):
        # handles join button click - switch to joining GUI
        # Import here to avoid circular imports
        from gui_join import JoinGUI
        
        # Clear the main window content
        self.clear_main_window()
        
        # Update window title
        self.root.title("Join Game")
        
        # Create the joining GUI
        self.current_gui = JoinGUI(self.root, self.back_to_menu)
        
        # Bind window close event to cleanup
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def clear_main_window(self):
        # clears all widgets from the main window
        for widget in self.root.winfo_children():
            widget.destroy()

    def back_to_menu(self):
        # returns to the main menu
        # Clear the current content
        self.clear_main_window()
        
        # Clear current GUI reference
        self.current_gui = None
        
        # Restore the main menu
        self.root.title(WINDOW_TITLE)
        
        # Recreate the title
        title_frame = tk.Label(self.root, bg=BACKGROUND_COLOR, text="ONLINE ONE", fg=TEXT_COLOR, font=TITLE_FONT)
        title_frame.place(x=50, y=50)
        
        # Recreate the menu widgets
        self.create_menu_widgets()
        
        # Reset logo label reference and recreate the logo
        self.logo_label = None
        self.display_logo(self.max_logo_size)
    
    def show_credits(self):
        # displays a simple credits screen
        self.clear_main_window()
        self.root.title("Credits")
        
        credits_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        credits_frame.pack(expand=True, fill='both')
        
        header = tk.Label(
            credits_frame,
            text="Credits",
            font=('Trebuchet MS', 100, 'bold'),
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR
        )
        header.pack(pady=(80, 40))
        
        for name in ["Cianna", "(Programming)", "Ante", "(Music)"]:
            name_label = tk.Label(
                credits_frame,
                text=name,
                font=('Trebuchet MS', 48),
                bg=BACKGROUND_COLOR,
                fg=TEXT_COLOR
            )
            name_label.pack(pady=10)
        
        back_button = tk.Button(
            credits_frame,
            text="Back to Menu",
            font=BUTTON_FONT,
            bg=BACKGROUND_COLOR,
            fg=TEXT_COLOR,
            relief='flat',
            bd=0,
            activebackground=BACKGROUND_COLOR,
            activeforeground=HOVER_COLOR,
            cursor='hand2',
            command=self.back_to_menu
        )
        back_button.pack(pady=60)
    
    def on_closing(self):
        # handles window closing - cleanup server if running
        if self.current_gui and hasattr(self.current_gui, 'stop_server'):
            self.current_gui.stop_server()
        self.root.destroy()
