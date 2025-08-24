# gui.py
import tkinter as tk
from tkinter import filedialog, messagebox
import logic  # changed from cipher_improved
import os

class App(tk.Tk):
    # main app window for the encryptor
    def __init__(self):
        super().__init__()
        self.title("File Encryptor / Decryptor")
        self.geometry("500x350")

        self.input_file_path = tk.StringVar()
        self.output_file_path = tk.StringVar()
        self.password = tk.StringVar()
        
        self.create_widgets()

    def create_widgets(self):
        # makes and places all the ui stuff
        
        # main frame
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # input file selection
        input_frame = tk.LabelFrame(main_frame, text="1. Select File", padx=5, pady=5)
        input_frame.pack(fill=tk.X, pady=5)

        input_entry = tk.Entry(input_frame, textvariable=self.input_file_path, state='readonly', width=50)
        input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        input_button = tk.Button(input_frame, text="Browse...", command=self.select_input_file)
        input_button.pack(side=tk.RIGHT)

        # output file selection
        output_frame = tk.LabelFrame(main_frame, text="2. Set Output File", padx=5, pady=5)
        output_frame.pack(fill=tk.X, pady=5)

        output_entry = tk.Entry(output_frame, textvariable=self.output_file_path, width=50)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        output_button = tk.Button(output_frame, text="Browse...", command=self.select_output_file)
        output_button.pack(side=tk.RIGHT)

        # password entry
        password_frame = tk.LabelFrame(main_frame, text="3. Enter Password", padx=5, pady=5)
        password_frame.pack(fill=tk.X, pady=5)

        password_entry = tk.Entry(password_frame, textvariable=self.password, show="*")
        password_entry.pack(fill=tk.X, expand=True)
        
        # action buttons
        action_frame = tk.Frame(main_frame, pady=10)
        action_frame.pack(fill=tk.X)

        encrypt_button = tk.Button(action_frame, text="Encrypt", command=self.encrypt, bg="#d4edda", fg="#155724")
        encrypt_button.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        decrypt_button = tk.Button(action_frame, text="Decrypt", command=self.decrypt, bg="#f8d7da", fg="#721c24")
        decrypt_button.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))

    def select_input_file(self):
        # opens dialog to select an input file
        filepath = filedialog.askopenfilename()
        if filepath:
            self.input_file_path.set(filepath)
            
            # auto-suggest an output file name
            path, filename = os.path.split(filepath)
            if '.enc' in filename:
                suggested_name = filename.replace('.enc', '.dec')
            else:
                suggested_name = filename + ".enc"
            self.output_file_path.set(os.path.join(path, suggested_name))

    def select_output_file(self):
        # opens dialog to select an output file
        filepath = filedialog.asksaveasfilename()
        if filepath:
            self.output_file_path.set(filepath)

    def validate_inputs(self) -> bool:
        # checks if user filled everything out
        if not self.input_file_path.get():
            messagebox.showerror("Error", "Please select an input file.")
            return False
        if not self.output_file_path.get():
            messagebox.showerror("Error", "Please specify an output file.")
            return False
        if not self.password.get():
            messagebox.showerror("Error", "Please enter a password.")
            return False
        return True

    def encrypt(self):
        # runs the encryption
        if self.validate_inputs():
            success = logic.encrypt_file(
                self.password.get(),
                self.input_file_path.get(),
                self.output_file_path.get()
            )
            if success:
                messagebox.showinfo("Success", "File encrypted successfully!")
            else:
                messagebox.showerror("Failed", "Encryption failed. Check console for details.")

    def decrypt(self):
        # runs the decryption
        if self.validate_inputs():
            success = logic.decrypt_file(
                self.password.get(),
                self.input_file_path.get(),
                self.output_file_path.get()
            )
            if success:
                messagebox.showinfo("Success", "File decrypted successfully!")
            else:
                messagebox.showerror("Failed", "Decryption failed. Check console for details. (Wrong password?)")

if __name__ == "__main__":
    app = App()
    app.mainloop()