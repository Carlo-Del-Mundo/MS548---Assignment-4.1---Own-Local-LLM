import tkinter as tk
import threading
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

    # Create a bubble for the AI's response
    create_bubble_message(
        response["choices"][0]["text"], is_user=False, timestamp=timestamp
    )


# This function will be create a conversation bubble with rounded corners in the chat window
def create_bubble_message(message, is_user=True, timestamp=None):
    bubble_frame = tk.Frame(
        scrollable_frame, highlightbackground="#003B00", highlightthickness=1
    )

    # Set the bubble color based on whether the message is from the user or the AI
    bubble_color = "#39FF14" if not is_user else "#008f11"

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
        width=300,
        height=70,
        bg=scrollable_frame.cget("bg"),
        highlightthickness=0,
        relief="flat",
        bd=0,
    )
    bubble_canvas.pack(side="right" if is_user else "left", padx=(5, 0))

    # Draw the rounded rectangle for the bubble
    bubble_canvas.create_arc(
        (5, 5, 25, 25),
        start=90,
        extent=90,
        fill=scrollable_frame.cget("bg"),
        outline=bubble_color,
    )
    bubble_canvas.create_arc(
        (275, 5, 295, 25),
        start=0,
        extent=90,
        fill=scrollable_frame.cget("bg"),
        outline=bubble_color,
    )
    bubble_canvas.create_arc(
        (5, 45, 25, 65),
        start=180,
        extent=90,
        fill=scrollable_frame.cget("bg"),
        outline=bubble_color,
    )
    bubble_canvas.create_arc(
        (275, 45, 295, 65),
        start=270,
        extent=90,
        fill=scrollable_frame.cget("bg"),
        outline=bubble_color,
    )
    bubble_canvas.create_rectangle(
        (15, 5, 285, 65), fill=scrollable_frame.cget("bg"), outline=bubble_color
    )
    bubble_canvas.create_rectangle(
        (5, 15, 295, 55), fill=scrollable_frame.cget("bg"), outline=bubble_color
    )

    # Add the message text to the bubble
    bubble_canvas.create_text(
        285,
        30,
        text=message,
        fill=bubble_color,
        font=("Courier", 11),
        anchor="e" if is_user else "w",
    )

    # Add the timestamp to the bubble if provided
    if timestamp:
        bubble_canvas.create_text(
            285,
            55,
            text=timestamp,
            fill=bubble_color,
            font=("Courier", 8),
            anchor="e" if is_user else "w",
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
send_button = tk.Button(root, text="Send", command=send_message)
send_button.grid(row=1, column=1, padx=5, pady=10, sticky="ew")

# Button for exiting the application
exit_button = tk.Button(root, text="Exit", command=exit_application)
exit_button.grid(row=1, column=2, padx=(5, 10), pady=10, sticky="ew")

root.protocol("WM_DELETE_WINDOW", exit_application)  # Handle window close event
root.mainloop()

print("Cleaning up resources... and exiting")
# del llm
print("Clean up is complete")
