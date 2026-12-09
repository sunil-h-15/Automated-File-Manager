from pathlib import Path
from datetime import datetime


def format_file_size(size_bytes):
    """
    Convert file size from bytes into a readable format.
    Example: 1024 bytes = 1 KB
    """

    size = float(size_bytes)

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size:.2f} PB"


def get_file_type(extension):
    """
    Identify the category of a file using its extension.
    """

    categories = {
        "Documents": [
            ".pdf", ".doc", ".docx", ".txt",
            ".ppt", ".pptx", ".xls", ".xlsx"
        ],

        "Images": [
            ".jpg", ".jpeg", ".png", ".gif",
            ".svg", ".webp", ".bmp"
        ],

        "Videos": [
            ".mp4", ".mkv", ".avi",
            ".mov", ".wmv", ".webm"
        ],

        "Archives": [
            ".zip", ".rar", ".7z",
            ".tar", ".gz"
        ]
    }

    extension = extension.lower()

    for category, extensions in categories.items():
        if extension in extensions:
            return category

    return "Others"


def scan_folder(folder_path):
    """
    Scan files directly inside the selected folder.

    Returns a list containing information about each file.
    """

    folder = Path(folder_path)

    # Check whether the folder exists
    if not folder.exists():
        raise FileNotFoundError("The selected folder does not exist.")

    # Check whether the selected path is a directory
    if not folder.is_dir():
        raise NotADirectoryError("The selected path is not a folder.")

    files_list = []

    # Scan items directly inside the folder
    for file_path in folder.iterdir():

        try:
            # Ignore folders; scan only files
            if not file_path.is_file():
                continue

            file_info = file_path.stat()

            extension = file_path.suffix.lower()

            file_data = {
                "name": file_path.name,
                "path": str(file_path.resolve()),
                "extension": extension if extension else "No extension",
                "size": file_info.st_size,
                "size_human": format_file_size(file_info.st_size),
                "modified": datetime.fromtimestamp(
                    file_info.st_mtime
                ).strftime("%d-%m-%Y %I:%M %p"),
                "type": get_file_type(extension)
            }

            files_list.append(file_data)

        except (PermissionError, OSError) as error:
            print(f"Could not scan {file_path.name}: {error}")

    return files_list


# Run this file directly to test the scanner
if __name__ == "__main__":

    folder_path = input("Enter folder path to scan: ").strip().strip('"')

    try:
        scanned_files = scan_folder(folder_path)

        print("\n========== FILE SCANNER RESULTS ==========\n")

        if not scanned_files:
            print("No files found in this folder.")

        for index, file in enumerate(scanned_files, start=1):

            print(f"File Number : {index}")
            print(f"Name        : {file['name']}")
            print(f"Extension   : {file['extension']}")
            print(f"Size        : {file['size_human']}")
            print(f"Modified    : {file['modified']}")
            print(f"Category    : {file['type']}")
            print(f"Full Path   : {file['path']}")
            print("-" * 45)

        print(f"\nTotal files scanned: {len(scanned_files)}")

    except (FileNotFoundError, NotADirectoryError, PermissionError) as error:
        print(f"\nError: {error}")

    except OSError as error:
        print(f"\nUnable to scan folder: {error}")
