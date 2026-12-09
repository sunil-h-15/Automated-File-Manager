
from pathlib import Path
from datetime import datetime
import fnmatch
import os

from modules.file_scanner import format_file_size, get_file_type


def collect_files(folder_path):
    """
    Collect files from the selected folder and its subfolders.
    Returns file information in a list of dictionaries.
    """

    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError("Selected folder does not exist.")

    if not folder.is_dir():
        raise NotADirectoryError("Selected path is not a folder.")

    files_list = []

    def handle_walk_error(error):
        print(f"Cannot access folder: {error}")

    for root, directories, filenames in os.walk(
        folder,
        onerror=handle_walk_error,
        followlinks=False
    ):

        # Do not follow directory symbolic links
        directories[:] = [
            directory for directory in directories
            if not (Path(root) / directory).is_symlink()
        ]

        for filename in filenames:

            file_path = Path(root) / filename

            try:
                if not file_path.is_file():
                    continue

                file_info = file_path.stat()
                extension = file_path.suffix.lower()

                files_list.append({
                    "name": file_path.name,
                    "path": str(file_path.resolve()),
                    "extension": extension if extension else "No extension",
                    "size": file_info.st_size,
                    "size_human": format_file_size(file_info.st_size),
                    "modified": datetime.fromtimestamp(
                        file_info.st_mtime
                    ).strftime("%d-%m-%Y %I:%M %p"),
                    "type": get_file_type(extension),
                    "modified_timestamp": file_info.st_mtime
                })

            except (PermissionError, OSError) as error:
                print(f"Cannot access {file_path}: {error}")

    return files_list


def search_files(folder_path, pattern="*", recursive=True):
    """
    Search files using wildcard patterns.

    Examples:
    *.pdf       - Find all PDF files
    photo*      - Names starting with photo
    *report*    - Names containing report
    """

    if not pattern.strip():
        raise ValueError("Search pattern cannot be empty.")

    if recursive:
        all_files = collect_files(folder_path)
    else:
        from modules.file_scanner import scan_folder
        all_files = scan_folder(folder_path)

    matching_files = []

    for file_data in all_files:

        if fnmatch.fnmatchcase(
            file_data["name"].lower(),
            pattern.lower()
        ):
            matching_files.append(file_data)

    return matching_files


def sort_files(files_list, sort_by="name", descending=False):
    """
    Sort files by size, modification date, extension or name.
    """

    sort_options = {
        "name": lambda file: file["name"].lower(),
        "size": lambda file: file["size"],
        "date": lambda file: file["modified_timestamp"],
        "extension": lambda file: file["extension"].lower()
    }

    if sort_by not in sort_options:
        raise ValueError(
            "Invalid sorting option. Use name, size, date or extension."
        )

    return sorted(
        files_list,
        key=sort_options[sort_by],
        reverse=descending
    )


def display_files(files_list):
    """Display file information in a readable format."""

    if not files_list:
        print("\nNo files found.")
        return

    print("\n========== FILE RESULTS ==========\n")

    for index, file in enumerate(files_list, start=1):

        print(f"File Number : {index}")
        print(f"Name        : {file['name']}")
        print(f"Extension   : {file['extension']}")
        print(f"Size        : {file['size_human']}")
        print(f"Modified    : {file['modified']}")
        print(f"Category    : {file['type']}")
        print(f"Path        : {file['path']}")
        print("-" * 45)

    print(f"\nTotal files: {len(files_list)}")


if __name__ == "__main__":

    while True:

        print("\n===================================")
        print("       AUTOMATED FILE MANAGER")
        print("          SEARCH & SORT")
        print("===================================")

        print("1. Search Files")
        print("2. Sort All Files")
        print("3. Exit")

        choice = input("\nEnter your choice: ").strip()

        try:

            if choice == "1":

                folder_path = input(
                    "Enter folder path to search: "
                ).strip().strip('"')

                pattern = input(
                    "Enter search pattern (example: *.pdf): "
                ).strip()

                results = search_files(
                    folder_path,
                    pattern,
                    recursive=True
                )

                print(f"\nSearch pattern: {pattern}")
                display_files(results)

            elif choice == "2":

                folder_path = input(
                    "Enter folder path to sort: "
                ).strip().strip('"')

                all_files = collect_files(folder_path)

                print("\nSort Options:")
                print("1. File Name")
                print("2. File Size")
                print("3. Modification Date")
                print("4. File Extension")

                sort_choice = input(
                    "\nSelect sorting option: "
                ).strip()

                sort_mapping = {
                    "1": "name",
                    "2": "size",
                    "3": "date",
                    "4": "extension"
                }

                if sort_choice not in sort_mapping:
                    print("Invalid sorting option.")
                    continue

                order = input(
                    "Ascending or descending? (a/d): "
                ).strip().lower()

                if order not in ("a", "d"):
                    print("Invalid sorting order.")
                    continue

                sorted_files = sort_files(
                    all_files,
                    sort_by=sort_mapping[sort_choice],
                    descending=(order == "d")
                )

                display_files(sorted_files)

            elif choice == "3":

                print("Thank you for using Automated File Manager!")
                break

            else:
                print("Invalid choice. Please select 1, 2 or 3.")

        except (FileNotFoundError, NotADirectoryError, ValueError) as error:
            print(f"\nError: {error}")

        except OSError as error:
            print(f"\nUnable to process files: {error}")
