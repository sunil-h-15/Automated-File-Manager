import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path

from modules.file_scanner import scan_folder
from modules.organizer import organize_folder
from modules.file_operations import (
    create_file,
    create_folder,
    rename_item,
    batch_move,
    batch_copy,
    delete_files
)
from modules.search_sort import collect_files, search_files, sort_files


# ---------------- APPLICATION SETTINGS ----------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Modern UI color palette
BG_COLOR = "#0B1120"
SIDEBAR_COLOR = "#111827"
CARD_COLOR = "#1E293B"
BORDER_COLOR = "#334155"
PRIMARY_COLOR = "#6366F1"
HOVER_COLOR = "#4F46E5"
TEXT_COLOR = "#F8FAFC"
MUTED_COLOR = "#94A3B8"


class AutomatedFileManager(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.configure(fg_color=BG_COLOR)

        self.title("Automated File Manager")
        self.geometry("1250x780")
        self.minsize(1000, 650)

        self.current_folder = None
        self.all_files = []
        self.displayed_files = []
        self.selected_files = set()
        self.file_checkboxes = []

        self.create_interface()

    # ---------------- MAIN INTERFACE ----------------

    def create_interface(self):

        # Main layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(
        self,
    width=220,
    corner_radius=0,
    fg_color=SIDEBAR_COLOR
)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Main content
        self.content = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )
        self.content.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=20,
            pady=20
        )

        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(4, weight=1)

        self.create_sidebar()
        self.create_dashboard()
        self.create_toolbar()
        self.create_file_table()

    # ---------------- SIDEBAR ----------------

    def create_sidebar(self):

        ctk.CTkLabel(
            self.sidebar,
            text="📁 File Manager",
            font=("Arial", 23, "bold")
        ).pack(padx=15, pady=(30, 10))

        ctk.CTkLabel(
            self.sidebar,
            text="SMART FILE ORGANIZER",
            font=("Arial", 10),
            text_color="gray"
        ).pack(pady=(0, 35))

        buttons = [
            ("📊 Dashboard", self.refresh_files),
            ("🔍 Search Files", self.focus_search),
            ("🗂 Organize Files", self.organize_files),
            ("➕ Create File", self.create_new_file),
            ("📂 Create Folder", self.create_new_folder),
            ("🔄 Refresh", self.refresh_files)
        ]

        for text, command in buttons:

            ctk.CTkButton(
    self.sidebar,
    text=text,
    command=command,
    height=46,
    corner_radius=10,
    anchor="w",
    fg_color=SIDEBAR_COLOR,
    hover_color=PRIMARY_COLOR,
    text_color=TEXT_COLOR,
    font=("Arial", 14, "bold")
).pack(fill="x", padx=15, pady=7)

        ctk.CTkLabel(
            self.sidebar,
            text="Python Desktop Project\nVersion 1.0",
            text_color="gray",
            font=("Arial", 11)
        ).pack(side="bottom", pady=20)

            # ---------------- SEARCH FOCUS ----------------

    def focus_search(self):
        self.search_entry.focus_set()

    # ---------------- DASHBOARD ----------------

    def create_dashboard(self):

        # Dashboard header
        header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="📊 Dashboard",
            font=("Arial", 30, "bold"),
            text_color=TEXT_COLOR
        ).grid(row=0, column=0, sticky="w")

        self.folder_label = ctk.CTkLabel(
            header,
            text="No folder selected",
            text_color=MUTED_COLOR,
            font=("Arial", 12)
        )
        self.folder_label.grid(
            row=1,
            column=0,
            sticky="w",
            pady=5
        )

        ctk.CTkButton(
            header,
            text="📁 Select Folder",
            width=160,
            height=42,
            corner_radius=10,
            fg_color=PRIMARY_COLOR,
            hover_color=HOVER_COLOR,
            font=("Arial", 13, "bold"),
            command=self.select_folder
        ).grid(
            row=0,
            column=1,
            rowspan=2,
            padx=10
        )

        # Statistics container
        self.stats_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        self.stats_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=10
        )

        self.stats_frame.grid_columnconfigure(
            (0, 1, 2, 3, 4),
            weight=1
        )

        self.stat_labels = {}

        categories = [
            ("📁 Total Files", "total", "#6366F1"),
            ("📄 Documents", "Documents", "#0EA5E9"),
            ("🖼 Images", "Images", "#10B981"),
            ("🎬 Videos", "Videos", "#F59E0B"),
            ("📦 Others", "others", "#A855F7")
        ]

        for index, (title, key, accent) in enumerate(categories):

            card = ctk.CTkFrame(
                self.stats_frame,
                corner_radius=16,
                fg_color=CARD_COLOR,
                border_width=1,
                border_color=BORDER_COLOR,
                height=125
            )

            card.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=5,
                pady=8
            )

            card.grid_propagate(False)

            ctk.CTkFrame(
                card,
                fg_color=accent,
                height=4,
                corner_radius=5
            ).pack(fill="x", padx=12, pady=(10, 5))

            ctk.CTkLabel(
                card,
                text=title,
                text_color=MUTED_COLOR,
                font=("Arial", 11, "bold")
            ).pack(pady=(10, 5))

            number = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 27, "bold"),
                text_color=TEXT_COLOR
            )

            number.pack(pady=(0, 10))

            self.stat_labels[key] = number

        # Archives information
        archive_frame = ctk.CTkFrame(
            self.content,
            fg_color=CARD_COLOR,
            corner_radius=10,
            border_width=1,
            border_color=BORDER_COLOR
        )

        archive_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(5, 12)
        )

        self.archive_label = ctk.CTkLabel(
            archive_frame,
            text="📦 Archives: 0",
            text_color="#FBBF24",
            font=("Arial", 13, "bold")
        )

        self.archive_label.pack(
            anchor="w",
            padx=15,
            pady=10
        )

    # ---------------- SEARCH AND SORT TOOLBAR ----------------

    
    def create_toolbar(self):

        self.toolbar = ctk.CTkFrame(
            self.content,
            fg_color=CARD_COLOR,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_COLOR
        )

        self.toolbar.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=12
        )

        self.toolbar.grid_columnconfigure(0, weight=1)

        # Search input
        self.search_entry = ctk.CTkEntry(
            self.toolbar,
            placeholder_text="🔍 Search files... Example: *.pdf",
            height=42,
            corner_radius=10,
            border_color=BORDER_COLOR,
            fg_color="#111827",
            text_color=TEXT_COLOR,
            placeholder_text_color=MUTED_COLOR,
            font=("Arial", 12)
        )

        self.search_entry.grid(
            row=0,
            column=0,
            padx=(12, 6),
            pady=12,
            sticky="ew"
        )

        # Search button
        ctk.CTkButton(
            self.toolbar,
            text="🔍 Search",
            width=105,
            height=42,
            corner_radius=10,
            fg_color=PRIMARY_COLOR,
            hover_color=HOVER_COLOR,
            font=("Arial", 12, "bold"),
            command=self.search
        ).grid(
            row=0,
            column=1,
            padx=5
        )

        # Sort by
        self.sort_option = ctk.CTkOptionMenu(
            self.toolbar,
            values=["Name", "Size", "Date", "Extension"],
            width=110,
            height=38,
            corner_radius=9,
            fg_color="#334155",
            button_color=PRIMARY_COLOR,
            button_hover_color=HOVER_COLOR,
            dropdown_fg_color=CARD_COLOR,
            font=("Arial", 11, "bold"),
            command=lambda value: self.apply_sort()
        )

        self.sort_option.grid(
            row=0,
            column=2,
            padx=5
        )

        # Sort order
        self.sort_order = ctk.CTkOptionMenu(
            self.toolbar,
            values=["Ascending", "Descending"],
            width=120,
            height=38,
            corner_radius=9,
            fg_color="#334155",
            button_color=PRIMARY_COLOR,
            button_hover_color=HOVER_COLOR,
            dropdown_fg_color=CARD_COLOR,
            font=("Arial", 11, "bold"),
            command=lambda value: self.apply_sort()
        )

        self.sort_order.grid(
            row=0,
            column=3,
            padx=5
        )

        # Reset button
        ctk.CTkButton(
            self.toolbar,
            text="↻ Reset",
            width=85,
            height=38,
            corner_radius=9,
            fg_color="#475569",
            hover_color="#334155",
            font=("Arial", 11, "bold"),
            command=self.refresh_files
        ).grid(
            row=0,
            column=4,
            padx=5
        )

        # Category filter
        self.category_option = ctk.CTkOptionMenu(
            self.toolbar,
            values=[
                "All Files",
                "Documents",
                "Images",
                "Videos",
                "Archives",
                "Others"
            ],
            width=125,
            height=38,
            corner_radius=9,
            fg_color="#334155",
            button_color="#0D9488",
            button_hover_color="#0F766E",
            dropdown_fg_color=CARD_COLOR,
            font=("Arial", 11, "bold"),
            command=self.filter_category
        )

        self.category_option.grid(
            row=0,
            column=5,
            padx=(5, 12)
        )


    # ---------------- FILE TABLE ----------------

    def create_file_table(self):

        # Main file table container
        self.table_frame = ctk.CTkFrame(
            self.content,
            fg_color=CARD_COLOR,
            corner_radius=15,
            border_width=1,
            border_color=BORDER_COLOR
        )

        self.table_frame.grid(
            row=4,
            column=0,
            sticky="nsew",
            pady=10
        )

        self.table_frame.grid_columnconfigure(0, weight=1)
        self.table_frame.grid_rowconfigure(1, weight=1)

        # Table heading
        heading = ctk.CTkFrame(
            self.table_frame,
            fg_color="#263449",
            corner_radius=10,
            height=45
        )

        heading.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=12,
            pady=(12, 5)
        )

        heading.grid_propagate(False)
        heading.grid_columnconfigure(1, weight=1)

        heading_labels = [
            ("Select", 0, 55),
            ("File Name", 1, 0),
            ("Category", 2, 100),
            ("Size", 3, 90),
            ("Extension", 4, 100)
        ]

        for title, column, width in heading_labels:
            ctk.CTkLabel(
                heading,
                text=title,
                width=width if width else 0,
                font=("Arial", 12, "bold"),
                text_color="#A5B4FC",
                anchor="w" if column == 1 else "center"
            ).grid(
                row=0,
                column=column,
                padx=8,
                pady=10,
                sticky="ew" if column == 1 else ""
            )

        # Scrollable file list
        self.file_list_frame = ctk.CTkScrollableFrame(
            self.table_frame,
            label_text="📂 Files",
            label_text_color=TEXT_COLOR,
            fg_color="transparent",
            corner_radius=10,
            scrollbar_button_color=PRIMARY_COLOR,
            scrollbar_button_hover_color=HOVER_COLOR
        )

        self.file_list_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=8
        )

        # Action buttons container
        self.action_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent",
            corner_radius=10
        )

        self.action_frame.grid(
            row=5,
            column=0,
            sticky="ew",
            pady=8
        )

        actions = [
            ("✏ Rename", self.rename_selected),
            ("📋 Copy", self.copy_selected),
            ("📦 Move", self.move_selected),
            ("🗑 Delete", self.delete_selected)
        ]

        button_styles = {
            "✏ Rename": {
                "fg_color": "#2563EB",
                "hover_color": "#1D4ED8"
            },
            "📋 Copy": {
                "fg_color": "#059669",
                "hover_color": "#047857"
            },
            "📦 Move": {
                "fg_color": "#7C3AED",
                "hover_color": "#6D28D9"
            },
            "🗑 Delete": {
                "fg_color": "#DC2626",
                "hover_color": "#B91C1C"
            }
        }

        for index, (text, command) in enumerate(actions):
            ctk.CTkButton(
                self.action_frame,
                text=text,
                command=command,
                width=130,
                height=42,
                corner_radius=10,
                font=("Arial", 13, "bold"),
                text_color="#FFFFFF",
                fg_color=button_styles[text]["fg_color"],
                hover_color=button_styles[text]["hover_color"]
            ).grid(
                row=0,
                column=index,
                padx=7,
                pady=8
            )

        # Status information
        self.status_label = ctk.CTkLabel(
            self.content,
            text="Select a folder to get started.",
            text_color=MUTED_COLOR,
            font=("Arial", 12)
        )

        self.status_label.grid(
            row=6,
            column=0,
            sticky="w",
            pady=(5, 0)
        )


    # ---------------- SELECT FOLDER ----------------

    def select_folder(self):

        folder = filedialog.askdirectory(
            title="Select a folder to manage"
        )

        if folder:

            self.current_folder = folder

            self.folder_label.configure(
                text=f"Selected: {folder}"
            )

            self.refresh_files()

    # ---------------- REFRESH FILES ----------------

    def refresh_files(self):

        if not self.current_folder:
            messagebox.showinfo(
                "Select Folder",
                "Please select a folder first."
            )
            return

        try:
            self.all_files = collect_files(
                self.current_folder
            )

            self.selected_files.clear()

            self.search_entry.delete(0, "end")
            self.category_option.set("All Files")

            self.displayed_files = self.all_files.copy()

            self.update_dashboard()
            self.display_file_rows()

            self.status_label.configure(
                text=f"Successfully loaded {len(self.all_files)} files."
            )

        except (OSError, ValueError) as error:
            messagebox.showerror("Scan Error", str(error))

    # ---------------- UPDATE DASHBOARD ----------------

    def update_dashboard(self):

        counts = {
            "Documents": 0,
            "Images": 0,
            "Videos": 0,
            "Archives": 0,
            "Others": 0
        }

        for file in self.all_files:
            category = file["type"]

            if category in counts:
                counts[category] += 1

        self.stat_labels["total"].configure(
            text=str(len(self.all_files))
        )

        self.stat_labels["Documents"].configure(
            text=str(counts["Documents"])
        )

        self.stat_labels["Images"].configure(
            text=str(counts["Images"])
        )

        self.stat_labels["Videos"].configure(
            text=str(counts["Videos"])
        )

        self.stat_labels["others"].configure(
            text=str(counts["Others"])
        )

        self.archive_label.configure(
            text=f"Archives: {counts['Archives']}"
        )

    # ---------------- DISPLAY FILE ROWS ----------------

    def display_file_rows(self):

        # Clear previous rows
        for widget in self.file_list_frame.winfo_children():
            widget.destroy()

        self.file_checkboxes.clear()

        if not self.displayed_files:
            ctk.CTkLabel(
                self.file_list_frame,
                text="📂  No files found",
                font=("Arial", 16, "bold"),
                text_color=MUTED_COLOR
            ).pack(pady=40)
            return

        # Table header
        header = ctk.CTkFrame(
            self.file_list_frame,
            fg_color="#263449",
            corner_radius=10,
            height=42
        )
        header.pack(fill="x", padx=5, pady=(5, 10))
        header.pack_propagate(False)

        headers = [
            ("", 45),
            ("FILE NAME", 0),
            ("CATEGORY", 100),
            ("SIZE", 90),
            ("EXTENSION", 100)
        ]

        for col, (heading, width) in enumerate(headers):
            label = ctk.CTkLabel(
                header,
                text=heading,
                font=("Arial", 11, "bold"),
                text_color="#A5B4FC",
                width=width if width else 0,
                anchor="w"
            )
            label.grid(
                row=0,
                column=col,
                padx=10,
                pady=10,
                sticky="ew"
            )
            header.grid_columnconfigure(1, weight=1)

        # File rows
        for index, file in enumerate(self.displayed_files):
            row = ctk.CTkFrame(
                self.file_list_frame,
                fg_color="#172337" if index % 2 == 0 else "#1B293D",
                corner_radius=10,
                border_width=1,
                border_color=BORDER_COLOR
            )
            row.pack(fill="x", padx=5, pady=4)

            selected = ctk.BooleanVar(
                value=file["path"] in self.selected_files
            )

            checkbox = ctk.CTkCheckBox(
                row,
                text="",
                variable=selected,
                width=35,
                checkbox_width=19,
                checkbox_height=19,
                fg_color=PRIMARY_COLOR,
                hover_color=HOVER_COLOR,
                command=lambda path=file["path"], var=selected:
                    self.update_selection(path, var.get())
            )

            checkbox.grid(
                row=0,
                column=0,
                padx=12,
                pady=13
            )

            name_label = ctk.CTkLabel(
                row,
                text="📄  " + file["name"],
                font=("Arial", 12, "bold"),
                text_color=TEXT_COLOR,
                anchor="w"
            )

            name_label.grid(
                row=0,
                column=1,
                sticky="ew",
                padx=8,
                pady=12
            )

            category_label = ctk.CTkLabel(
                row,
                text=file["type"],
                width=90,
                corner_radius=7,
                fg_color="#312E81",
                text_color="#C7D2FE",
                font=("Arial", 10, "bold")
            )

            category_label.grid(
                row=0,
                column=2,
                padx=5,
                pady=10
            )

            size_label = ctk.CTkLabel(
                row,
                text=file["size_human"],
                width=90,
                text_color="#CBD5E1",
                font=("Arial", 11)
            )

            size_label.grid(
                row=0,
                column=3,
                padx=5
            )

            extension_label = ctk.CTkLabel(
                row,
                text=file["extension"] or "No extension",
                width=100,
                text_color=MUTED_COLOR,
                font=("Arial", 11)
            )

            extension_label.grid(
                row=0,
                column=4,
                padx=5
            )

            row.grid_columnconfigure(1, weight=1)

            self.file_checkboxes.append(checkbox)


    # ---------------- FILE SELECTION ----------------

    def update_selection(self, path, checked):

        if checked:
            self.selected_files.add(path)
        else:
            self.selected_files.discard(path)

        self.status_label.configure(
            text=f"{len(self.selected_files)} file(s) selected."
        )

    def get_selected_files(self):

        if not self.selected_files:
            messagebox.showwarning(
                "No Selection",
                "Please select at least one file."
            )
            return []

        return list(self.selected_files)

    # ---------------- SEARCH ----------------

    def search(self):

        if not self.current_folder:
            messagebox.showwarning(
                "Select Folder",
                "Please select a folder first."
            )
            return

        pattern = self.search_entry.get().strip()

        if not pattern:
            pattern = "*"

        try:
            self.displayed_files = search_files(
                self.current_folder,
                pattern,
                recursive=True
            )

            self.selected_files.clear()
            self.display_file_rows()

            self.status_label.configure(
                text=f"{len(self.displayed_files)} matching file(s) found."
            )

        except (OSError, ValueError) as error:
            messagebox.showerror("Search Error", str(error))

    def focus_search(self):
        self.search_entry.focus_set()

            # ---------------- CATEGORY FILTER ----------------

    def filter_category(self, category):

        if not self.current_folder:
            return

        if category == "All Files":
            self.displayed_files = self.all_files.copy()

        else:
            self.displayed_files = [
                file for file in self.all_files
                if file["type"] == category
            ]

        self.selected_files.clear()

        self.display_file_rows()

        self.status_label.configure(
            text=f"{len(self.displayed_files)} {category} file(s) found."
        )

    # ---------------- SORT ----------------

    def apply_sort(self):

        if not self.current_folder:
            return

        try:
            # Sort current search results, or all files if no search is active
            files_to_sort = self.displayed_files

            sort_mapping = {
                "Name": "name",
                "Size": "size",
                "Date": "date",
                "Extension": "extension"
            }

            sort_key = sort_mapping[self.sort_option.get()]

            descending = (
                self.sort_order.get() == "Descending"
            )

            self.displayed_files = sort_files(
                files_to_sort,
                sort_by=sort_key,
                descending=descending
            )

            self.selected_files.clear()
            self.display_file_rows()

        except (OSError, ValueError) as error:
            messagebox.showerror("Sort Error", str(error))

    # ---------------- ORGANIZE FILES ----------------

    def organize_files(self):

        if not self.current_folder:
            messagebox.showwarning(
                "Select Folder",
                "Please select a folder first."
            )
            return

        try:
            preview = organize_folder(
                self.current_folder,
                dry_run=True
            )

            if not preview:
                messagebox.showinfo(
                    "Organizer",
                    "No files available to organize."
                )
                return

            preview_text = "\n".join(
                f"{item['name']} -> {item['category']}"
                for item in preview
            )

            confirm = messagebox.askyesno(
                "Confirm Organization",
                "The following files will be organized:\n\n"
                + preview_text
                + "\n\nContinue?"
            )

            if not confirm:
                return

            results = organize_folder(
                self.current_folder,
                dry_run=False
            )

            success = sum(
                1 for item in results
                if item["status"] == "Success"
            )

            messagebox.showinfo(
                "Organization Complete",
                f"Successfully organized: {success}\n"
                f"Failed: {len(results) - success}"
            )

            self.refresh_files()

        except (OSError, ValueError) as error:
            messagebox.showerror("Organizer Error", str(error))

    # ---------------- CREATE FILE ----------------

    def create_new_file(self):

        if not self.current_folder:
            messagebox.showwarning(
                "Select Folder",
                "Please select a folder first."
            )
            return

        dialog = ctk.CTkInputDialog(
            text="Enter the new file name:",
            title="Create File"
        )

        name = dialog.get_input()

        if not name:
            return

        try:
            path = Path(self.current_folder) / name

            create_file(str(path))

            messagebox.showinfo(
                "Success",
                f"Created file: {name}"
            )

            self.refresh_files()

        except (OSError, ValueError) as error:
            messagebox.showerror("Create Error", str(error))

    # ---------------- CREATE FOLDER ----------------

    def create_new_folder(self):

        if not self.current_folder:
            messagebox.showwarning(
                "Select Folder",
                "Please select a folder first."
            )
            return

        dialog = ctk.CTkInputDialog(
            text="Enter the new folder name:",
            title="Create Folder"
        )

        name = dialog.get_input()

        if not name:
            return

        try:
            path = Path(self.current_folder) / name

            create_folder(str(path))

            messagebox.showinfo(
                "Success",
                f"Created folder: {name}"
            )

            self.refresh_files()

        except (OSError, ValueError) as error:
            messagebox.showerror("Create Error", str(error))

    # ---------------- RENAME ----------------

    def rename_selected(self):

        selected = self.get_selected_files()

        if not selected:
            return

        if len(selected) != 1:
            messagebox.showwarning(
                "Rename",
                "Please select exactly one file to rename."
            )
            return

        old_path = selected[0]

        dialog = ctk.CTkInputDialog(
            text="Enter the new file name:",
            title="Rename File"
        )

        new_name = dialog.get_input()

        if not new_name:
            return

        try:
            rename_item(old_path, new_name)

            messagebox.showinfo(
                "Success",
                "File renamed successfully."
            )

            self.refresh_files()

        except (OSError, ValueError) as error:
            messagebox.showerror("Rename Error", str(error))

    # ---------------- COPY ----------------

    def copy_selected(self):

        selected = self.get_selected_files()

        if not selected:
            return

        destination = filedialog.askdirectory(
            title="Select destination folder"
        )

        if not destination:
            return

        if not messagebox.askyesno(
            "Confirm Copy",
            f"Copy {len(selected)} file(s) to this folder?"
        ):
            return

        try:
            results = batch_copy(selected, destination)

            messagebox.showinfo(
                "Copy Results",
                "\n".join(results)
            )

            self.refresh_files()

        except (OSError, ValueError) as error:
            messagebox.showerror("Copy Error", str(error))

    # ---------------- MOVE ----------------

    def move_selected(self):

        selected = self.get_selected_files()

        if not selected:
            return

        destination = filedialog.askdirectory(
            title="Select destination folder"
        )

        if not destination:
            return

        if not messagebox.askyesno(
            "Confirm Move",
            f"Move {len(selected)} file(s) to this folder?"
        ):
            return

        try:
            results = batch_move(selected, destination)

            messagebox.showinfo(
                "Move Results",
                "\n".join(results)
            )

            self.refresh_files()

        except (OSError, ValueError) as error:
            messagebox.showerror("Move Error", str(error))

    # ---------------- DELETE ----------------

    def delete_selected(self):

        selected = self.get_selected_files()

        if not selected:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Send {len(selected)} selected file(s) to the "
            "Windows Recycle Bin?"
        )

        if not confirm:
            return

        try:
            results = delete_files(selected)

            messagebox.showinfo(
                "Delete Results",
                "\n".join(results)
            )

            self.refresh_files()

        except (OSError, ValueError) as error:
            messagebox.showerror("Delete Error", str(error))


# ---------------- START APPLICATION ----------------

if __name__ == "__main__":

    app = AutomatedFileManager()
    app.mainloop()
