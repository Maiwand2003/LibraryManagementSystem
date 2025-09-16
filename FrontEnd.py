from tkinter import *
from tkinter import ttk, messagebox
import backend
import hashlib
import sqlite3


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Library - Login")
        self.root.geometry("400x300")
        self.root.minsize(800, 500)
        self.root.resizable(False, False)


        self.root.configure(bg="#2c3e50")


        main_frame = Frame(self.root, bg="#2c3e50")
        main_frame.pack(pady=20)


        Label(main_frame, text="Library ", font=("Helvetica", 24, "bold"), bg="#2c3e50", fg="white").grid(row=0,
                                                                                                            column=0,
                                                                                                            columnspan=2,
                                                                                                            pady=20)


        Label(main_frame, text="Username:", bg="#2c3e50", fg="white").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.username_entry = Entry(main_frame, font=("Helvetica", 12))
        self.username_entry.grid(row=1, column=1, padx=10, pady=5)

        Label(main_frame, text="Password:", bg="#2c3e50", fg="white").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.password_entry = Entry(main_frame, show="*", font=("Helvetica", 12))
        self.password_entry.grid(row=2, column=1, padx=10, pady=5)


        Button(main_frame, text="Login", command=self.login, width=15, bg="blue", fg="white",
               activebackground="#2980b9").grid(row=3, column=0, columnspan=2, pady=20)
        Button(main_frame, text="Sign Up", command=self.signup, width=15, bg="#2ecc71", fg="white",
               activebackground="#27ae60").grid(row=4, column=0, columnspan=2)


        self.conn = sqlite3.connect("users.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT)")
        self.conn.commit()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        hashed_password = self.hash_password(password)

        self.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, hashed_password))
        user = self.cursor.fetchone()

        if user:
            self.root.destroy()
            main_app = Tk()
            app = library(main_app)
            main_app.mainloop()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def signup(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        hashed_password = self.hash_password(password)

        try:
            self.cursor.execute("INSERT INTO users VALUES (?, ?)", (username, hashed_password))
            self.conn.commit()
            messagebox.showinfo("Success", "Account created successfully! Please login.")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Username already exists")

class library:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("900x600")
        self.root.minsize(800, 500)
        self.root.configure(bg="white")


        self.selected_book = None


        self.create_widgets()


        self.view_command()

    def create_widgets(self):

        button_style = {
            "font": ("Helvetica", 10),
            "width": 15,
            "bd": 0,
            "relief": "ridge",
            "activebackground": "#bdc3c7",
            "cursor": "hand2"
        }


        input_frame = Frame(self.root, bg="gray", padx=10, pady=10)
        input_frame.pack(fill="x")


        Label(input_frame, text="Title:", bg="white").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.title_text = StringVar()
        Entry(input_frame, textvariable=self.title_text, font=("Helvetica", 12)).grid(row=0, column=1, padx=5, pady=5)

        Label(input_frame, text="Author:", bg="white").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.author_text = StringVar()
        Entry(input_frame, textvariable=self.author_text, font=("Helvetica", 12)).grid(row=0, column=3, padx=5, pady=5)

        Label(input_frame, text="Year:", bg="white").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.year_text = StringVar()
        Entry(input_frame, textvariable=self.year_text, font=("Helvetica", 12)).grid(row=1, column=1, padx=5, pady=5)

        Label(input_frame, text="ISBN:", bg="white").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.isbn_text = StringVar()
        Entry(input_frame, textvariable=self.isbn_text, font=("Helvetica", 12)).grid(row=1, column=3, padx=5, pady=5)


        button_frame = Frame(self.root, bg="gray", padx=10, pady=10)
        button_frame.pack(fill="x")


        self.view_button = Button(button_frame, text="View All", command=self.view_command, bg="black", fg="white",
                              **button_style)
        self.view_button.grid(row=0, column=0, padx=5, pady=5)

        self.search_button = Button(button_frame, text="Search Entry", command=self.search_command, bg="black",
                                    fg="white", **button_style)
        self.search_button.grid(row=0, column=1, padx=5, pady=5)

        self.add_button = Button(button_frame, text="Add Entry", command=self.add_command, bg="black", fg="white",
                                 **button_style)
        self.add_button.grid(row=0, column=2, padx=5, pady=5)

        self.update_button = Button(button_frame, text="Update Selected", command=self.update_command, bg="black",
                                    fg="white", **button_style)
        self.update_button.grid(row=0, column=3, padx=5, pady=5)

        self.delete_button = Button(button_frame, text="Delete Selected", command=self.delete_command, bg="black",
                                    fg="white", **button_style)
        self.delete_button.grid(row=0, column=4, padx=5, pady=5)

        self.close_button = Button(button_frame, text="Close", command=self.root.destroy, bg="red", fg="white",
                                   **button_style)
        self.close_button.grid(row=0, column=5, padx=5, pady=5)


        buttons = [self.view_button, self.search_button, self.add_button,
                   self.update_button, self.delete_button, self.close_button]

        # for button in buttons:
        #     button.bind("<Enter>", lambda e, b=button: b.config(bg="black"))
        #     button.bind("<Leave>", lambda e, b=button: b.config(bg=b.cget("bg")))


        table_frame = Frame(self.root, bg="#ecf0f1", padx=10, pady=10)
        table_frame.pack(fill="both", expand=True)


        self.tree = ttk.Treeview(table_frame, columns=("ID", "Title", "Author", "Year", "ISBN"), show="headings",
                                 selectmode="browse")


        self.tree.heading("ID", text="ID", anchor="w")
        self.tree.heading("Title", text="Title", anchor="w")
        self.tree.heading("Author", text="Author", anchor="w")
        self.tree.heading("Year", text="Year", anchor="w")
        self.tree.heading("ISBN", text="ISBN", anchor="w")


        self.tree.column("ID", width=50, minwidth=50 )
        self.tree.column("Title", width=200, minwidth=150)
        self.tree.column("Author", width=200, minwidth=150)
        self.tree.column("Year", width=100, minwidth=80)
        self.tree.column("ISBN", width=150, minwidth=100)


        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)


        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")


        self.tree.bind("<<TreeviewSelect>>", self.get_selected_row)


        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",
                        background="lightgray",
                        fieldbackground="lightgray",
                        foreground="black",
                        rowheight=25)
        style.configure("Treeview.Heading",
                        background="lightgray",
                        foreground="black",
                        font=("Helvetica", 10, "bold"))
        style.map("Treeview", background=[("selected", "black")])

    def get_selected_row(self, event):
        selected_item = self.tree.focus()
        if selected_item:
            item_data = self.tree.item(selected_item)
            self.selected_book = item_data["values"]
            self.title_text.set(self.selected_book[1])
            self.author_text.set(self.selected_book[2])
            self.year_text.set(self.selected_book[3])
            self.isbn_text.set(self.selected_book[4])

    def clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def fill_table(self, books):
        for book in books:
            self.tree.insert("", "end", values=book)

    def view_command(self):
        self.clear_table()
        books = backend.view()
        self.fill_table(books)

    def search_command(self):
        self.clear_table()
        books = backend.search(self.title_text.get(), self.author_text.get(), self.year_text.get(),
                               self.isbn_text.get())
        self.fill_table(books)

    def add_command(self):
        if not self.title_text.get():
            messagebox.showerror("Error", "Title is required")

            return

        backend.insert(self.title_text.get(), self.author_text.get(), self.year_text.get(), self.isbn_text.get())
        self.view_command()
        self.clear_fields()

    def update_command(self):
        if not self.selected_book:
            messagebox.showerror("Error", "Please select a book to update")
            return

        backend.update(self.selected_book[0], self.title_text.get(), self.author_text.get(), self.year_text.get(),
                       self.isbn_text.get())
        self.view_command()

    def delete_command(self):
        if not self.selected_book:
            messagebox.showerror("Error", "Please select a book to delete")
            return

        backend.delete(self.selected_book[0])
        self.view_command()
        self.clear_fields()

    def clear_fields(self):
        self.title_text.set("")
        self.author_text.set("")
        self.year_text.set("")
        self.isbn_text.set("")



if __name__ == "__main__":
    root = Tk()
    login_app = LoginWindow(root)
    root.mainloop()