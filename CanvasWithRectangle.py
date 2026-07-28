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


def send_message():
    user_message = user_input.get()
    if user_message.strip() == "":
        return  # Ignore empty messages

    # Get the current timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Create a bubble for the user's message
    create_bubble_message(user_message, is_user=True, timestamp=timestamp)

    # Clear the input field
    user_input.delete(0, tk.END)

    # Prepare the prompt for the AI model and its personality
    template_with_prompt = f"<|im_start|>system Your AI personality should respond in the style of morpheus of the matrix as a helpful AI assistant.<|im_end|><|im_start|>user {user_message}<|im_end|> <|im_start|>assistant "

    # This calls the Llama model to get a response
    response = llm(template_with_prompt, max_tokens=1024, stop=["User: "], echo=False)
    message = response["choices"][0]["text"].strip()
    print(message)
    # Create a bubble for the AI's response
    create_bubble_message(message, is_user=False, timestamp=timestamp)


# This function will run the send_message function in a separate thread to avoid blocking the GUI
def send_message_threaded():
    # Run the send_message function in a separate thread to avoid blocking the GUI
    threading.Thread(target=send_message).start()


# This function will be create a conversation bubble with rounded corners in the chat window
def create_bubble_message(message, is_user=True, timestamp=None):
    bubble_frame = tk.Frame(
        scrollable_frame, highlightbackground="#003B00", highlightthickness=1
    )

    # Set the bubble color based on whether the message is from the user or the AI
    bubble_color = "#39FF14" if not is_user else "#008f11"
    font_style = font.Font(family="Courier", size=8)
    max_width = 35  # Maximum number of characters per line

    lines = []
    words = message.split()
    current_line = ""

    # Split the message into lines based on the maximum width
    for word in words:
        if (
            len(current_line) + len(word) + 1 <= max_width
        ):  # max_width is the maximum number of characters per line
            current_line += (word + " ").strip()
        else:
            if current_line:
                lines.append(current_line.strip())
            current_line = (word + " ").strip()

    if current_line:
        lines.append(current_line.strip())

    # Get the dimensions of the text to determine the size of the bubble
    line_height = font_style.metrics("linespace")
    text_height = len(lines) * line_height
    text_width = max([font_style.measure(line) for line in lines]) if lines else 0

    # Add padding to the bubble dimensions
    padding = 20
    bubble_width = max(text_width + padding, 100)
    bubble_height = max(text_height + 25, 50)

    # Sets the alignment of the bubble based on whether the message is from the user or the AI
    if is_user:
        bubble_frame.pack(fill="x", padx=10, pady=8, anchor="e")
        spacer = tk.Frame(bubble_frame, bg=scrollable_frame.cget("bg"))
        spacer.pack(side="left", fill="both", expand=True)
    else:
        bubble_frame.pack(fill="x", padx=10, pady=8, anchor="w")
        spacer = tk.Frame(bubble_frame, bg=scrollable_frame.cget("bg"))
        spacer.pack(side="right", fill="both", expand=True)

    bubble_canvas = tk.Canvas(
        bubble_frame,
        width=bubble_width,
        height=bubble_height + 10,  # Add extra height for the timestamp
        bg=scrollable_frame.cget("bg"),
        highlightthickness=0,
        relief="flat",
        bd=0,
    )
    bubble_canvas.pack(side="right" if is_user else "left", padx=(5, 0))

    # Draw rectangle for the bubble
    bubble_canvas.create_rectangle(
        (0, 0, bubble_width, bubble_height),
        fill=scrollable_frame.cget("bg"),
        outline=bubble_color,
    )

    # Add the message text to the bubble
    if is_user:
        bubble_canvas.create_text(
            bubble_width - 10,
            10,
            text=message,
            fill=bubble_color,
            font=font_style,
            anchor="e",
        )

        # Add the timestamp to the bubble if provided
        if timestamp:
            bubble_canvas.create_text(
                bubble_width - 10,
                bubble_height - 5,
                text=timestamp,
                fill=bubble_color,
                font=("Courier", 8),
                anchor="e",
            )
    else:
        bubble_canvas.create_text(
            15,
            15,
            text=message,
            fill=bubble_color,
            font=font_style,
            width=bubble_width
            - 20,  # Set the width of the text to fit within the bubble
            anchor="w",
        )

        # Add the timestamp to the bubble if provided
        if timestamp:
            bubble_canvas.create_text(
                15,
                bubble_height - 10,
                text=timestamp,
                fill=bubble_color,
                font=("Courier", 8),
                anchor="w",
            )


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
