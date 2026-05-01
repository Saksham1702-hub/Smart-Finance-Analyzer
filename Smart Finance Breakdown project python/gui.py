import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from datetime import datetime

from data_handler import (
    save_user, validate_user, save_transaction,
    load_transactions, get_next_id, delete_transaction_by_id
)
from calculations import (
    DEFAULT_BUDGET, get_total_income, get_total_expense,
    get_savings, get_monthly_spend, get_highest_category,
    get_budget_left, get_budget_alert, get_anomaly_alert,
    get_subscription_alert, get_badge
)
from charts import (
    show_category_pie_chart, show_monthly_trend,
    show_expense_heatmap, show_correlation_chart
)


# ── Palette ────────────────────────────────────────────────────────────────────
BG        = "#0B1120"   # darkest navy — window background
SURFACE   = "#161F35"   # card / panel background
SURFACE2  = "#1C2844"   # slightly lighter surface for nested panels
BORDER    = "#263354"   # subtle border / separator colour
PRIMARY   = "#6366F1"   # indigo
PRIMARY_D = "#4F46E5"   # darker indigo (hover)
ACCENT    = "#06B6D4"   # cyan
ACCENT_D  = "#0891B2"   # darker cyan (hover)
SUCCESS   = "#34D399"   # green  (income)
DANGER    = "#F87171"   # red    (expense)
WARNING   = "#FBBF24"   # amber  (budget alerts)
PURPLE    = "#A78BFA"   # purple (subscriptions)
ORANGE    = "#FB923C"   # orange (highest category)
TEXT      = "#E2E8F0"   # primary text
MUTED     = "#64748B"   # muted labels
ENTRY_BG  = "#0F1929"   # input field background


class FinanceApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Smart Finance Analyzer")
        self.root.geometry("1150x680+100+60")
        self.root.resizable(True, True)
        self.root.configure(bg=BG)

        self.is_fullscreen   = False
        self.current_screen  = None
        self.current_user_id = None
        self.current_username = None
        self.monthly_budget  = DEFAULT_BUDGET

        # Expose palette as instance attrs (used in helper methods)
        self.bg_color     = BG
        self.card_color   = SURFACE
        self.primary      = PRIMARY
        self.accent       = ACCENT
        self.text         = TEXT
        self.muted_text   = MUTED
        self.entry_bg     = ENTRY_BG
        self.income_color = SUCCESS
        self.expense_color = DANGER

        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)

        self._apply_ttk_styles()
        self.show_login_screen()

    # ── TTK global styles ───────────────────────────────────────────────────────
    def _apply_ttk_styles(self):
        style = ttk.Style()
        style.theme_use("default")

        style.configure("Treeview",
            background=SURFACE2, foreground=TEXT,
            fieldbackground=SURFACE2, rowheight=30, borderwidth=0,
            font=("Segoe UI", 10))
        style.map("Treeview", background=[("selected", PRIMARY)])
        style.configure("Treeview.Heading",
            background=BORDER, foreground=MUTED,
            font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", BORDER)])

        style.configure("Vertical.TScrollbar",
            background=SURFACE2, troughcolor=BG,
            arrowcolor=MUTED, bordercolor=BG)

        style.configure("TCombobox",
            fieldbackground=ENTRY_BG, background=ENTRY_BG,
            foreground=TEXT, selectbackground=PRIMARY,
            selectforeground=TEXT, arrowcolor=MUTED)
        style.map("TCombobox",
            fieldbackground=[("readonly", ENTRY_BG)],
            foreground=[("readonly", TEXT)])

    # ── Helpers ─────────────────────────────────────────────────────────────────
    def toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)

    def exit_fullscreen(self, event=None):
        self.is_fullscreen = False
        self.root.attributes("-fullscreen", False)

    def clear_screen(self):
        if self.current_screen:
            self.current_screen.destroy()

    # Thin coloured top-border on a card
    def _add_card_stripe(self, parent, color):
        tk.Frame(parent, bg=color, height=3).pack(fill="x")

    # Section title inside a card
    def _section_title(self, parent, text, icon=""):
        row = tk.Frame(parent, bg=parent.cget("bg"))
        row.pack(fill="x", padx=16, pady=(14, 8))
        tk.Label(row, text=icon, bg=parent.cget("bg"),
                 fg=ACCENT, font=("Segoe UI", 13)).pack(side="left")
        tk.Label(row, text=f"  {text}", bg=parent.cget("bg"),
                 fg=TEXT, font=("Segoe UI", 13, "bold")).pack(side="left")

    def create_entry(self, parent, label, show=None):
        tk.Label(parent, text=label, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9, "bold"), anchor="w").pack(fill="x", padx=40, pady=(8, 2))
        wrap = tk.Frame(parent, bg=BORDER, pady=1)
        wrap.pack(fill="x", padx=40, pady=(0, 4))
        entry = tk.Entry(wrap, bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                         relief="flat", font=("Segoe UI", 11), show=show,
                         highlightthickness=0)
        entry.pack(fill="x", padx=1, ipady=9)
        return entry

    def create_small_entry(self, parent, label, row, col):
        frame = tk.Frame(parent, bg=parent.cget("bg"))
        frame.grid(row=row, column=col, padx=6, pady=5, sticky="ew")
        tk.Label(frame, text=label, bg=parent.cget("bg"), fg=MUTED,
                 font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x")
        wrap = tk.Frame(frame, bg=BORDER, pady=1)
        wrap.pack(fill="x", pady=(3, 0))
        entry = tk.Entry(wrap, bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                         relief="flat", font=("Segoe UI", 10), highlightthickness=0)
        entry.pack(fill="x", padx=1, ipady=7)
        parent.columnconfigure(col, weight=1)
        return entry

    def create_small_combobox(self, parent, label, row, col, values, editable=False):
        frame = tk.Frame(parent, bg=parent.cget("bg"))
        frame.grid(row=row, column=col, padx=6, pady=5, sticky="ew")
        tk.Label(frame, text=label, bg=parent.cget("bg"), fg=MUTED,
                 font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x")
        combo = ttk.Combobox(frame, values=values, font=("Segoe UI", 10),
                             state="normal" if editable else "readonly")
        combo.pack(fill="x", ipady=5, pady=(3, 0))
        parent.columnconfigure(col, weight=1)
        return combo

    def _btn(self, parent, text, bg, fg, cmd, padx=0, pady=0, ipady=8):
        b = tk.Button(parent, text=text, bg=bg, fg=fg,
                      activebackground=bg, activeforeground=fg,
                      relief="flat", font=("Segoe UI", 10, "bold"),
                      cursor="hand2", command=cmd, bd=0)
        b.pack(fill="x", padx=padx, pady=pady, ipady=ipady)
        # Subtle hover darkening
        def on_enter(e): b.config(bg=self._darken(bg))
        def on_leave(e): b.config(bg=bg)
        b.bind("<Enter>", on_enter)
        b.bind("<Leave>", on_leave)
        return b

    def _darken(self, hex_color):
        """Return a slightly darker version of a hex colour."""
        hex_color = hex_color.lstrip("#")
        r, g, b = (int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        factor = 0.82
        return "#{:02x}{:02x}{:02x}".format(int(r*factor), int(g*factor), int(b*factor))

    def create_dashboard_card(self, parent, title, value, color, icon=""):
        outer = tk.Frame(parent, bg=BORDER, pady=1, padx=1)
        outer.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        card = tk.Frame(outer, bg=SURFACE)
        card.pack(fill="both", expand=True)
        self._add_card_stripe(card, color)

        tk.Label(card, text=icon, bg=SURFACE, fg=color,
                 font=("Segoe UI", 16)).pack(anchor="w", padx=15, pady=(10, 0))
        tk.Label(card, text=title, bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=15, pady=(2, 0))
        val_lbl = tk.Label(card, text=value, bg=SURFACE, fg=color,
                           font=("Segoe UI", 20, "bold"))
        val_lbl.pack(anchor="w", padx=15, pady=(2, 14))
        return val_lbl

    def _sidebar_btn(self, parent, text, bg, fg, cmd, pady=(0, 8)):
        b = tk.Button(parent, text=text, bg=bg, fg=fg,
                      activebackground=self._darken(bg), activeforeground=fg,
                      relief="flat", font=("Segoe UI", 10, "bold"),
                      cursor="hand2", command=cmd, bd=0, anchor="w", padx=14)
        b.pack(fill="x", padx=14, pady=pady, ipady=9)
        b.bind("<Enter>", lambda e: b.config(bg=self._darken(bg)))
        b.bind("<Leave>", lambda e: b.config(bg=bg))
        return b

    # ── LOGIN SCREEN ────────────────────────────────────────────────────────────
    def show_login_screen(self):
        self.clear_screen()
        self.current_user_id = None
        self.current_username = None

        screen = tk.Frame(self.root, bg=BG)
        screen.pack(fill="both", expand=True)
        self.current_screen = screen

        # Left decorative panel
        left = tk.Frame(screen, bg=PRIMARY, width=380)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        tk.Label(left, text="💰", bg=PRIMARY, fg="white",
                 font=("Segoe UI", 54)).place(relx=0.5, rely=0.35, anchor="center")
        tk.Label(left, text="Smart Finance", bg=PRIMARY, fg="white",
                 font=("Segoe UI", 22, "bold")).place(relx=0.5, rely=0.50, anchor="center")
        tk.Label(left, text="Track · Budget · Grow", bg=PRIMARY, fg="#C7D2FE",
                 font=("Segoe UI", 12)).place(relx=0.5, rely=0.57, anchor="center")

        # Decorative circles
        for rely, size, alpha in [(0.08, 120, "#5254CC"), (0.90, 90, "#5254CC")]:
            c = tk.Label(left, bg=alpha, width=size//8, height=size//16)
            c.place(relx=0.85, rely=rely, anchor="center")

        # Right login form
        right = tk.Frame(screen, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        form_wrap = tk.Frame(right, bg=SURFACE, bd=0)
        form_wrap.place(relx=0.5, rely=0.5, anchor="center", width=380, height=430)

        self._add_card_stripe(form_wrap, ACCENT)

        tk.Label(form_wrap, text="Welcome back 👋", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(20, 2), padx=30, anchor="w")
        tk.Label(form_wrap, text="Sign in to your account", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(padx=30, anchor="w", pady=(0, 16))

        self.username_entry = self.create_entry(form_wrap, "Username")
        self.password_entry = self.create_entry(form_wrap, "Password", show="*")

        self.login_status = tk.Label(form_wrap, text="", bg=SURFACE, fg=DANGER,
                                     font=("Segoe UI", 9))
        self.login_status.pack(pady=(4, 0))

        self._btn(form_wrap, "Sign In", ACCENT, BG, self.handle_login, padx=40, pady=(8, 6), ipady=10)
        self._btn(form_wrap, "Create New Account", SURFACE2, TEXT, self.show_signup_screen, padx=40, pady=(0, 20), ipady=10)

    def handle_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            self.login_status.config(text="Please enter username and password.")
            return
        user = validate_user(username, password)
        if user is None:
            self.login_status.config(text="Invalid username or password.")
            return
        self.current_user_id = str(user["_id"])
        self.current_username = user["username"]
        self.show_dashboard_screen(self.current_username)

    # ── SIGNUP SCREEN ───────────────────────────────────────────────────────────
    def show_signup_screen(self):
        self.clear_screen()

        screen = tk.Frame(self.root, bg=BG)
        screen.pack(fill="both", expand=True)
        self.current_screen = screen

        # Left panel (same as login)
        left = tk.Frame(screen, bg=PRIMARY, width=380)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Label(left, text="✨", bg=PRIMARY, fg="white",
                 font=("Segoe UI", 54)).place(relx=0.5, rely=0.35, anchor="center")
        tk.Label(left, text="Join Smart Finance", bg=PRIMARY, fg="white",
                 font=("Segoe UI", 20, "bold")).place(relx=0.5, rely=0.50, anchor="center")
        tk.Label(left, text="Start tracking today", bg=PRIMARY, fg="#C7D2FE",
                 font=("Segoe UI", 12)).place(relx=0.5, rely=0.57, anchor="center")

        right = tk.Frame(screen, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        form_wrap = tk.Frame(right, bg=SURFACE)
        form_wrap.place(relx=0.5, rely=0.5, anchor="center", width=400, height=570)

        self._add_card_stripe(form_wrap, PRIMARY)

        tk.Label(form_wrap, text="Create Account", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(pady=(20, 2), padx=35, anchor="w")
        tk.Label(form_wrap, text="Fill in your details below", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 10)).pack(padx=35, anchor="w", pady=(0, 10))

        self.fullname_entry          = self.create_entry(form_wrap, "Full Name")
        self.signup_username_entry   = self.create_entry(form_wrap, "Username")
        self.email_entry             = self.create_entry(form_wrap, "Email")
        self.signup_password_entry   = self.create_entry(form_wrap, "Password", show="*")
        self.confirm_password_entry  = self.create_entry(form_wrap, "Confirm Password", show="*")

        self.signup_status = tk.Label(form_wrap, text="", bg=SURFACE, fg=DANGER,
                                      font=("Segoe UI", 9))
        self.signup_status.pack(pady=(4, 0))

        self._btn(form_wrap, "Create Account", PRIMARY, "white", self.handle_signup, padx=40, pady=(8, 6), ipady=10)
        self._btn(form_wrap, "← Back to Login", SURFACE2, TEXT, self.show_login_screen, padx=40, pady=(0, 20), ipady=10)

    def handle_signup(self):
        full_name        = self.fullname_entry.get().strip()
        username         = self.signup_username_entry.get().strip()
        email            = self.email_entry.get().strip()
        password         = self.signup_password_entry.get().strip()
        confirm_password = self.confirm_password_entry.get().strip()

        if not all([full_name, username, email, password, confirm_password]):
            self.signup_status.config(text="Please fill all fields.", fg=DANGER); return
        if "@" not in email or "." not in email:
            self.signup_status.config(text="Please enter a valid email address.", fg=DANGER); return
        if len(password) < 4:
            self.signup_status.config(text="Password must be at least 4 characters.", fg=DANGER); return
        if password != confirm_password:
            self.signup_status.config(text="Passwords do not match.", fg=DANGER); return

        if save_user(full_name, username, email, password):
            self.signup_status.config(text="Account created! Go back to login.", fg=SUCCESS)
            for e in [self.fullname_entry, self.signup_username_entry,
                      self.email_entry, self.signup_password_entry, self.confirm_password_entry]:
                e.delete(0, tk.END)
        else:
            self.signup_status.config(text="Username or email already exists.", fg=DANGER)

    # ── TRANSACTION BACKEND ─────────────────────────────────────────────────────
    def get_next_transaction_id(self):
        return get_next_id(self.current_user_id)

    def add_transaction(self):
        if self.current_user_id is None:
            self.form_status.config(text="Please login first.", fg=DANGER); return

        date  = self.transaction_date.get().strip()
        ttype = self.transaction_type.get().strip()
        cat   = self.transaction_category.get().strip()
        amt   = self.transaction_amount.get().strip()
        pay   = self.transaction_payment.get().strip()
        note  = self.transaction_note.get().strip()

        if not all([date, ttype, cat, amt, pay]):
            self.form_status.config(text="Please fill all required fields.", fg=DANGER); return
        try:
            datetime.strptime(date, "%d-%m-%Y")
        except ValueError:
            self.form_status.config(text="Date must be in DD-MM-YYYY format.", fg=DANGER); return

        ttype = ttype.capitalize()
        if ttype not in ["Income", "Expense"]:
            self.form_status.config(text="Type must be Income or Expense.", fg=DANGER); return
        try:
            amt = float(amt)
        except ValueError:
            self.form_status.config(text="Amount must be a valid number.", fg=DANGER); return
        if amt <= 0:
            self.form_status.config(text="Amount must be greater than 0.", fg=DANGER); return
        if len(cat) < 2:
            self.form_status.config(text="Category must be at least 2 characters.", fg=DANGER); return
        if len(pay) < 2:
            self.form_status.config(text="Payment mode must be valid.", fg=DANGER); return

        save_transaction({
            "ID": self.get_next_transaction_id(), "Date": date, "Type": ttype,
            "Category": cat.title(), "Amount": amt, "Payment": pay.title(), "Note": note
        }, self.current_user_id)

        self.load_table_data()
        self.clear_transaction_form()
        self.form_status.config(text="✓ Transaction saved successfully.", fg=SUCCESS)

    def delete_transaction(self):
        if self.current_user_id is None:
            self.form_status.config(text="Please login first.", fg=DANGER); return
        sel = self.transaction_table.focus()
        if not sel:
            self.form_status.config(text="Select a transaction to delete.", fg=DANGER); return
        values = self.transaction_table.item(sel, "values")
        if not values:
            self.form_status.config(text="Select a transaction to delete.", fg=DANGER); return
        delete_transaction_by_id(values[0], self.current_user_id)
        self.load_table_data()
        self.clear_transaction_form()
        self.form_status.config(text="✓ Transaction deleted.", fg=SUCCESS)

    def clear_transaction_form(self):
        self.transaction_date.delete(0, tk.END)
        self.transaction_type.set("")
        self.transaction_category.set("")
        self.transaction_amount.delete(0, tk.END)
        self.transaction_payment.set("")
        self.transaction_note.delete(0, tk.END)

    def _insert_rows(self, df):
        for _, row in df.iterrows():
            tag = "income" if str(row["Type"]).lower() == "income" else "expense"
            self.transaction_table.insert("", "end",
                values=(row["ID"], row["Date"], row["Type"], row["Category"],
                        row["Amount"], row["Payment"], row["Note"]),
                tags=(tag,))

    def load_table_data(self):
        for r in self.transaction_table.get_children():
            self.transaction_table.delete(r)
        self._insert_rows(load_transactions(self.current_user_id))
        self.update_dashboard_cards()

    def update_dashboard_cards(self):
        df = load_transactions(self.current_user_id)
        self.income_value.config(text=f"₹{int(get_total_income(df))}")
        self.expense_value.config(text=f"₹{int(get_total_expense(df))}")
        self.savings_value.config(text=f"₹{int(get_savings(df))}")
        self.budget_value.config(text=f"₹{int(get_budget_left(df, self.monthly_budget))}")
        self.monthly_spend_value.config(text=f"₹{int(get_monthly_spend(df))}")
        self.highest_category_value.config(text=str(get_highest_category(df)))
        if hasattr(self, "budget_display_label"):
            self.budget_display_label.config(text=f"₹{int(self.monthly_budget)}")
        self.update_smart_insights(df)

    def update_smart_insights(self, df=None):
        if df is None:
            df = load_transactions(self.current_user_id)
        self.budget_alert_label.config(text=get_budget_alert(df, self.monthly_budget))
        self.anomaly_alert_label.config(text=get_anomaly_alert(df))
        self.subscription_alert_label.config(text=get_subscription_alert(df))
        self.badge_value_label.config(text=f"  {get_badge(df)}  ")

    def change_budget(self):
        new = simpledialog.askfloat(
            "Change Budget", f"Current: ₹{int(self.monthly_budget)}\n\nEnter new monthly budget:",
            minvalue=1, parent=self.root)
        if new is not None:
            self.monthly_budget = new
            self.update_dashboard_cards()
            messagebox.showinfo("Updated", f"Budget set to ₹{int(self.monthly_budget)}")

    def display_dataframe_in_table(self, df):
        for r in self.transaction_table.get_children():
            self.transaction_table.delete(r)
        self._insert_rows(df)

    def search_transactions(self):
        df = load_transactions(self.current_user_id)
        kw   = self.search_entry.get().strip().lower()
        cat  = self.filter_category.get().strip().lower()
        tt   = self.filter_type.get().strip().lower()
        mon  = self.filter_month.get().strip()

        if kw:
            df = df[df.astype(str).apply(
                lambda r: r.str.lower().str.contains(kw, regex=False).any(), axis=1)]
        if cat:
            df = df[df["Category"].astype(str).str.lower().str.contains(cat, regex=False)]
        if tt:
            df = df[df["Type"].astype(str).str.lower().str.contains(tt, regex=False)]
        if mon:
            dt = df["Date"].astype(str)
            try:
                if mon.isdigit():
                    df = df[dt.str.split("-").str[1].astype(int) == int(mon)]
                else:
                    df = df[dt.str.contains(mon, regex=False)]
            except Exception:
                self.form_status.config(text="Invalid month filter.", fg=DANGER); return

        self.display_dataframe_in_table(df)
        self.form_status.config(text=f"✓ {len(df)} result(s) found.", fg=ACCENT)

    def reset_filters(self):
        for e in [self.search_entry, self.filter_category, self.filter_type, self.filter_month]:
            e.delete(0, tk.END)
        self.load_table_data()
        self.form_status.config(text="Filters reset.", fg=ACCENT)

    def open_category_pie_chart(self):
        show_category_pie_chart(load_transactions(self.current_user_id))
    def open_monthly_trend(self):
        show_monthly_trend(load_transactions(self.current_user_id))
    def open_expense_heatmap(self):
        show_expense_heatmap(load_transactions(self.current_user_id))
    def open_correlation_chart(self):
        show_correlation_chart(load_transactions(self.current_user_id))

    def export_csv(self):
        df = load_transactions(self.current_user_id)
        if df.empty:
            messagebox.showwarning("No Data", "No transactions to export."); return
        fn = f"transactions_{self.current_username}.csv"
        df.to_csv(fn, index=False)
        messagebox.showinfo("Exported", f"Saved to {fn}")

    # ── DASHBOARD ───────────────────────────────────────────────────────────────
    def show_dashboard_screen(self, username="User"):
        self.clear_screen()

        screen = tk.Frame(self.root, bg=BG)
        screen.pack(fill="both", expand=True)
        self.current_screen = screen

        # ── Top header bar ──────────────────────────────────────────────────────
        header = tk.Frame(screen, bg=SURFACE, height=58)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Thin accent line at very top
        tk.Frame(screen, bg=PRIMARY, height=3).place(x=0, y=0, relwidth=1)

        tk.Label(header, text="💰  Smart Finance Analyzer", bg=SURFACE, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=20, pady=14)

        # Right side of header
        right_header = tk.Frame(header, bg=SURFACE)
        right_header.pack(side="right", padx=18)

        # User pill
        user_pill = tk.Frame(right_header, bg=SURFACE2, padx=12, pady=4)
        user_pill.pack(side="right", pady=10, padx=(8, 0))
        tk.Label(user_pill, text=f"👤  {username}", bg=SURFACE2, fg=TEXT,
                 font=("Segoe UI", 10, "bold")).pack()

        # ── Body ────────────────────────────────────────────────────────────────
        body = tk.Frame(screen, bg=BG)
        body.pack(fill="both", expand=True)

        # ── Sidebar ─────────────────────────────────────────────────────────────
        sidebar = tk.Frame(body, bg=SURFACE, width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Sidebar top logo area
        logo_area = tk.Frame(sidebar, bg=PRIMARY, height=56)
        logo_area.pack(fill="x")
        logo_area.pack_propagate(False)
        tk.Label(logo_area, text="📊  Dashboard", bg=PRIMARY, fg="white",
                 font=("Segoe UI", 11, "bold")).pack(expand=True)

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x")

        # Budget section in sidebar
        budget_section = tk.Frame(sidebar, bg=SURFACE)
        budget_section.pack(fill="x", padx=14, pady=(18, 6))
        tk.Label(budget_section, text="MONTHLY BUDGET", bg=SURFACE, fg=MUTED,
                 font=("Segoe UI", 7, "bold")).pack(anchor="w")
        self.budget_display_label = tk.Label(budget_section, text=f"₹{int(self.monthly_budget)}",
                 bg=SURFACE, fg=WARNING, font=("Segoe UI", 18, "bold"))
        self.budget_display_label.pack(anchor="w")

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=14, pady=6)

        # Sidebar nav buttons
        self._sidebar_btn(sidebar, "✏  Change Budget",  PRIMARY,  "white", self.change_budget)
        self._sidebar_btn(sidebar, "📥  Export CSV",    SURFACE2, TEXT,   self.export_csv)

        # Logout at bottom
        tk.Frame(sidebar, bg=BORDER, height=1).pack(side="bottom", fill="x", padx=14, pady=6)
        self._sidebar_btn(sidebar, "⎋  Logout", "#EF4444", "white",
                          self.show_login_screen, pady=(0, 16))

        # ── Scrollable main area ─────────────────────────────────────────────────
        main_area = tk.Frame(body, bg=BG)
        main_area.pack(side="left", fill="both", expand=True)

        canvas = tk.Canvas(main_area, bg=BG, highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)

        vsb = ttk.Scrollbar(main_area, orient="vertical", command=canvas.yview)
        vsb.pack(side="right", fill="y")
        canvas.configure(yscrollcommand=vsb.set)

        dash = tk.Frame(canvas, bg=BG)
        win  = canvas.create_window((0, 0), window=dash, anchor="nw")

        dash.bind("<Configure>",  lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        pad = {"padx": 14, "pady": 6}

        # ── KPI card rows ────────────────────────────────────────────────────────
        row1 = tk.Frame(dash, bg=BG)
        row1.pack(fill="x", **pad)
        self.income_value  = self.create_dashboard_card(row1, "Total Income",  "₹0",  SUCCESS, "💚")
        self.expense_value = self.create_dashboard_card(row1, "Total Expense", "₹0",  DANGER,  "🔴")
        self.savings_value = self.create_dashboard_card(row1, "Savings",       "₹0",  ACCENT,  "💎")
        self.budget_value  = self.create_dashboard_card(row1, "Budget Left",   "₹0",  WARNING, "🎯")

        row2 = tk.Frame(dash, bg=BG)
        row2.pack(fill="x", padx=14, pady=(0, 6))
        self.monthly_spend_value    = self.create_dashboard_card(row2, "Monthly Spend",    "₹0",   PURPLE, "📅")
        self.highest_category_value = self.create_dashboard_card(row2, "Highest Category", "None", ORANGE, "🏆")

        # ── Middle row: form + right panel ───────────────────────────────────────
        mid = tk.Frame(dash, bg=BG)
        mid.pack(fill="x", padx=14, pady=(0, 8))

        # Add Transaction card
        form_card_outer = tk.Frame(mid, bg=BORDER, pady=1, padx=1)
        form_card_outer.pack(side="left", fill="both", expand=True, padx=(0, 6))
        form_card = tk.Frame(form_card_outer, bg=SURFACE)
        form_card.pack(fill="both", expand=True)
        self._add_card_stripe(form_card, ACCENT)
        self._section_title(form_card, "Add Transaction", "➕")

        form_inner = tk.Frame(form_card, bg=SURFACE)
        form_inner.pack(fill="x", padx=12)

        self.transaction_date     = self.create_small_entry(form_inner, "Date (DD-MM-YYYY)", 0, 0)
        self.transaction_type     = self.create_small_combobox(form_inner, "Type", 0, 1, ["Income", "Expense"])
        self.transaction_category = self.create_small_combobox(form_inner, "Category", 1, 0,
            ["Food","Travel","Shopping","Rent","Salary","Entertainment",
             "Health","Education","Bills","Subscription","Other"], editable=True)
        self.transaction_amount   = self.create_small_entry(form_inner, "Amount (₹)", 1, 1)
        self.transaction_payment  = self.create_small_combobox(form_inner, "Payment Mode", 2, 0,
            ["Cash","UPI","Card","Bank Transfer","Net Banking","Other"], editable=True)
        self.transaction_note     = self.create_small_entry(form_inner, "Note", 2, 1)

        self.form_status = tk.Label(form_card, text="", bg=SURFACE, fg=ACCENT,
                                    font=("Segoe UI", 9))
        self.form_status.pack(pady=(6, 4))

        btn_row = tk.Frame(form_card, bg=SURFACE)
        btn_row.pack(fill="x", padx=14, pady=(0, 14))
        for i, (lbl, bg, fg, cmd) in enumerate([
            ("  ✓ Add",    ACCENT,    BG,     self.add_transaction),
            ("  🗑 Delete", "#EF4444", "white", self.delete_transaction),
            ("  ✕ Clear",  SURFACE2,  TEXT,   self.clear_transaction_form),
        ]):
            b = tk.Button(btn_row, text=lbl, bg=bg, fg=fg,
                          activebackground=self._darken(bg), activeforeground=fg,
                          relief="flat", font=("Segoe UI", 9, "bold"),
                          cursor="hand2", command=cmd, bd=0)
            b.grid(row=0, column=i, padx=4, sticky="ew", ipady=8)
            b.bind("<Enter>", lambda e, b=b, c=bg: b.config(bg=self._darken(c)))
            b.bind("<Leave>", lambda e, b=b, c=bg: b.config(bg=c))
            btn_row.columnconfigure(i, weight=1)

        # Right panel: Search + Insights
        right_panel_outer = tk.Frame(mid, bg=BORDER, pady=1, padx=1)
        right_panel_outer.pack(side="left", fill="both", expand=True, padx=(6, 0))
        right_panel = tk.Frame(right_panel_outer, bg=SURFACE)
        right_panel.pack(fill="both", expand=True)
        self._add_card_stripe(right_panel, PRIMARY)
        self._section_title(right_panel, "Search & Filter", "🔎")

        srch = tk.Frame(right_panel, bg=SURFACE)
        srch.pack(fill="x", padx=12)
        self.search_entry    = self.create_small_entry(srch, "Keyword",        0, 0)
        self.filter_category = self.create_small_entry(srch, "Category",       0, 1)
        self.filter_type     = self.create_small_entry(srch, "Type",           1, 0)
        self.filter_month    = self.create_small_entry(srch, "Month (1–12)",   1, 1)

        sb_row = tk.Frame(right_panel, bg=SURFACE)
        sb_row.pack(fill="x", padx=14, pady=(4, 10))
        for i, (lbl, bg, fg, cmd) in enumerate([
            ("  🔍 Search", ACCENT,    BG,   self.search_transactions),
            ("  ↺ Reset",  SURFACE2, TEXT,  self.reset_filters),
        ]):
            b = tk.Button(sb_row, text=lbl, bg=bg, fg=fg,
                          activebackground=self._darken(bg), activeforeground=fg,
                          relief="flat", font=("Segoe UI", 9, "bold"),
                          cursor="hand2", command=cmd, bd=0)
            b.grid(row=0, column=i, padx=4, sticky="ew", ipady=8)
            b.bind("<Enter>", lambda e, b=b, c=bg: b.config(bg=self._darken(c)))
            b.bind("<Leave>", lambda e, b=b, c=bg: b.config(bg=c))
            sb_row.columnconfigure(i, weight=1)

        # Insights box
        ins = tk.Frame(right_panel, bg=SURFACE2)
        ins.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        tk.Frame(ins, bg=WARNING, height=2).pack(fill="x")

        tk.Label(ins, text="  ⚡ Smart Alerts", bg=SURFACE2, fg=TEXT,
                 font=("Segoe UI", 11, "bold"), anchor="w").pack(fill="x", padx=10, pady=(10, 6))

        self.budget_alert_label = tk.Label(ins, text="", bg=SURFACE2, fg=WARNING,
            font=("Segoe UI", 9), anchor="w", wraplength=320, justify="left")
        self.budget_alert_label.pack(fill="x", padx=10, pady=2)

        self.anomaly_alert_label = tk.Label(ins, text="", bg=SURFACE2, fg=ACCENT,
            font=("Segoe UI", 9), anchor="w", wraplength=320, justify="left")
        self.anomaly_alert_label.pack(fill="x", padx=10, pady=2)

        self.subscription_alert_label = tk.Label(ins, text="", bg=SURFACE2, fg=PURPLE,
            font=("Segoe UI", 9), anchor="w", wraplength=320, justify="left")
        self.subscription_alert_label.pack(fill="x", padx=10, pady=2)

        badge_row = tk.Frame(ins, bg=SURFACE2)
        badge_row.pack(fill="x", padx=10, pady=(8, 10))
        tk.Label(badge_row, text="🏅 Badge:", bg=SURFACE2, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        self.badge_value_label = tk.Label(badge_row, text="  Beginner Tracker  ",
            bg=PRIMARY, fg="white", font=("Segoe UI", 9, "bold"))
        self.badge_value_label.pack(side="left", padx=8)

        # ── Analysis Tools row ───────────────────────────────────────────────────
        tools_outer = tk.Frame(dash, bg=BORDER, pady=1, padx=1)
        tools_outer.pack(fill="x", padx=14, pady=(0, 8))
        tools_card = tk.Frame(tools_outer, bg=SURFACE)
        tools_card.pack(fill="both")
        self._add_card_stripe(tools_card, PURPLE)
        self._section_title(tools_card, "Analysis Tools", "📈")

        tb = tk.Frame(tools_card, bg=SURFACE)
        tb.pack(fill="x", padx=14, pady=(0, 14))
        for i, (lbl, bg, fg, cmd) in enumerate([
            ("🥧  Category Pie",   ACCENT,    BG,    self.open_category_pie_chart),
            ("📉  Monthly Trend",  PRIMARY,   "white", self.open_monthly_trend),
            ("🌡  Expense Heatmap", PURPLE,   BG,    self.open_expense_heatmap),
            ("🔗  Correlation",    ORANGE,    BG,    self.open_correlation_chart),
        ]):
            b = tk.Button(tb, text=lbl, bg=bg, fg=fg,
                          activebackground=self._darken(bg), activeforeground=fg,
                          relief="flat", font=("Segoe UI", 9, "bold"),
                          cursor="hand2", command=cmd, bd=0)
            b.grid(row=0, column=i, padx=5, sticky="ew", ipady=10)
            b.bind("<Enter>", lambda e, b=b, c=bg: b.config(bg=self._darken(c)))
            b.bind("<Leave>", lambda e, b=b, c=bg: b.config(bg=c))
            tb.columnconfigure(i, weight=1)

        # ── Transaction Table ────────────────────────────────────────────────────
        tbl_outer = tk.Frame(dash, bg=BORDER, pady=1, padx=1)
        tbl_outer.pack(fill="x", padx=14, pady=(0, 14))
        tbl_card = tk.Frame(tbl_outer, bg=SURFACE)
        tbl_card.pack(fill="both")
        self._add_card_stripe(tbl_card, SUCCESS)
        self._section_title(tbl_card, "Transaction Statements", "📋")

        tbl_wrap = tk.Frame(tbl_card, bg=SURFACE)
        tbl_wrap.pack(fill="x", padx=14, pady=(0, 14))

        cols = ("ID", "Date", "Type", "Category", "Amount", "Payment", "Note")
        self.transaction_table = ttk.Treeview(tbl_wrap, columns=cols, show="headings", height=8)

        self.transaction_table.tag_configure("income",  foreground=SUCCESS)
        self.transaction_table.tag_configure("expense", foreground=DANGER)

        col_widths = {"ID": 45, "Date": 100, "Type": 80,
                      "Category": 110, "Amount": 90, "Payment": 110, "Note": 180}
        for col in cols:
            self.transaction_table.heading(col, text=col)
            self.transaction_table.column(col, width=col_widths.get(col, 100), anchor="center")

        self.transaction_table.pack(side="left", fill="x", expand=True)

        ts = ttk.Scrollbar(tbl_wrap, orient="vertical", command=self.transaction_table.yview)
        ts.pack(side="right", fill="y")
        self.transaction_table.configure(yscrollcommand=ts.set)

        self.load_table_data()

    def run(self):
        self.root.mainloop()