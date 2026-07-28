import tkinter as tk
import threading
from tkinter import font
from datetime import datetime
from llama_cpp import Llama


# Initialize the Llama model
llm = Llama(
    model_path="Dolphin3.0-Llama3.1-8B_Q5_K_M.gguf",
    n_ctx=2048,
    n_threads=6,
    verbose=True,
)


### Functions ###


# This function will send the user input message to the AI and
def send_message():
    user_message = user_input.get()
    if user_message.strip() == "":
        return  # Ignore empty messages

    # Get the current timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Create a bubble for the user's message
    create_bubble_message(
        scrollable_frame, user_message, is_user=True, timestamp=timestamp
    )

    # Clear the input field
    user_input.delete(0, tk.END)

    # Prepare the prompt for the AI model and its personality
    template_with_prompt = f"<|im_start|>system Your AI personality should respond in the style of morpheus of the matrix as a helpful AI assistant.<|im_end|><|im_start|>user {user_message}<|im_end|> <|im_start|>assistant "

    # This calls the Llama model to get a response
    response = llm(template_with_prompt, max_tokens=1024, stop=["User: "], echo=False)
    # This extracts the message from AI's response
    message = response["choices"][0]["text"].strip()
    # print(message)                                        # used for debugging

    # Create a bubble for the AI's response
    create_bubble_message(scrollable_frame, message, is_user=False, timestamp=timestamp)


# This function will run the send_message function in a separate thread to avoid blocking the GUI
def send_message_threaded():
    # Run the send_message function in a separate thread to avoid blocking the GUI
    threading.Thread(target=send_message).start()


# This function will be create a conversation bubble using labels
def create_bubble_message(parent, message, is_user, timestamp):
    bubble_frame = tk.Frame(parent, bg=parent.cget("bg"), highlightthickness=1)

    # Calculate text dimensions using tkinter Font
    text_font = font.Font(family="Courier", size=11)
    max_width = 35  # characters per line

    lines = []  # List to hold the lines of text
    words = message.split()  # Split text into lines based on max width
    current_line = ""  # This is where we will store the current_line of text being built -> Max width is 35 characters per line
    for word in words:  # iterate through each word in the message
        if len(current_line) + len(word) + 1 <= max_width:
            current_line += word + " "
        else:
            if current_line:
                lines.append(current_line.strip())
            current_line = word + " "  # reset the current_line to the new word
    if current_line:
        lines.append(current_line.strip())
        # print(lines)                          # used for debugging

    # Measure actual text dimensions
    # line_height = text_font.metrics("linespace")          # For future use if needed
    # text_height = len(lines) * line_height                # For future use if needed
    text_width = max([text_font.measure(line) for line in lines]) if lines else 0

    padding = 20
    bubble_width = max(text_width + padding, 100)
    # bubble_height = max(text_height + 25, 50)             # For future use if needed

    if is_user:  # User input bubble - right aligned using Labels
        bubble_frame.pack(
            fill="x", padx=10, pady=8, anchor="e"
        )  # Frame for the bubble, right aligned
        spacer = tk.Frame(
            bubble_frame, bg=parent.cget("bg")
        )  # Create a spacer frame to push the bubble to the right
        spacer.pack(side="left", fill="both", expand=True)

        # Container to hold text and timestamp
        container = tk.Frame(
            bubble_frame,
            bg=parent.cget("bg"),
            highlightthickness=1,
            highlightbackground="#008f11",
        )  # Container frame to hold the text and timestamp
        container.pack(side="right", padx=(5, 0))

        # This is the label for the message for the user's message bubble
        text_label = tk.Label(
            container,
            text=message,
            bg=parent.cget("bg"),
            fg="#008f11",
            font=text_font,
            justify="left",
            wraplength=bubble_width - 20,
            padx=10,
            pady=8,
        )
        text_label.pack(side="top", anchor="e")

        # This is the label for the timestamp
        ts_label = tk.Label(
            container,
            text=timestamp,
            bg=parent.cget("bg"),
            fg="#008f11",
            font=("Courier", 8),
            anchor="e",
        )
        ts_label.pack(side="bottom", anchor="e", padx=6, pady=(0, 6))
    else:
        # AI's response bubble - left aligned using Labels
        bubble_frame.pack(fill="x", padx=10, pady=8, anchor="w")

        # Container to hold text and timestamp
        container = tk.Frame(
            bubble_frame,
            bg=parent.cget("bg"),
            highlightthickness=1,
            highlightbackground="#39FF14",
        )
        container.pack(side="left", padx=(0, 5))

        # Text label (wrapped)
        text_label = tk.Label(
            container,
            text=message,
            bg=parent.cget("bg"),
            fg="#39FF14",
            font=text_font,
            justify="left",
            wraplength=bubble_width - 20,
            padx=10,
            pady=8,
        )
        text_label.pack(side="top", anchor="w")

        # Timestamp label
        ts_label = tk.Label(
            container,
            text=timestamp,
            bg=parent.cget("bg"),
            fg="#39FF14",
            font=("Courier", 8),
            anchor="w",
        )
        ts_label.pack(side="bottom", anchor="w", padx=6, pady=(0, 6))

        spacer = tk.Frame(bubble_frame, bg=parent.cget("bg"))
        spacer.pack(side="left", fill="both", expand=True)


# Close the application when the exit button is clicked
def exit_application():
    root.destroy()


### GUI Setup ###

# Main Window
root = tk.Tk()
root.title("Morpheus")  # Title for UI window
root.geometry("800x800")  # Set the size of the window
root.minsize(500, 500)  # Set the minimum size of the window
root.config(bg="#1A1A1A")  # Set the background color of the window

root.grid_columnconfigure(0, weight=1)  # make our entry field responsive
root.grid_columnconfigure(1, weight=0)  # send column not to expand
root.grid_columnconfigure(2, weight=0)  # exit button not to expand

root.grid_rowconfigure(0, weight=1)  # chat display window to expand
root.grid_rowconfigure(1, weight=0)  # input and buttons row not to expand

# Create a frame for the chat display
chat_frame = tk.Frame(
    root,
    relief="solid",
    highlightbackground="#003B00",
    highlightthickness=2,
    bg="#1A1A1A",
)
chat_frame.grid(row=0, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")

# Create a Canvas widget for the chat display
chat_canvas = tk.Canvas(chat_frame, bg="#1A1A1A", highlightthickness=0)

# Create a vertical scrollbar for the chat display
scrollbar = tk.Scrollbar(chat_frame, orient="vertical", command=chat_canvas.yview)

# Configure the canvas to use the scrollbar
chat_canvas.configure(yscrollcommand=scrollbar.set)

# Create a frame inside the canvas to hold the chat messages
scrollable_frame = tk.Frame(chat_canvas, bg="#1A1A1A")
scrollable_frame.bind(
    "<Configure>", lambda e: chat_canvas.configure(scrollregion=chat_canvas.bbox("all"))
)

# Create a window inside the canvas to hold the scrollable frame
scrollable_window = chat_canvas.create_window(
    (0, 0), window=scrollable_frame, anchor="nw"
)

# Add the scrollable frame to the canvas
# chat_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")


# Make the scroll bar adjustable to the size of the window
chat_canvas.bind(
    "<Configure>", lambda e: chat_canvas.itemconfig(scrollable_window, width=e.width)
)
chat_canvas.configure(yscrollcommand=scrollbar.set)

chat_canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# Create an entry field for user input
user_input = tk.Entry(
    root,
    bg="#1A1A1A",
    fg="#39FF14",
    highlightbackground="#008f11",
    highlightcolor="#008f11",
    highlightthickness=1,
    bd=0,
    relief="flat",
    font=("Courier", 12),
)
user_input.grid(row=1, column=0, padx=(10, 5), pady=10, sticky="ew")

# send_button = tk.Button(root, text="Send", command=send_message)
send_button = tk.Button(root, text="Send", command=send_message_threaded)
send_button.grid(row=1, column=1, padx=5, pady=10, sticky="ew")

# Button for exiting the application
exit_button = tk.Button(root, text="Exit", command=exit_application)
exit_button.grid(row=1, column=2, padx=(5, 10), pady=10, sticky="ew")

# Bind Enter key to send message
root.bind("<Return>", lambda event: send_message_threaded())
root.protocol("WM_DELETE_WINDOW", exit_application)  # Handle window close event
root.mainloop()

print("Cleaning up resources... and exiting")
del llm
print("Clean up is complete")
