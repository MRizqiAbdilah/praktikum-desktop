# import tkinter as tk 
# from tkinter import messagebox
# from PIL import Image, ImageTk

# photo = None
# root = None
# lbl_gambar = None
# btn_test = None

# # Fungsi untuk menampilkan gambar tertentu
# def tampilkan_gambar():
#     global photo, root, lbl_gambar, btn_test
    
#     try:
#         # Ganti dengan path gambar Anda
#         img = Image.open("image.png")
        
#         # Sembunyikan tombol 
#         btn_test.pack_forget()
        
#         # Dapatkan ukuran jendela
#         window_width = root.winfo_width()
#         window_height = root.winfo_height()
        
#         # Ubah ukuran gambar agar memenuhi jendela
#         img = img.resize((window_width,window_height), Image.Resampling.LANCZOS)
        
#         photo = ImageTk.PhotoImage(img)
#         lbl_gambar.config(image=photo)
#         lbl_gambar.pack(fill=tk.BOTH, expand=True)
        
#     except Exception as e:
#         messagebox.showerror("Error", f"Gagal membuka gambar: {str(e)}")
#         btn_test.pack(expand=True)

# def main():
#     global lbl_gambar, btn_test, root
    
#     root = tk.Tk() 
#     root.title("Welcome to Rizqi World") 
#     root.geometry("400x500")
    
#     # Label gambar (awalnya tersembunyi)
#     lbl_gambar = tk.Label(root, bg="lightgray")
    
#     # Tombol untuk menampilkan gambar
#     btn_test = tk.Button(root, text="Uji Nyalimu", command=tampilkan_gambar, padx=10, pady=10, font=("Arial", 12)) 
#     btn_test.pack(expand=True)
    
#     root.mainloop()

# if __name__ == "__main__":
#     main()

import tkinter as tk
from database import init_database, insert_default_data
from views.view_admin_dashboard import AdminDashboard
from views.view_login import LoginView
from views.view_mahasiswa_dashboard import MahasiswaDashboard
from views.view_dosen_dashboard import DosenDashboard
from views.view_dosen_mode_dashboard import DosenModeDashboard
from views.view_dosen_pembimbing_dashboard import DosenPembimbingDashboard
from views.view_register import RegisterView
from views.theme import apply_theme

class AbsensiApp:
    """Main Application"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.resizable(False, False)
        apply_theme(self.root)
        
        # Initialize database
        init_database()
        insert_default_data()
        
        # Start with login
        self.show_login()
    
    def show_login(self):
        """Show login view"""
        self.clear_window()
        LoginView(self.root, self.on_login_success, self.show_register)

    def show_register(self):
        """Show register view"""
        self.clear_window()
        RegisterView(self.root, self.on_login_success, self.show_login)
    
    def on_login_success(self, user):
        """Called when login is successful"""
        self.clear_window()
        
        if user['role'] == 'admin':
            AdminDashboard(self.root, user, self.show_login)
        elif user['role'] == 'mahasiswa':
            MahasiswaDashboard(self.root, user, self.show_login)
        elif user['role'] == 'dosen':
            self.show_dosen_mode(user)

    def show_dosen_mode(self, user):
        """Show mode picker for lecturer users."""
        self.clear_window()
        DosenModeDashboard(
            self.root,
            user,
            self.show_login,
            lambda: self.show_dosen_pengampu(user),
            lambda: self.show_dosen_pembimbing(user),
        )

    def show_dosen_pengampu(self, user):
        """Open lecturer course dashboard."""
        self.clear_window()
        DosenDashboard(
            self.root,
            user,
            lambda: self.show_dosen_mode(user),
            logout_text="Pilih Mode",
        )

    def show_dosen_pembimbing(self, user):
        """Open academic advisor dashboard."""
        self.clear_window()
        DosenPembimbingDashboard(
            self.root,
            user,
            lambda: self.show_dosen_mode(user),
            logout_text="Pilih Mode",
        )
    
    def clear_window(self):
        """Clear window widgets"""
        self.root.unbind("<Return>")
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AbsensiApp()
    app.run()
