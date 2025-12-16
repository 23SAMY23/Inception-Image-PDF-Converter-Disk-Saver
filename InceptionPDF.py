import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
import sys
import threading
import re
from PIL import Image

# --- 🎨 THEME: "INCEPTION" DARK MODE ---
COLOR_BG = "#0f0f0f"       # Void Black
COLOR_FRAME = "#1a1a1a"    # Deep Grey
COLOR_TEXT = "#e0e0e0"     # Soft White
COLOR_ACCENT = "#00bcd4"   # Cyan (Futuristic)
COLOR_WARNING = "#ff5252"  # Red for Delete
FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_MAIN = ("Consolas", 10)

def natural_sort_key(s):
    """ Sorts files naturally (Page 1, Page 2, Page 10) """
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split('([0-9]+)', s)]

class InceptionPDF:
    def __init__(self, root):
        self.root = root
        self.root.title("Inception PDF - Recursive Converter")
        self.root.geometry("650x550")
        self.root.configure(bg=COLOR_BG)

        # --- HEADER ---
        tk.Label(root, text="INCEPTION PDF CONVERTER", font=FONT_TITLE, fg=COLOR_ACCENT, bg=COLOR_BG).pack(pady=(20, 5))
        tk.Label(root, text="Folder inside Folder inside Folder... -> PDF", font=("Arial", 9), fg="grey", bg=COLOR_BG).pack(pady=(0, 20))

        # --- INPUT AREA ---
        input_frame = tk.Frame(root, bg=COLOR_FRAME, bd=1, relief="solid")
        input_frame.pack(fill="x", padx=20, pady=10)

        tk.Label(input_frame, text="TARGET ROOT FOLDER:", font=("Arial", 9, "bold"), fg=COLOR_TEXT, bg=COLOR_FRAME).pack(anchor="w", padx=10, pady=(10, 5))

        self.folder_path = tk.StringVar()
        entry_folder = tk.Entry(input_frame, textvariable=self.folder_path, bg="#252525", fg="white", insertbackground="white", relief="flat", font=FONT_MAIN)
        entry_folder.pack(fill="x", padx=10, ipady=5)

        btn_browse = tk.Button(input_frame, text="📂 SELECT FOLDER", bg="#333", fg="white", font=("Arial", 9, "bold"), command=self.browse_folder)
        btn_browse.pack(pady=10, anchor="e", padx=10)

        # --- OPTIONS ---
        options_frame = tk.Frame(root, bg=COLOR_BG)
        options_frame.pack(fill="x", padx=25, pady=5)
        
        self.delete_var = tk.BooleanVar(value=False)
        chk_delete = tk.Checkbutton(options_frame, text="DELETE images after conversion (Save Disk Space)", 
                                    variable=self.delete_var, bg=COLOR_BG, fg=COLOR_WARNING, 
                                    selectcolor=COLOR_FRAME, activebackground=COLOR_BG, activeforeground=COLOR_WARNING)
        chk_delete.pack(anchor="w")

        # --- ACTION BUTTON ---
        self.btn_run = tk.Button(root, text="START PROCESS", font=("Arial", 11, "bold"), 
                                 bg=COLOR_ACCENT, fg="#000", activebackground="#00acc1",
                                 command=self.start_thread)
        self.btn_run.pack(pady=15, ipadx=30, ipady=8)

        # --- LOG AREA ---
        self.log_area = scrolledtext.ScrolledText(root, width=70, height=12, bg="black", fg=COLOR_ACCENT, font=("Consolas", 9), relief="flat")
        self.log_area.pack(pady=5, padx=20)
        self.log(">> Waiting for target folder...")

    def log(self, msg):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, ">> " + msg + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def browse_folder(self):
        selected = filedialog.askdirectory()
        if selected: self.folder_path.set(selected)

    def start_thread(self):
        threading.Thread(target=self.run_converter, daemon=True).start()

    def run_converter(self):
        root_folder = self.folder_path.get()
        if not root_folder or not os.path.exists(root_folder):
            messagebox.showerror("Error", "Select a valid folder first.")
            return

        delete_originals = self.delete_var.get()
        if delete_originals:
            if not messagebox.askyesno("WARNING", "You checked 'Delete Images'.\n\nThis will PERMANENTLY delete the image files after creating the PDF.\nAre you sure?"):
                return

        self.btn_run.config(state=tk.DISABLED, text="PROCESSING...")
        self.log("-" * 40)
        self.log(f"Root: {root_folder}")
        self.log(f"Delete Mode: {'ON' if delete_originals else 'OFF'}")

        folders_processed = 0
        space_saved = 0

        # The "Inception" Walk (Recursive)
        for dirpath, dirnames, filenames in os.walk(root_folder):
            
            # Find images
            image_files = [f for f in filenames if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.bmp'))]
            
            if image_files:
                folder_name = os.path.basename(dirpath)
                self.log(f"📂 Detected: {folder_name} ({len(image_files)} images)")

                image_files.sort(key=natural_sort_key)
                img_list = []
                img_paths = []

                # Load Images
                for f in image_files:
                    try:
                        full_path = os.path.join(dirpath, f)
                        img = Image.open(full_path).convert('RGB')
                        img_list.append(img)
                        img_paths.append(full_path)
                    except:
                        pass

                # Create PDF
                if img_list:
                    pdf_name = f"{folder_name}.pdf"
                    save_path = os.path.join(dirpath, pdf_name)
                    
                    try:
                        img_list[0].save(save_path, "PDF", resolution=100.0, save_all=True, append_images=img_list[1:])
                        self.log(f"   ✅ Created PDF: {pdf_name}")
                        folders_processed += 1

                        # CLEANUP (The "Save Disk Space" Feature)
                        if delete_originals:
                            self.log("   🗑️ Cleaning up images...")
                            for p in img_paths:
                                try:
                                    f_size = os.path.getsize(p)
                                    os.remove(p)
                                    space_saved += f_size
                                except:
                                    pass
                    except Exception as e:
                        self.log(f"   ❌ Error: {e}")
                
                # Clear memory
                img_list.clear()

        self.log("-" * 40)
        summary = f"🎉 DONE! Processed {folders_processed} folders."
        if delete_originals:
            mb_saved = round(space_saved / (1024 * 1024), 2)
            summary += f"\n💾 Disk Space Reclaimed: {mb_saved} MB"
        
        self.log(summary)
        self.btn_run.config(state=tk.NORMAL, text="START PROCESS")
        messagebox.showinfo("Inception PDF", summary)

if __name__ == "__main__":
    root = tk.Tk()
    app = InceptionPDF(root)
    root.mainloop()