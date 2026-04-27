import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json
import os
from crypto_utils import encrypt_data, decrypt_data
import secrets
import string

VAULT_FILE = "vault.enc"


class ShadowVaultGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🛡️ ShadowVault Pro v3.0")
        self.root.geometry("500x450")
        self.root.configure(bg="#1e1e1e")  # Dark background
        self.master_pw = ""
        self.login_screen()

    def login_screen(self):
        self.clear_screen()
        tk.Label(self.root, text="SHADOW VAULT", font=("Arial", 20, "bold")).pack(pady=20)

        tk.Label(self.root, text="Enter Master Password:").pack()
        self.pw_entry = tk.Entry(self.root, show="*")
        self.pw_entry.pack(pady=10)

        tk.Button(self.root, text="Unlock Vault", command=self.unlock, width=20, bg="green", fg="white").pack(pady=10)

    def unlock(self):
        password = self.pw_entry.get()
        if not os.path.exists(VAULT_FILE):
            messagebox.showinfo("New Vault", "No vault found. Creating a new one with this password!")
            self.master_pw = password
            self.main_menu()
            return

        try:
            with open(VAULT_FILE, "r") as f:
                decrypt_data(f.read(), password)
            self.master_pw = password
            self.main_menu()
        except:
            messagebox.showerror("Access Denied", "Incorrect Master Password!")

    def main_menu(self):
        self.clear_screen()
        tk.Label(self.root, text="Vault Dashboard", font=("Arial", 16)).pack(pady=10)

        # Buttons
        tk.Button(self.root, text="➕ Add New Password", command=self.add_password,
                  width=25, bg="#333333", fg="white", font=("Arial", 10, "bold")).pack(pady=5)
        tk.Button(self.root, text="🔍 View All Passwords", command=self.view_passwords, width=25).pack(pady=5)
        tk.Button(self.root, text="🎲 Generate Secure Pass", command=self.quick_gen, width=25).pack(pady=5)
        tk.Button(self.root, text="🚪 Exit", command=self.root.quit, width=25, bg="red", fg="white").pack(pady=20)

    def add_password(self):
        # We use 'parent=self.root' to make sure the pop-up stays attached to our app
        site = simpledialog.askstring("Input", "Website Name:", parent=self.root)

        # If user hits 'Cancel' or enters nothing, stop here
        if not site:
            return

        pw = simpledialog.askstring("Input", f"Enter Password for {site}\n(or type 'gen' for a random one):",
                                    parent=self.root)

        # If user hits 'Cancel' on password, stop here
        if not pw:
            return

        if pw.lower() == 'gen':
            alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
            pw = ''.join(secrets.choice(alphabet) for _ in range(16))
            messagebox.showinfo("Generated", f"Your Secure Password:\n{pw}", parent=self.root)

        # --- Load, Update, Save Logic ---
        try:
            data = {}
            if os.path.exists(VAULT_FILE):
                with open(VAULT_FILE, "r") as f:
                    data = json.loads(decrypt_data(f.read(), self.master_pw))

            data[site] = pw
            with open(VAULT_FILE, "w") as f:
                f.write(encrypt_data(json.dumps(data), self.master_pw))

            messagebox.showinfo("Success", f"Locked {site} into vault!", parent=self.root)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}", parent=self.root)

    def view_passwords(self):
        if not os.path.exists(VAULT_FILE):
            messagebox.showwarning("Empty", "Vault is empty!")
            return

        with open(VAULT_FILE, "r") as f:
            data = json.loads(decrypt_data(f.read(), self.master_pw))

        # Create a new pop-up window for the table
        view_win = tk.Toplevel(self.root)
        view_win.title("Stored Passwords")

        tree = ttk.Treeview(view_win, columns=("Website", "Password"), show='headings')
        tree.heading("Website", text="Website")
        tree.heading("Password", text="Password")

        for site, pw in data.items():
            tree.insert("", tk.END, values=(site, pw))

        tree.pack(expand=True, fill='both')

    def quick_gen(self):
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        pass_str = ''.join(secrets.choice(alphabet) for _ in range(16))
        messagebox.showinfo("Secure Pass", f"Suggested Password:\n\n{pass_str}")

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ShadowVaultGUI(root)
    root.mainloop()