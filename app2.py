import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
from datetime import datetime
from PIL import Image, ImageTk
import io

# Import your custom modules (same as original)
try:
    from predict_model import get_prediction
    from llm_handler import get_llm_advice, get_scenario_list, get_scenario_analysis, get_general_response
    MODULES_AVAILABLE = True
except ImportError:
    MODULES_AVAILABLE = False
    print("Warning: Custom modules not found. Using mock functions for demo.")

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class WhatsAppClone:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Cardamom AI Assistant")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)

        # User state management (same as original bot)
        self.user_state = None

        # Chat history
        self.chat_history = []

        self.setup_ui()
        self.add_welcome_message()

    def setup_ui(self):
        # Main container
        self.main_container = ctk.CTkFrame(self.root, corner_radius=0)
        self.main_container.pack(fill="both", expand=True)

        # Configure grid weights
        self.main_container.grid_columnconfigure(1, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

        # Left sidebar
        self.setup_sidebar()

        # Main chat area
        self.setup_chat_area()

    def setup_sidebar(self):
        # Sidebar frame
        self.sidebar = ctk.CTkFrame(self.main_container, width=300, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(0,1), pady=0)
        self.sidebar.grid_propagate(False)

        # Header
        header_frame = ctk.CTkFrame(self.sidebar, height=70, corner_radius=0, fg_color=("#1f538d", "#14375e"))
        header_frame.pack(fill="x", padx=0, pady=0)

        # Title
        title_label = ctk.CTkLabel(
            header_frame, 
            text="Cardamom AI Assistant", 
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        )
        title_label.pack(pady=20)

        # Chat info
        chat_frame = ctk.CTkFrame(self.sidebar, corner_radius=10)
        chat_frame.pack(fill="x", padx=10, pady=10)

        # Bot avatar and info
        bot_info_frame = ctk.CTkFrame(chat_frame, fg_color="transparent")
        bot_info_frame.pack(fill="x", padx=15, pady=15)

        # Avatar placeholder
        avatar_label = ctk.CTkLabel(
            bot_info_frame,
            text="🤖",
            font=ctk.CTkFont(size=30)
        )
        avatar_label.pack(anchor="w")

        # Bot name
        bot_name_label = ctk.CTkLabel(
            bot_info_frame,
            text="AI Assistant",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        bot_name_label.pack(anchor="w", pady=(5,0))

        # Status
        status_label = ctk.CTkLabel(
            bot_info_frame,
            text="Online",
            font=ctk.CTkFont(size=12),
            text_color="green",
            anchor="w"
        )
        status_label.pack(anchor="w")

        # Menu buttons
        self.setup_menu_buttons()

    def setup_menu_buttons(self):
        menu_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        menu_frame.pack(fill="x", padx=10, pady=20)

        # Help button
        help_btn = ctk.CTkButton(
            menu_frame,
            text="📋 Help & Menu",
            command=self.show_help,
            height=40,
            font=ctk.CTkFont(size=14)
        )
        help_btn.pack(fill="x", pady=(0,10))

        # Scenario analysis button
        scenario_btn = ctk.CTkButton(
            menu_frame,
            text="📊 Risk Scenarios",
            command=self.show_scenarios,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="#FF6B35",
            hover_color="#E55A2B"
        )
        scenario_btn.pack(fill="x", pady=(0,10))

        # Clear chat button
        clear_btn = ctk.CTkButton(
            menu_frame,
            text="🗑️ Clear Chat",
            command=self.clear_chat,
            height=40,
            font=ctk.CTkFont(size=14),
            fg_color="gray",
            hover_color="darkgray"
        )
        clear_btn.pack(fill="x")

    def setup_chat_area(self):
        # Chat area frame
        self.chat_frame = ctk.CTkFrame(self.main_container, corner_radius=0)
        self.chat_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)

        # Configure grid
        self.chat_frame.grid_rowconfigure(1, weight=1)
        self.chat_frame.grid_columnconfigure(0, weight=1)

        # Chat header
        chat_header = ctk.CTkFrame(self.chat_frame, height=70, corner_radius=0, fg_color=("#f0f0f0", "#2b2b2b"))
        chat_header.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        chat_header.grid_propagate(False)

        header_label = ctk.CTkLabel(
            chat_header,
            text="🌱 Cardamom Disease Detection & Advisory",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        header_label.pack(pady=20)

        # Messages container
        self.messages_container = ctk.CTkScrollableFrame(self.chat_frame)
        self.messages_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Input area
        self.setup_input_area()

    def setup_input_area(self):
        # Input frame
        input_frame = ctk.CTkFrame(self.chat_frame, height=80, corner_radius=0, fg_color="transparent")
        input_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0,10))
        input_frame.grid_propagate(False)

        # Configure grid
        input_frame.grid_columnconfigure(1, weight=1)

        # Photo button
        self.photo_btn = ctk.CTkButton(
            input_frame,
            text="📷",
            width=60,
            height=50,
            font=ctk.CTkFont(size=20),
            command=self.select_photo,
            fg_color="#25D366",
            hover_color="#1da851"
        )
        self.photo_btn.grid(row=0, column=0, padx=(0,10), pady=15)

        # Text input
        self.text_input = ctk.CTkTextbox(
            input_frame,
            height=50,
            wrap="word",
            font=ctk.CTkFont(size=14)
        )
        self.text_input.grid(row=0, column=1, sticky="ew", padx=0, pady=15)

        # Send button
        self.send_btn = ctk.CTkButton(
            input_frame,
            text="➤",
            width=60,
            height=50,
            font=ctk.CTkFont(size=20),
            command=self.send_message,
            fg_color="#25D366",
            hover_color="#1da851"
        )
        self.send_btn.grid(row=0, column=2, padx=(10,0), pady=15)

        # Bind Enter key
        self.text_input.bind("<KeyPress-Return>", self.on_enter_key)

    def on_enter_key(self, event):
        if not event.state & 0x1:  # Check if Shift is not pressed
            self.send_message()
            return "break"

    def add_message(self, text, is_user=True, message_type="text", image_path=None):
        # Message frame
        msg_frame = ctk.CTkFrame(self.messages_container, fg_color="transparent")
        msg_frame.pack(fill="x", padx=5, pady=5)

        # Time stamp
        timestamp = datetime.now().strftime("%H:%M")

        if is_user:
            # User message (right aligned)
            user_bubble = ctk.CTkFrame(
                msg_frame,
                fg_color="#25D366",
                corner_radius=20
            )
            user_bubble.pack(anchor="e", padx=(100, 0))

            if message_type == "image" and image_path:
                self.add_image_to_bubble(user_bubble, image_path, True)

            if text:
                user_text = ctk.CTkLabel(
                    user_bubble,
                    text=text,
                    wraplength=400,
                    justify="left",
                    font=ctk.CTkFont(size=14),
                    text_color="white"
                )
                user_text.pack(padx=15, pady=10)

            time_label = ctk.CTkLabel(
                user_bubble,
                text=timestamp,
                font=ctk.CTkFont(size=10),
                text_color="lightgray"
            )
            time_label.pack(anchor="e", padx=15, pady=(0,5))

        else:
            # Bot message (left aligned)
            bot_bubble = ctk.CTkFrame(
                msg_frame,
                fg_color="#404040",
                corner_radius=20
            )
            bot_bubble.pack(anchor="w", padx=(0, 100))

            if text:
                bot_text = ctk.CTkLabel(
                    bot_bubble,
                    text=text,
                    wraplength=400,
                    justify="left",
                    font=ctk.CTkFont(size=14)
                )
                bot_text.pack(padx=15, pady=10)

            time_label = ctk.CTkLabel(
                bot_bubble,
                text=timestamp,
                font=ctk.CTkFont(size=10),
                text_color="gray"
            )
            time_label.pack(anchor="w", padx=15, pady=(0,5))

        # Auto scroll to bottom
        self.root.after(100, lambda: self.messages_container._parent_canvas.yview_moveto(1.0))

    def add_image_to_bubble(self, bubble, image_path, is_user):
        try:
            # Load and resize image
            image = Image.open(image_path)
            image.thumbnail((300, 300), Image.Resampling.LANCZOS)
            photo = ctk.CTkImage(light_image=image, dark_image=image, size=image.size)

            img_label = ctk.CTkLabel(bubble, image=photo, text="")
            img_label.pack(padx=10, pady=10)
        except Exception as e:
            print(f"Error loading image: {e}")

    def add_loading_message(self):
        # Add loading indicator
        loading_frame = ctk.CTkFrame(self.messages_container, fg_color="transparent")
        loading_frame.pack(fill="x", padx=5, pady=5)

        loading_bubble = ctk.CTkFrame(
            loading_frame,
            fg_color="#404040",
            corner_radius=20
        )
        loading_bubble.pack(anchor="w", padx=(0, 100))

        loading_text = ctk.CTkLabel(
            loading_bubble,
            text="🤔 Thinking...",
            font=ctk.CTkFont(size=14)
        )
        loading_text.pack(padx=15, pady=10)

        # Auto scroll to bottom
        self.root.after(100, lambda: self.messages_container._parent_canvas.yview_moveto(1.0))

        return loading_frame

    def remove_loading_message(self, loading_frame):
        loading_frame.destroy()

    def send_message(self):
        text = self.text_input.get("1.0", "end-1c").strip()
        if not text:
            return

        # Clear input
        self.text_input.delete("1.0", "end")

        # Add user message
        self.add_message(text, is_user=True)

        # Process message in background
        loading_frame = self.add_loading_message()
        thread = threading.Thread(target=self.process_text_message, args=(text, loading_frame))
        thread.start()

    def select_photo(self):
        file_path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.gif"),
                ("All files", "*.*")
            ]
        )

        if file_path:
            # Add user message with image
            self.add_message("📷 Image uploaded", is_user=True, message_type="image", image_path=file_path)

            # Process image in background
            loading_frame = self.add_loading_message()
            thread = threading.Thread(target=self.process_image, args=(file_path, loading_frame))
            thread.start()

    def process_image(self, image_path, loading_frame):
        try:
            self.user_state = None  # Reset state

            if MODULES_AVAILABLE:
                # Get prediction and advice
                disease = get_prediction(image_path)
                advice = get_llm_advice(disease)
            else:
                # Mock response for demo
                advice = "🔬 Image Analysis Complete!\n\nDetected: Healthy Cardamom Leaf\n\n✅ Your cardamom plant appears healthy! Here are some preventive care tips:\n\n• Maintain proper drainage\n• Monitor for early disease signs\n• Apply organic fertilizers regularly\n• Ensure adequate spacing between plants"

            # Update UI in main thread
            self.root.after(0, lambda: self.remove_loading_message(loading_frame))
            self.root.after(0, lambda: self.add_message(advice, is_user=False))

        except Exception as e:
            self.root.after(0, lambda: self.remove_loading_message(loading_frame))
            self.root.after(0, lambda: self.add_message(f"❌ Error processing image: {str(e)}", is_user=False))

    def process_text_message(self, text, loading_frame):
        try:
            text_lower = text.lower()
            response = ""

            if self.user_state == 'awaiting_scenario_choice':
                try:
                    scenario_id = int(text.strip())
                    if MODULES_AVAILABLE:
                        response = get_scenario_analysis(scenario_id)
                    else:
                        response = f"📊 Scenario Analysis #{scenario_id}\n\nRisk Assessment: Medium\n\n🌧️ Weather Conditions:\n• High humidity predicted\n• Monsoon season approaching\n\n⚠️ Recommended Actions:\n• Improve drainage systems\n• Apply preventive fungicides\n• Monitor plants closely\n• Harvest mature pods early"
                    self.user_state = None
                except ValueError:
                    response = "❌ Invalid input. Please reply with a number from the scenario list."
                    # Keep user state for retry

            elif 'scenario' in text_lower or 'risk' in text_lower:
                if MODULES_AVAILABLE:
                    response = get_scenario_list()
                else:
                    response = "📋 Available Risk Scenarios:\n\n1. High Humidity + Heavy Rainfall\n2. Temperature Fluctuations\n3. Pest Outbreak Risk\n4. Soil pH Imbalance\n5. Nutrient Deficiency\n\n💬 Reply with a number (1-5) to analyze that scenario."
                self.user_state = 'awaiting_scenario_choice'

            elif 'help' in text_lower or 'menu' in text_lower:
                response = (
                    "🌱 Welcome to the Cardamom AI Assistant!\n\n"
                    "Here's what I can help you with:\n\n"
                    "📷 **Disease Detection**\n"
                    "• Upload a photo of your cardamom leaf\n"
                    "• Get instant disease diagnosis\n"
                    "• Receive treatment recommendations\n\n"
                    "📊 **Risk Analysis**\n"
                    "• Type 'scenario' or 'risk' for farm risk analysis\n"
                    "• Get personalized prevention strategies\n\n"
                    "💬 **General Questions**\n"
                    "• Ask about cardamom diseases\n"
                    "• Get farming tips and advice\n"
                    "• Learn about prevention methods\n\n"
                    "Just type your question or upload an image to get started! 🚀"
                )
            else:
                if MODULES_AVAILABLE:
                    response = get_general_response(text)
                else:
                    response = f"🧠 I understand you're asking about: '{text}'\n\nAs an AI assistant specialized in cardamom farming, I can help you with:\n\n• Disease identification and treatment\n• Preventive farming practices\n• Risk scenario analysis\n• General cardamom cultivation advice\n\nCould you provide more specific details about your cardamom farming concern?"

            # Update UI in main thread
            self.root.after(0, lambda: self.remove_loading_message(loading_frame))
            self.root.after(0, lambda: self.add_message(response, is_user=False))

        except Exception as e:
            self.root.after(0, lambda: self.remove_loading_message(loading_frame))
            self.root.after(0, lambda: self.add_message(f"❌ Error: {str(e)}", is_user=False))

    def show_help(self):
        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", "help")
        self.send_message()

    def show_scenarios(self):
        self.text_input.delete("1.0", "end")
        self.text_input.insert("1.0", "scenario")
        self.send_message()

    def clear_chat(self):
        # Clear all messages
        for widget in self.messages_container.winfo_children():
            widget.destroy()

        # Reset state
        self.user_state = None

        # Add welcome message again
        self.add_welcome_message()

    def add_welcome_message(self):
        welcome_text = (
            "🌱 Welcome to Cardamom AI Assistant!\n\n"
            "I'm here to help you with:\n"
            "• 📷 Disease detection from leaf photos\n"
            "• 📊 Farm risk scenario analysis\n" 
            "• 💡 Expert farming advice\n\n"
            "Upload a photo or ask me anything about cardamom farming! 🚀"
        )
        self.add_message(welcome_text, is_user=False)

    def run(self):
        self.root.mainloop()

# Mock functions if modules are not available
if not MODULES_AVAILABLE:
    def get_prediction(image_path):
        return "Healthy"

    def get_llm_advice(disease):
        return f"Analysis complete for {disease} condition."

    def get_scenario_list():
        return "Scenario list would be displayed here."

    def get_scenario_analysis(scenario_id):
        return f"Analysis for scenario {scenario_id}."

    def get_general_response(query):
        return f"Response to: {query}"

if __name__ == "__main__":
    app = WhatsAppClone()
    app.run()
