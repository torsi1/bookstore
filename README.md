# Bookstore Database Management System (Oracle SQL & Python)

A robust, object-oriented desktop application designed to manage and query a bookstore's relational database. This project integrates a Python-based graphical user interface (GUI) with high-performance Oracle database systems to handle inventory, author data, and detailed book information.

## 🚀 Key Features
* **Multi-View Architecture:** Uses a modular `Toplevel` window system to handle different administrative tasks (Inventory, Author Search, Genre Search, and Book Details).
* **Advanced Relational Querying:** Implements complex 4-table SQL `JOIN` operations across `Books`, `Authors`, `Genres`, and `Suppliers`.
* **Dynamic Data Rendering:** Features a `Treeview` component for rendering SQL result sets with automatic column mapping.
* **Security-First Approach:** Prevents SQL injection by using **parameterized queries** for all user-inputted search fields.
* **Real-time Feedback:** A built-in status bar provides immediate system updates, query success confirmations, and error handling.

## 🛠️ Technical Stack
* **Language:** Python 3.x
* **Database Driver:** `oracledb` (Thin mode)
* **GUI Framework:** Tkinter
* **Database System:** Oracle DB

## 🏗️ Architectural Highlights

### 1. Object-Oriented Programming (OOP)
The application follows a clean OOP structure. Each functional window (e.g., `InventoryWindow`, `GenreSearchWindow`) inherits from `tk.Toplevel`. This makes the codebase modular, readable, and easy to extend with new database functions.

### 2. Data Integrity & Security
To ensure the application is "production-ready," I implemented:
* **Parameterized Queries:** Ensuring user input is treated strictly as data, not executable code.
* **Error Handling:** Using `try-except` blocks specifically for `oracledb.Error` to catch and report connection or syntax issues without crashing the app.

### 3. Decoupled UI State
The application utilizes `tk.StringVar` and manual UI updates (`self.update()`) to manage state. This ensures that the user is informed of long-running database operations through the status bar in real-time.

## 🚥 Getting Started

### Prerequisites
* Python 3.10+
* `oracledb` library
* Access to an Oracle Database (DSN configured in the script)

### Installation & Usage
1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/yourusername/bookstore-db-system.git](https://github.com/yourusername/bookstore-db-system.git)
    ```
2.  **Install dependencies:**
    ```bash
    pip install oracledb
    ```
3.  **Run the application:**
    ```bash
    python konyesbolt_adatbazis.py
    ```

## 📈 Future Roadmap
* **Asynchronous Execution:** Moving database calls to background threads to keep the UI perfectly fluid during heavy network requests.
* **Environment Variables:** Moving credentials to `.env` files for enhanced security.
* **Containerization:** Adding a `Dockerfile` to simplify deployment and environment consistency.

---
*Developed as a demonstration of SQL integration and GUI development in Python.*
