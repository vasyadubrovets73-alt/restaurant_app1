import tkinter as tk
import database
from gui import RestaurantApp

if __name__ == "__main__":
    database.init_db()
    root = tk.Tk()
    app = RestaurantApp(root)
    root.mainloop()