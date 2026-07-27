import tkinter as tk
from datetime import datetime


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


root.mainloop()
