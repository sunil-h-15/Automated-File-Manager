# 📁 Automated File Manager

A Python-based desktop application that helps users manage files and folders easily through a modern graphical user interface. It provides file scanning, automatic organization, searching, sorting, and file management operations in one place.

1.✨ Features

- **File Scanner:** Scan folders and view file details such as name, size, extension, and file type.
- **Automatic File Organizer:** Organize files into categories such as Documents, Images, Videos, Archives, and Others.
- **Create Files:** Create new files easily.
- **Create Folders:** Create new folders in the selected directory.
- **Rename Files:** Rename selected files.
- **Copy Files:** Copy files to another destination.
- **Move Files:** Move files between folders.
- **Delete Files:** Safely send deleted files to the Recycle Bin.
- **File Search:** Search files using names and wildcard patterns.
- **File Sorting:** Sort files by name, size, date, and extension.
- **Category Filtering:** Filter files based on their categories.
- **Dashboard:** View file statistics through a modern dashboard.
- **Modern GUI:** User-friendly dark-themed interface built with CustomTkinter.

2.🛠️ Technologies Used

- Python
- CustomTkinter
- Tkinter
- OS Module
- Pathlib
- Send2Trash

3.📂 Project Structure

```text
Automated_File_Manager/
│
├── main.py
├── modules/
│   ├── __init__.py
│   ├── file_scanner.py
│   ├── organizer.py
│   ├── file_operations.py
│   └── search_sort.py
│
├── assets/
│   └── icons/
│
├── test_files/
│
├── requirements.txt
├── README.md
└── .gitignore
```

4.⚙️ Installation and Setup

1. Clone the Repository

```bash
git clone https://github.com/your-username/Automated-File-Manager.git
```

2. Open the Project Folder

```bash
cd Automated-File-Manager
```

3. Create a Virtual Environment

```bash
python -m venv venv
```

4. Activate the Virtual Environment

**Windows:**

```bash
venv\Scripts\activate
```

5. Install Dependencies

```bash
pip install -r requirements.txt
```

6. Run the Application

```bash
python main.py
```

5.📦 Requirements

The project requires:

```text
customtkinter
send2trash
```

Install all dependencies using:

```bash
pip install -r requirements.txt
```

6.🚀 How to Use

1. Run the application using `python main.py`.
2. Select a folder from your computer.
3. View files and folder statistics on the dashboard.
4. Search, sort, or filter files.
5. Select files using the checkboxes.
6. Perform operations such as Rename, Copy, Move, and Delete.
7. Use the Organizer feature to arrange files into categories.

7.🎯 Project Objective

The main objective of this project is to simplify file management by providing an easy-to-use desktop application that automates common file operations, saves time, and improves file organization.

8.🔮 Future Enhancements

- Duplicate file detection.
- File compression and extraction.
- File preview functionality.
- Advanced storage analysis.
