
from pathlib import Path
import shutil
from send2trash import send2trash


def create_file(file_path):
    """Create a new empty file."""

    path = Path(file_path)

    if not path.parent.exists():
        raise FileNotFoundError("Parent folder does not exist.")

    # 'x' prevents overwriting an existing file
    with path.open("x", encoding="utf-8"):
        pass

    return f"File created: {path.name}"


def create_folder(folder_path):
    """Create a new folder."""

    path = Path(folder_path)
    path.mkdir(parents=True, exist_ok=False)

    return f"Folder created: {path.name}"


def rename_item(old_path, new_name):
    """Rename a file or folder without overwriting another item."""

    source = Path(old_path)

    if not source.exists():
        raise FileNotFoundError("The selected item does not exist.")

    if not new_name or new_name in (".", ".."):
        raise ValueError("Please enter a valid new name.")

    if Path(new_name).name != new_name or "/" in new_name or "\\" in new_name:
        raise ValueError("Enter only a name, not a full path.")

    destination = source.with_name(new_name)

    if destination.exists():
        raise FileExistsError("An item with this name already exists.")

    source.rename(destination)

    return f"Renamed successfully to: {new_name}"


def get_unique_destination(destination):
    """Generate a new name when a file already exists."""

    if not destination.exists():
        return destination

    folder = destination.parent
    name = destination.stem
    extension = destination.suffix

    counter = 1

    while True:
        new_name = f"{name} ({counter}){extension}"
        new_destination = folder / new_name

        if not new_destination.exists():
            return new_destination

        counter += 1


def batch_move(file_paths, destination_folder):
    """Move multiple files into a selected folder."""

    destination = Path(destination_folder)

    if not destination.is_dir():
        raise NotADirectoryError("Destination folder does not exist.")

    results = []

    for file_path in file_paths:

        source = Path(file_path)

        try:
            if not source.is_file():
                raise FileNotFoundError("Source file does not exist.")

            target = get_unique_destination(
                destination / source.name
            )

            shutil.move(str(source), str(target))

            results.append(f"Moved: {source.name}")

        except (OSError, shutil.Error) as error:
            results.append(f"Failed: {source.name} - {error}")

    return results


def batch_copy(file_paths, destination_folder):
    """Copy multiple files into a selected folder."""

    destination = Path(destination_folder)

    if not destination.is_dir():
        raise NotADirectoryError("Destination folder does not exist.")

    results = []

    for file_path in file_paths:

        source = Path(file_path)

        try:
            if not source.is_file():
                raise FileNotFoundError("Source file does not exist.")

            target = get_unique_destination(
                destination / source.name
            )

            shutil.copy2(str(source), str(target))

            results.append(f"Copied: {source.name}")

        except (OSError, shutil.Error) as error:
            results.append(f"Failed: {source.name} - {error}")

    return results


def delete_files(file_paths):
    """
    Send selected files to the Recycle Bin.
    This does not permanently delete them.
    """

    results = []

    for file_path in file_paths:

        source = Path(file_path)

        try:
            if not source.is_file():
                raise FileNotFoundError("Source file does not exist.")

            send2trash(str(source))

            results.append(f"Deleted safely: {source.name}")

        except (OSError, PermissionError) as error:
            results.append(f"Failed: {source.name} - {error}")

    return results


def read_file_paths():
    """Read multiple file paths from the terminal."""

    print("Enter file paths one by one.")
    print("Press Enter on an empty line when finished.")

    paths = []

    while True:
        path = input("File path: ").strip().strip('"')

        if not path:
            break

        paths.append(path)

    return paths


if __name__ == "__main__":

    while True:

        print("\n===================================")
        print("       AUTOMATED FILE MANAGER")
        print("          FILE OPERATIONS")
        print("===================================")

        print("1. Create File")
        print("2. Create Folder")
        print("3. Rename File or Folder")
        print("4. Batch Move Files")
        print("5. Batch Copy Files")
        print("6. Delete Files Safely")
        print("7. Exit")

        choice = input("\nEnter your choice: ").strip()

        try:

            if choice == "1":

                path = input("Enter new file path: ").strip().strip('"')
                print(create_file(path))

            elif choice == "2":

                path = input("Enter new folder path: ").strip().strip('"')
                print(create_folder(path))

            elif choice == "3":

                old_path = input("Enter existing path: ").strip().strip('"')
                new_name = input("Enter new name: ").strip()

                print(rename_item(old_path, new_name))

            elif choice == "4":

                paths = read_file_paths()

                destination = input(
                    "Enter destination folder: "
                ).strip().strip('"')

                confirm = input(
                    "Are you sure you want to move these files? (y/n): "
                ).strip().lower()

                if confirm == "y":
                    for result in batch_move(paths, destination):
                        print(result)
                else:
                    print("Move operation cancelled.")

            elif choice == "5":

                paths = read_file_paths()

                destination = input(
                    "Enter destination folder: "
                ).strip().strip('"')

                confirm = input(
                    "Are you sure you want to copy these files? (y/n): "
                ).strip().lower()

                if confirm == "y":
                    for result in batch_copy(paths, destination):
                        print(result)
                else:
                    print("Copy operation cancelled.")

            elif choice == "6":

                paths = read_file_paths()

                if paths:
                    print("\nFiles selected for deletion:")

                    for path in paths:
                        print(path)

                    confirm = input(
                        "\nSend these files to Recycle Bin? (y/n): "
                    ).strip().lower()

                    if confirm == "y":
                        for result in delete_files(paths):
                            print(result)
                    else:
                        print("Delete operation cancelled.")

                else:
                    print("No files selected.")

            elif choice == "7":

                print("Thank you for using Automated File Manager!")
                break

            else:
                print("Invalid choice. Please enter 1 to 7.")

        except (OSError, ValueError) as error:
            print(f"\nError: {error}")
