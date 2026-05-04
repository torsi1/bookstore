import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import oracledb

# --- ADATBÁZIS KAPCSOLÓDÁSI PARAMÉTEREK ---
#The USERNAME and PASSWORD below are not working anymore as they were part of a university project
USERNAME = "Orsi"
PASSWORD = "123456"
HOST = "217.73.170.82"
PORT = 44679
SERVICE_NAME = "free"

CONNECT_STRING = f"{HOST}:{PORT}/{SERVICE_NAME}"

# ---------------------------------------------------------

# ---CUSTOM WINDOW CLASSES---

class GenericSQLWindow(tk.Toplevel):
    """
    Separate window for general SELECT queries.
    """

    def __init__(self, master, status_text_var):
        super().__init__(master)
        self.title("1. Execute SQL Query")
        self.geometry("600x450")
        self.status_text = status_text_var
        self.create_widgets()

    def create_widgets(self):
        """Creates the UI elements for the window."""

        # 1. Query input area
        tk.Label(self, text="Enter the SELECT statement (without semicolon):", font=('Arial', 10, 'bold')).pack(pady=(10, 0))

        self.query_input = tk.Text(self, height=5, width=70, font=('Consolas', 10))
        self.query_input.pack(padx=10, pady=5)
        self.query_input.insert(tk.END, "")

        # 2. Button for execution
        self.execute_button = tk.Button(
            self,
            text="Execute Query",
            command=self.execute_query,
            bg='#ADD8E6',
            font=('Arial', 11, 'bold')
        ).pack(pady=10)

        # 3. Result display area (Treeview)
        tk.Label(self, text="Results:", font=('Arial', 10, 'bold')).pack(pady=(10, 0))

        self.tree = ttk.Treeview(self, height=8)
        self.tree.pack(padx=10, pady=5, fill='both', expand=True)

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        vsb.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=vsb.set)

    def execute_query(self):
        """Executes the SELECT statement entered by the user."""
        self.clear_treeview(self.tree)
        self.status_text.set("Executing general query...")
        self.update()

        query = self.query_input.get("1.0", tk.END).strip()

        # Basic validation
        if not query.upper().startswith("SELECT"):
            self.status_text.set("ERROR: Only SELECT statements are allowed!")
            messagebox.showerror("Error", "Please provide only a SELECT statement.")
            return

        try:
            with oracledb.connect(user=USERNAME, password=PASSWORD, dsn=CONNECT_STRING) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(query)
                    columns = [d[0] for d in cursor.description]
                    rows = cursor.fetchall()
                    self.display_results(self.tree, columns, rows)
                    self.status_text.set(f"General query successful. Number of results: {len(rows)}")

        except oracledb.Error as error:
            hiba_üzenet = f"Oracle Error ({error.code}): {error}"
            self.status_text.set("ERROR: Database error occurred during SELECT execution!")
            messagebox.showerror("Database Error", hiba_üzenet)

    def clear_treeview(self, tree_widget):
        for item in tree_widget.get_children():
            tree_widget.delete(item)
        tree_widget["columns"] = []

    def display_results(self, tree_widget, columns, rows):
        self.clear_treeview(tree_widget)
        tree_widget["columns"] = columns
        tree_widget["show"] = "headings"
        for col in columns:
            tree_widget.heading(col, text=col)
            tree_widget.column(col, width=120, anchor="w")
        for row in rows:
            tree_widget.insert("", tk.END, values=row)


class InventoryWindow(tk.Toplevel):
    """
    Separate window for checking book inventory based on title.
    """

    def __init__(self, master, status_text_var):
        super().__init__(master)
        self.title("2. Book Inventory Search")
        self.geometry("500x300")
        self.resizable(True, True)
        self.status_text = status_text_var
        self.create_widgets()

    def create_widgets(self):

        tk.Label(self, text="Book title (or part of it):", font=('Arial', 11, 'bold')).pack(pady=(20, 5))

        self.book_title_entry = tk.Entry(self, width=50, font=('Arial', 10))
        self.book_title_entry.pack(pady=5, padx=10)

        tk.Button(
            self,
            text="Check Inventory",
            command=self.check_inventory,
            bg='#90EE90',
            font=('Arial', 11, 'bold')
        ).pack(pady=15)

        self.inventory_result_text = tk.StringVar()
        self.inventory_result_text.set("Please enter a book title.")

        tk.Label(
            self,
            textvariable=self.inventory_result_text,
            font=('Arial', 12),
            fg='blue',
            wraplength=450,
            justify=tk.LEFT
        ).pack(pady=10, padx=10)

    def check_inventory(self):
        """Executes the inventory query with the defined SELECT."""
        title_part = self.book_title_entry.get().strip()
        self.inventory_result_text.set("Checking inventory...")
        self.status_text.set("Book inventory query in progress...")
        self.update()

        if not title_part:
            self.inventory_result_text.set("Please provide a book title!")
            self.status_text.set("Error: Book title required.")
            return

        sql_query = """SELECT B.TITLE, B.STOCK_QUANTITY, A.FIRST_NAME, A.LAST_NAME FROM BOOKS B JOIN BOOK_AUTHORS BA ON B.ID=BA.BOOK_ID JOIN AUTHORS A ON A.ID=BA.AUTHOR_ID WHERE UPPER(TITLE) LIKE UPPER(:title)"""

        try:
            with oracledb.connect(user=USERNAME, password=PASSWORD, dsn=CONNECT_STRING) as connection:
                with connection.cursor() as cursor:

                    # Parameterized execution for security reasons
                    cursor.execute(sql_query, title=f"%{title_part}%")

                    rows = cursor.fetchall()

                    if not rows:
                        result = f"No results for the title '{title_part}'."
                    else:
                        result_list = ["**Results:**"]
                        total_stock = 0

                        for title, stock_quantity, first_name, last_name in rows:
                            title_str = str(title).strip() if title is not None else "N/A"
                            stock_int = int(stock_quantity) if isinstance(stock_quantity, (int, float)) else 0
                            author_full_name = f"{str(first_name).strip()} {str(last_name).strip()}"

                            result_list.append(f"- {author_full_name} - '{title_str}': {stock_int} db készleten")
                            total_stock += stock_int

                        result = "\n".join(result_list)

                    self.inventory_result_text.set(result)
                    self.status_text.set(f"Inventory check complete. Number of results: {len(rows)}")

        except oracledb.Error as error:
            hiba_üzenet = f"Oracle Error ({error.code}): {error}"
            self.inventory_result_text.set("Database error occurred. See main window status indicator.")
            self.status_text.set(f"ERROR ({error.code}): Database error occurred in book search!")
            messagebox.showerror("Database Error", hiba_üzenet)


class AuthorSearchWindow(tk.Toplevel):
    """
    Separate window for searching books by author name.
    """

    def __init__(self, master, status_text_var):
        super().__init__(master)
        self.title("3. Search Books by Author")
        self.geometry("550x300")
        self.resizable(True, True)
        self.status_text = status_text_var
        self.create_widgets()

    def create_widgets(self):

        tk.Label(self, text="Author name (or part of it):", font=('Arial', 11, 'bold')).pack(pady=(20, 5))

        self.author_name_entry = tk.Entry(self, width=50, font=('Arial', 10))
        self.author_name_entry.pack(pady=5, padx=10)

        tk.Button(
            self,
            text="Search by Author",
            command=self.search_by_author,
            bg='#90D7EE',
            font=('Arial', 11, 'bold')
        ).pack(pady=15)

        self.inventory_result_text = tk.StringVar()
        self.inventory_result_text.set("Please enter an author name.")

        tk.Label(
            self,
            textvariable=self.inventory_result_text,
            font=('Arial', 12),
            fg='darkblue',
            wraplength=500,
            justify=tk.LEFT
        ).pack(pady=10, padx=10)

    def search_by_author(self):
        """Executes the query for the author's name."""
        author_part = self.author_name_entry.get().strip()
        self.inventory_result_text.set("Searching...")
        self.status_text.set("Searching books by author...")
        self.update()

        if not author_part:
            self.inventory_result_text.set("Please provide an author name!")
            self.status_text.set("Error: Author name required.")
            return

        sql_query = """SELECT B.title, B.stock_quantity, A.first_name, A.last_name 
                        FROM Books B 
                        JOIN Book_authors BA ON B.id = BA.book_id 
                        JOIN Authors A ON BA.author_id = A.id 
                        WHERE UPPER(A.first_name) LIKE UPPER(:name) OR UPPER(A.last_name) LIKE UPPER(:name)"""

        try:
            with oracledb.connect(user=USERNAME, password=PASSWORD, dsn=CONNECT_STRING) as connection:
                with connection.cursor() as cursor:

                    cursor.execute(sql_query, name=f"%{author_part}%")

                    rows = cursor.fetchall()

                    if not rows:
                        result = f"No results found for author'{author_part}'."
                    else:
                        result_list = ["**Results:**"]
                        total_stock = 0

                        for title, stock_quantity, first_name, last_name in rows:
                            title_str = str(title).strip() if title is not None else "N/A Cím"
                            stock_int = int(stock_quantity) if isinstance(stock_quantity, (int, float)) else 0
                            author_full_name = f"{str(first_name).strip()} {str(last_name).strip()}"

                            result_list.append(
                                f"- Author: {author_full_name} | Title: '{title_str}' | In stock: {stock_int}")
                            total_stock += stock_int

                        result = "\n".join(result_list)

                    self.inventory_result_text.set(result)
                    self.status_text.set(f"Author search complete. Number of results:{len(rows)}")

        except oracledb.Error as error:
            hiba_üzenet = f"Oracle Database Error: {error}"
            self.inventory_result_text.set("Database error occurred. See main window status indicator.")
            self.status_text.set(f"ERROR: Database error occurred during search! {error}")
            messagebox.showerror("Database Error", hiba_üzenet)



class GenreSearchWindow(tk.Toplevel):
    """
    Separate window for searching books by genre name.
    """

    def __init__(self, master, status_text_var):
        super().__init__(master)
        self.title("4. Search Books by Genre")
        self.geometry("600x350")
        self.resizable(True, True)
        self.status_text = status_text_var
        self.create_widgets()

    def create_widgets(self):

        tk.Label(self, text="Genre name (or part of it):", font=('Arial', 11, 'bold')).pack(pady=(20, 5))

        self.genre_name_entry = tk.Entry(self, width=50, font=('Arial', 10))
        self.genre_name_entry.pack(pady=5, padx=10)

        tk.Button(
            self,
            text="Search by Genre",
            command=self.search_by_genre,
            bg='#FFD700',
            font=('Arial', 11, 'bold')
        ).pack(pady=15)

        self.inventory_result_text = tk.StringVar()
        self.inventory_result_text.set("Please enter a genre name.")

        tk.Label(
            self,
            textvariable=self.inventory_result_text,
            font=('Arial', 12),
            fg='orange',
            wraplength=550,
            justify=tk.LEFT
        ).pack(pady=10, padx=10)

    def search_by_genre(self):
        """Executes the query for the genre name."""
        genre_part = self.genre_name_entry.get().strip()
        self.inventory_result_text.set("Searching...")
        self.status_text.set("Searching books by genre...")
        self.update()

        if not genre_part:
            self.inventory_result_text.set("Please provide a genre name!")
            self.status_text.set("Error: Genre name required.")
            return

        sql_query = """SELECT B.title, B.stock_quantity, A.first_name, A.last_name, G.name AS genre_name 
                        FROM Books B 
                        JOIN Book_authors BA ON B.id = BA.book_id  
                        JOIN Authors A ON BA.author_id = A.id      
                        JOIN Book_genres BG ON B.id = BG.book_id   
                        JOIN Genres G ON BG.genre_id = G.id       
                        WHERE UPPER(G.name) LIKE UPPER(:genre)"""

        try:
            with oracledb.connect(user=USERNAME, password=PASSWORD, dsn=CONNECT_STRING) as connection:
                with connection.cursor() as cursor:

                    cursor.execute(sql_query, genre=f"%{genre_part}%")

                    rows = cursor.fetchall()

                    if not rows:
                        result = f"No results found for genre'{genre_part}'."
                    else:
                        result_list = ["**Results:**"]
                        total_stock = 0

                        for title, stock_quantity, first_name, last_name, genre_name in rows:
                            title_str = str(title).strip() if title is not None else "N/A Title"
                            stock_int = int(stock_quantity) if isinstance(stock_quantity, (int, float)) else 0
                            author_full_name = f"{str(first_name).strip()} {str(last_name).strip()}"
                            genre_str = str(genre_name).strip()

                            result_list.append(
                                f"- Genre: {genre_str} | Author: {author_full_name} | Title: '{title_str}' | In stock: {stock_int}")
                            total_stock += stock_int

                        #result_list.append("\n**Összes darabszám a találatok alapján:** " + str(total_stock) + " db")
                        result = "\n".join(result_list)

                    self.inventory_result_text.set(result)
                    self.status_text.set(f"Genre search complete. Number of results: {len(rows)}")

        except oracledb.Error as error:
            hiba_üzenet = f"Oracle Database Error:{error}"
            self.inventory_result_text.set("Database error occurred. See main window status indicator.")
            self.status_text.set(f"ERROR: Database error occurred during search! {error}")
            messagebox.showerror("Database Error", hiba_üzenet)

class BookDetailsWindow(tk.Toplevel):
    """
    Separate window for searching detailed book data (supplier, price) based on title.
    """

    def __init__(self, master, status_text_var):
        super().__init__(master)
        self.title("5. Search Book Details")
        self.geometry("600x350")
        self.resizable(True, True)
        self.status_text = status_text_var
        self.create_widgets()

    def create_widgets(self):

        tk.Label(self, text="Book title (or part of it):", font=('Arial', 11, 'bold')).pack(pady=(20, 5))

        self.book_title_entry = tk.Entry(self, width=50, font=('Arial', 10))
        self.book_title_entry.pack(pady=5, padx=10)

        tk.Button(
            self,
            text="Query Details",
            command=self.get_book_details,
            bg='#9ACD32',
            font=('Arial', 11, 'bold')
        ).pack(pady=15)

        self.details_result_text = tk.StringVar()
        self.details_result_text.set("Please enter the title of the book you are looking for.")

        tk.Label(
            self,
            textvariable=self.details_result_text,
            font=('Arial', 12),
            fg='green',
            wraplength=550,
            justify=tk.LEFT
        ).pack(pady=10, padx=10)

    def get_book_details(self):
        """Executes the query for detailed book data."""
        title_part = self.book_title_entry.get().strip()
        self.details_result_text.set("Searching...")
        self.status_text.set("Querying book details...")
        self.update()

        if not title_part:
            self.details_result_text.set("Please provide a book title!")
            self.status_text.set("Error: Book title required.")
            return

        sql_query = """SELECT B.title, A.first_name, A.last_name, S.name AS supplier_name, B.price
                        FROM Books B 
                        JOIN Book_authors BA ON B.id = BA.book_id 
                        JOIN Authors A ON BA.author_id = A.id      
                        JOIN Suppliers S ON B.supplier_id = S.id
                        WHERE UPPER(B.title) LIKE UPPER(:title)"""

        try:
            with oracledb.connect(user=USERNAME, password=PASSWORD, dsn=CONNECT_STRING) as connection:
                with connection.cursor() as cursor:

                    cursor.execute(sql_query, title=f"%{title_part}%")

                    rows = cursor.fetchall()

                    if not rows:
                        result = f"No results for title '{title_part}'."
                    else:
                        result_list = ["**Book Details:**"]

                        for title, first_name, last_name, supplier_name, unit_price in rows:
                            title_str = str(title).strip() if title is not None else "N/A Cím"
                            author_full_name = f"{str(first_name).strip()} {str(last_name).strip()}"
                            supplier_str = str(supplier_name).strip()
                            price_float = float(unit_price) if unit_price is not None else 0.0

                            result_list.append(f"\n--- {title_str} ---")
                            result_list.append(f"  Author: {author_full_name}")
                            result_list.append(f"  Supplier: {supplier_str}")
                            result_list.append(f"  Unit Price: {price_float:,.0f} $")

                        result = "\n".join(result_list)

                    self.details_result_text.set(result)
                    self.status_text.set(f"Detailed query complete. Number of results: {len(rows)}")

        except oracledb.Error as error:
            hiba_üzenet = f"Oracle Database Error: {error}"
            self.details_result_text.set("Database error occurred. See main window status indicator.")
            self.status_text.set(f"ERROR: Database error occurred during search! {error}")
            messagebox.showerror("Database Error", hiba_üzenet)


# --------------------------------------------------------------

# --- MAIN WINDOW CLASS ---

class MainWindow:
    """
    Main window containing the menu items (buttons).
    """

    def __init__(self, master):
        self.master = master
        master.title("Main Menu - Oracle Database Functions")
        master.geometry("400x300")

        self.status_text = tk.StringVar()
        self.status_text.set("Ready. Select a function.")

        self.create_widgets()

    def create_widgets(self):
        """Creates the main menu buttons."""

        tk.Label(self.master, text="Select a function:", font=('Arial', 12, 'bold')).pack(pady=20)

        # 1. Button: General SQL Query
        tk.Button(
            self.master,
            text="1. General SQL Query (SELECT)",
            command=lambda: self.open_new_window(GenericSQLWindow),
            width=35,
            bg='#ADD8E6'
        ).pack(pady=10)

        # 2. Button: Book Inventory Search
        tk.Button(
            self.master,
            text="2. Search by Book Title",
            command=lambda: self.open_new_window(InventoryWindow),
            width=35,
            bg='#90EE90'
        ).pack(pady=10)

        # 3. Button: Search by Author
        tk.Button(
            self.master,
            text="3. Search by Author Name",
            command=lambda: self.open_new_window(AuthorSearchWindow),
            width=35,
            bg='#90D7EE'
        ).pack(pady=10)

        # 4. Button: Search by Genre
        tk.Button(
            self.master,
            text="4. Search by Genre",
            command=lambda: self.open_new_window(GenreSearchWindow),
            width=35,
            bg='#FFD700'
        ).pack(pady=10)

        # 5. Button: Detailed Book Data
        tk.Button(
            self.master,
            text="5. Detailed Book Data",
            command=lambda: self.open_new_window(BookDetailsWindow),
            width=35,
            bg='#9ACD32'
        ).pack(pady=10)

        # Status indicator at the bottom
        tk.Label(
            self.master,
            textvariable=self.status_text,
            fg='darkgreen',
            bd=1,
            relief=tk.SUNKEN,
            anchor='w'
        ).pack(side=tk.BOTTOM, fill=tk.X)

    def open_new_window(self, WindowClass):
        """General function for opening new windows."""
        try:
            WindowClass(self.master, self.status_text)
            self.status_text.set(f"'{WindowClass.__name__}' window opened.")
        except Exception as e:
            messagebox.showerror("Window Error", f"Failed to open window: {e}")


# --- Run Main Program ---
if __name__ == "__main__":
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()