"""
========================================================================
💰 SMART EXPENSE TRACKER
========================================================================
A beginner-friendly, clean, and modern desktop Expense Tracker 
built using Python and Tkinter.

Key Features:
- Modern Flat UI design with soft colors and clean fonts.
- Add, delete, and clear expenses.
- Automatic saving and loading to CSV file.
- Live search by expense name.
- Live category filters.
- Detailed input validation to prevent crashes.
- Double confirmation prompts to protect user data.
- Export all data to custom CSV files.
========================================================================
"""

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog
import csv
import datetime
import os

# ========================================================================
# 1. STYLE & COLOR CONFIGURATION
# ========================================================================
# Modern light-themed colors
BG_COLOR = "#F5F9FF"       # Soft bluish-white window background
CARD_COLOR = "#FFFFFF"     # Pure white container background
TEXT_COLOR = "#2C3E50"     # Dark slate gray for primary text
SUB_TEXT_COLOR = "#7F8C8D" # Medium gray for secondary labels
BORDER_COLOR = "#DCDCDC"   # Light gray for subtle outlines

# Button colors (Normal Color, Hover Color)
BTN_GREEN = ("#2ECC71", "#27AE60")   # Add button
BTN_ORANGE = ("#E67E22", "#D35400")  # Delete button
BTN_RED = ("#E74C3C", "#C0392B")     # Clear button
BTN_BLUE = ("#3498DB", "#2980B9")    # Export button
BTN_GRAY = ("#95A5A6", "#7F8C8D")    # Exit button

# CSV file name for automatic saving and loading
DATA_FILE = "expenses_data.csv"

# ========================================================================
# 2. GLOBAL STATE VARIABLES
# ========================================================================
expenses = []       # List of dictionaries: [{"name": str, "category": str, "amount": float}]
total_spent = 0.0   # Current total amount spent

# ========================================================================
# 3. HELPER & LOGIC FUNCTIONS
# ========================================================================

def load_data():
    """Loads expenses from the local CSV file when the application starts."""
    global expenses, total_spent
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, mode="r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                expenses = []
                for row in reader:
                    if "name" in row and "category" in row and "amount" in row:
                        expenses.append({
                            "name": row["name"],
                            "category": row["category"],
                            "amount": float(row["amount"])
                        })
            # Calculate the initial total based on loaded items
            total_spent = sum(item["amount"] for item in expenses)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load existing data: {str(e)}")

def save_data():
    """Saves the current list of expenses to the local CSV file."""
    try:
        with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["name", "category", "amount"])
            writer.writeheader()
            for exp in expenses:
                writer.writerow(exp)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save data automatically: {str(e)}")

def validate_input(name, amount_str):
    """Validates the user's input before adding it. Returns (is_valid, parsed_amount)."""
    # 1. Check for empty expense name
    if not name.strip():
        messagebox.showerror("Validation Error", "Expense Name cannot be empty!")
        return False, 0.0
        
    # 2. Check for empty amount
    if not amount_str.strip():
        messagebox.showerror("Validation Error", "Amount cannot be empty!")
        return False, 0.0
        
    # 3. Validate that amount is a number
    try:
        amount = float(amount_str)
        # 4. Check for positive amount
        if amount <= 0:
            messagebox.showerror("Validation Error", "Amount must be a positive number greater than 0!")
            return False, 0.0
        return True, amount
    except ValueError:
        messagebox.showerror("Validation Error", "Amount must be a valid number (e.g., 150, 45.50)!")
        return False, 0.0

def update_total():
    """Updates the labels displaying total spent and total number of expenses."""
    total_label.config(text=f"Total Spent: Rs. {total_spent:.2f}")
    count_label.config(text=f"Total Expenses: {len(expenses)}")

def update_display(event=None):
    """Refreshes the Treeview list based on active search text and category filter."""
    # Clear all current items from the Treeview
    for item in tree.get_children():
        tree.delete(item)
        
    # Get active search term and filter category
    search_term = search_entry.get().strip().lower()
    selected_cat = filter_combo.get()
    
    # Loop and insert matching items with their original index as the row ID (iid)
    for idx, exp in enumerate(expenses):
        matches_search = search_term in exp["name"].lower()
        matches_cat = (selected_cat == "All" or exp["category"] == selected_cat)
        
        if matches_search and matches_cat:
            tree.insert(
                "", 
                "end", 
                iid=str(idx), 
                values=(exp["name"], exp["category"], f"Rs. {exp['amount']:.2f}")
            )

# ========================================================================
# 4. USER INTERACTION FUNCTIONS
# ========================================================================

def add_expense():
    """Adds a new expense after passing all validation steps."""
    global total_spent
    name = name_entry.get()
    amount_str = amount_entry.get()
    category = category_combo.get()
    
    # Validate user input
    is_valid, amount = validate_input(name, amount_str)
    if not is_valid:
        return
        
    # If category is empty, default to "Other"
    if not category:
        category = "Other"
        
    # Create the expense item
    new_expense = {
        "name": name.strip(),
        "category": category,
        "amount": amount
    }
    
    # Add to list
    expenses.append(new_expense)
    
    # Basic math calculation as requested: total = total + amount
    total_spent = total_spent + amount
    
    # Save, update visual lists, update totals
    save_data()
    update_display()
    update_total()
    
    # Clear entries for next input
    name_entry.delete(0, tk.END)
    amount_entry.delete(0, tk.END)
    category_combo.set("Food") # Reset dropdown
    
    # Show success notification
    messagebox.showinfo("Success", f"Expense '{new_expense['name']}' added successfully!")

def delete_expense():
    """Deletes the selected expense from the table."""
    global total_spent
    # Check if a row is selected
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Delete Warning", "Please select an expense from the table to delete.")
        return
        
    # Fetch the list index from row ID (iid)
    idx = int(selected_item[0])
    exp_to_delete = expenses[idx]
    
    # Ask for confirmation
    confirm = messagebox.askyesno(
        "Confirm Delete", 
        f"Are you sure you want to delete '{exp_to_delete['name']}' of Rs. {exp_to_delete['amount']:.2f}?"
    )
    if not confirm:
        return
        
    # Basic math calculation as requested: total = total - amount
    total_spent = total_spent - exp_to_delete["amount"]
    
    # Remove from global state
    expenses.pop(idx)
    
    # Save and update UI
    save_data()
    update_display()
    update_total()
    
    messagebox.showinfo("Deleted", "Expense deleted successfully!")

def clear_expenses():
    """Clears all expenses from the application after confirmation."""
    global expenses, total_spent
    if not expenses:
        messagebox.showinfo("Info", "There are no expenses to clear.")
        return
        
    # Ask for confirmation
    confirm = messagebox.askyesno(
        "Confirm Clear All", 
        "⚠️ WARNING: Are you sure you want to delete ALL expenses?\nThis action cannot be undone."
    )
    if not confirm:
        return
        
    # Reset state
    expenses = []
    total_spent = 0.0
    
    # Save changes and update display
    save_data()
    update_display()
    update_total()
    
    messagebox.showinfo("Cleared", "All expenses cleared successfully!")

def export_to_csv():
    """Allows the user to export all current expenses to a custom CSV file location."""
    if not expenses:
        messagebox.showwarning("Export Warning", "No expenses available to export.")
        return
        
    # Open save file dialog
    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        title="Export Expenses File"
    )
    
    if not file_path:
        return # User cancelled
        
    try:
        with open(file_path, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["name", "category", "amount"])
            writer.writeheader()
            for exp in expenses:
                writer.writerow(exp)
        messagebox.showinfo("Export Success", f"Successfully exported all expenses to:\n{file_path}")
    except Exception as e:
        messagebox.showerror("Export Error", f"Failed to export data: {str(e)}")

# ========================================================================
# 5. MODERN UI SETUP & BUILD
# ========================================================================

def create_custom_button(parent, text, colors, command):
    """Creates a modern flat button widget with custom background colors and hover effects."""
    normal_color, hover_color = colors
    btn = tk.Button(
        parent,
        text=text,
        bg=normal_color,
        fg="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        bd=0,
        activebackground=hover_color,
        activeforeground="#FFFFFF",
        cursor="hand2",
        padx=12,
        pady=6,
        command=command
    )
    # Bind hover animations
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover_color))
    btn.bind("<Leave>", lambda e: btn.configure(bg=normal_color))
    return btn

def center_window(window, width, height):
    """Centers the application window on the screen."""
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")

# --- Initialize Root Window ---
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Smart Expense Tracker")
    root.configure(bg=BG_COLOR)
    center_window(root, 720, 580)
    root.resizable(False, False) # Keep layout fixed and perfect

    # --- Setup ttk Styles ---
    style = ttk.Style()
    style.theme_use("clam") # Choose modern baseline theme to customize

    # Custom styled Treeview
    style.configure("Treeview", 
                    background="#FFFFFF", 
                    foreground=TEXT_COLOR, 
                    fieldbackground="#FFFFFF", 
                    font=("Segoe UI", 10),
                    rowheight=26)
    style.configure("Treeview.Heading", 
                    background="#ECF0F1", 
                    foreground=TEXT_COLOR, 
                    font=("Segoe UI", 10, "bold"),
                    relief="flat",
                    borderwidth=0)
    style.map("Treeview", 
              background=[("selected", "#3498DB")], 
              foreground=[("selected", "#FFFFFF")])

    # --- Main Frame Layout (Padding) ---
    main_frame = tk.Frame(root, bg=BG_COLOR)
    main_frame.pack(fill="both", expand=True, padx=20, pady=20)

    # --- 1. HEADER SECTION ---
    header_card = tk.Frame(main_frame, bg=CARD_COLOR, bd=0, highlightthickness=1, highlightbackground=BORDER_COLOR)
    header_card.pack(fill="x", pady=(0, 15))

    header_padding = tk.Frame(header_card, bg=CARD_COLOR, padx=15, pady=10)
    header_padding.pack(fill="x")

    title_label = tk.Label(
        header_padding, 
        text="💸 Smart Expense Tracker", 
        font=("Segoe UI", 16, "bold"), 
        fg=TEXT_COLOR, 
        bg=CARD_COLOR
    )
    title_label.pack(side="left")

    # Display current date
    current_date_str = datetime.date.today().strftime("%B %d, %Y")
    date_label = tk.Label(
        header_padding, 
        text=f"📅 {current_date_str}", 
        font=("Segoe UI", 10, "italic"), 
        fg=SUB_TEXT_COLOR, 
        bg=CARD_COLOR
    )
    date_label.pack(side="right")

    # --- 2. WORKSPACE CONTAINER (Middle) ---
    workspace_frame = tk.Frame(main_frame, bg=BG_COLOR)
    workspace_frame.pack(fill="both", expand=True)

    # --- Left Column: Expense Form Card ---
    form_card = tk.Frame(
        workspace_frame, 
        bg=CARD_COLOR, 
        bd=0, 
        highlightthickness=1, 
        highlightbackground=BORDER_COLOR, 
        padx=15, 
        pady=15,
        width=280
    )
    form_card.pack(side="left", fill="both", expand=False)
    form_card.pack_propagate(False) # Keep width fixed at 280

    # Form Header
    form_title = tk.Label(
        form_card, 
        text="Add New Expense", 
        font=("Segoe UI", 12, "bold"), 
        fg=TEXT_COLOR, 
        bg=CARD_COLOR
    )
    form_title.pack(anchor="w", pady=(0, 15))

    # Name field
    name_lbl = tk.Label(form_card, text="Expense Name", font=("Segoe UI", 10), fg=TEXT_COLOR, bg=CARD_COLOR)
    name_lbl.pack(anchor="w", pady=(5, 2))
    name_entry = tk.Entry(
        form_card, 
        font=("Segoe UI", 10), 
        bg="#FFFFFF", 
        fg=TEXT_COLOR, 
        relief="flat", 
        highlightthickness=1, 
        highlightbackground=BORDER_COLOR, 
        highlightcolor=BTN_BLUE[0],
        insertbackground=TEXT_COLOR
    )
    name_entry.pack(fill="x", pady=(0, 10))

    # Category field
    cat_lbl = tk.Label(form_card, text="Category", font=("Segoe UI", 10), fg=TEXT_COLOR, bg=CARD_COLOR)
    cat_lbl.pack(anchor="w", pady=(5, 2))
    category_combo = ttk.Combobox(
        form_card, 
        values=["Food", "Transport", "Shopping", "Bills", "Entertainment", "Education", "Other"],
        state="readonly",
        font=("Segoe UI", 10)
    )
    category_combo.set("Food")
    category_combo.pack(fill="x", pady=(0, 10))

    # Amount field
    amount_lbl = tk.Label(form_card, text="Amount (Rs.)", font=("Segoe UI", 10), fg=TEXT_COLOR, bg=CARD_COLOR)
    amount_lbl.pack(anchor="w", pady=(5, 2))
    amount_entry = tk.Entry(
        form_card, 
        font=("Segoe UI", 10), 
        bg="#FFFFFF", 
        fg=TEXT_COLOR, 
        relief="flat", 
        highlightthickness=1, 
        highlightbackground=BORDER_COLOR, 
        highlightcolor=BTN_BLUE[0],
        insertbackground=TEXT_COLOR
    )
    amount_entry.pack(fill="x", pady=(0, 20))

    # Add button
    add_btn = create_custom_button(form_card, "➕ Add Expense", BTN_GREEN, add_expense)
    add_btn.pack(fill="x", pady=(10, 0))

    # --- Right Column: Search + Table ---
    right_column = tk.Frame(workspace_frame, bg=BG_COLOR)
    right_column.pack(side="right", fill="both", expand=True, padx=(15, 0))

    # Search & Filter Frame
    filter_card = tk.Frame(
        right_column, 
        bg=CARD_COLOR, 
        bd=0, 
        highlightthickness=1, 
        highlightbackground=BORDER_COLOR, 
        padx=10, 
        pady=8
    )
    filter_card.pack(fill="x", pady=(0, 10))

    # Live Search entry
    search_lbl = tk.Label(filter_card, text="🔍 Search:", font=("Segoe UI", 10), fg=TEXT_COLOR, bg=CARD_COLOR)
    search_lbl.pack(side="left", padx=(0, 5))
    search_entry = tk.Entry(
        filter_card, 
        font=("Segoe UI", 10), 
        bg="#FFFFFF", 
        fg=TEXT_COLOR, 
        relief="flat", 
        highlightthickness=1, 
        highlightbackground=BORDER_COLOR, 
        highlightcolor=BTN_BLUE[0],
        width=15
    )
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
    # Bind search keypress for live filtering
    search_entry.bind("<KeyRelease>", update_display)

    # Category filter combo
    filter_lbl = tk.Label(filter_card, text="Filter:", font=("Segoe UI", 10), fg=TEXT_COLOR, bg=CARD_COLOR)
    filter_lbl.pack(side="left", padx=(0, 5))
    filter_combo = ttk.Combobox(
        filter_card, 
        values=["All", "Food", "Transport", "Shopping", "Bills", "Entertainment", "Education", "Other"],
        state="readonly",
        font=("Segoe UI", 9),
        width=12
    )
    filter_combo.set("All")
    filter_combo.pack(side="left")
    # Bind combobox selection for live filtering
    filter_combo.bind("<<ComboboxSelected>>", update_display)

    # Table Container (with Scrollbar)
    table_card = tk.Frame(right_column, bg=CARD_COLOR, bd=0, highlightthickness=1, highlightbackground=BORDER_COLOR)
    table_card.pack(fill="both", expand=True)

    tree_scroll = ttk.Scrollbar(table_card, orient="vertical")
    tree_scroll.pack(side="right", fill="y")

    tree = ttk.Treeview(
        table_card, 
        columns=("name", "category", "amount"), 
        show="headings", 
        yscrollcommand=tree_scroll.set,
        selectmode="browse"
    )
    tree.pack(fill="both", expand=True)
    tree_scroll.config(command=tree.yview)

    # Configure tree columns
    tree.heading("name", text="Expense Name")
    tree.heading("category", text="Category")
    tree.heading("amount", text="Amount")

    tree.column("name", width=180, anchor="w")
    tree.column("category", width=110, anchor="center")
    tree.column("amount", width=100, anchor="e")

    # --- 3. BOTTOM SUMMARY & ACTIONS DASHBOARD ---
    dashboard_card = tk.Frame(
        main_frame, 
        bg=CARD_COLOR, 
        bd=0, 
        highlightthickness=1, 
        highlightbackground=BORDER_COLOR, 
        padx=15, 
        pady=12
    )
    dashboard_card.pack(fill="x", pady=(15, 0))

    # Left summary stats
    stats_container = tk.Frame(dashboard_card, bg=CARD_COLOR)
    stats_container.pack(side="left")

    total_label = tk.Label(
        stats_container, 
        text="Total Spent: Rs. 0.00", 
        font=("Segoe UI", 12, "bold"), 
        fg="#27AE60", 
        bg=CARD_COLOR
    )
    total_label.pack(anchor="w")

    count_label = tk.Label(
        stats_container, 
        text="Total Expenses: 0", 
        font=("Segoe UI", 10), 
        fg=SUB_TEXT_COLOR, 
        bg=CARD_COLOR
    )
    count_label.pack(anchor="w")

    # Right buttons
    btn_container = tk.Frame(dashboard_card, bg=CARD_COLOR)
    btn_container.pack(side="right")

    delete_btn = create_custom_button(btn_container, "🗑️ Delete Selected", BTN_ORANGE, delete_expense)
    delete_btn.pack(side="left", padx=5)

    clear_btn = create_custom_button(btn_container, "❌ Clear All", BTN_RED, clear_expenses)
    clear_btn.pack(side="left", padx=5)

    export_btn = create_custom_button(btn_container, "📥 Export CSV", BTN_BLUE, export_to_csv)
    export_btn.pack(side="left", padx=5)

    exit_btn = create_custom_button(btn_container, "🚪 Exit", BTN_GRAY, root.destroy)
    exit_btn.pack(side="left", padx=5)

    # ========================================================================
    # 6. APP STARTUP LOAD
    # ========================================================================
    load_data()       # Load saved data if file exists
    update_display()  # Populate Treeview
    update_total()    # Display loaded totals

    # Start the application loop
    root.mainloop()
