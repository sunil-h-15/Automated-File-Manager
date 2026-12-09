
from pathlib import Path
import shutil

from modules.file_scanner import get_file_type


def get_unique_destination(destination):
    """
    Generate a unique filename if the destination already exists.
    Example: photo.jpg -> photo (1).jpg
    """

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


def organize_folder(folder_path, dry_run=True):
    """
    Organize files into category folders.

    dry_run=True  : Preview only, no files are moved.
    dry_run=False : Actually move the files.
    """

    folder = Path(folder_path)

    if not folder.exists():
        raise FileNotFoundError("Selected folder does not exist.")

    if not folder.is_dir():
        raise NotADirectoryError("Selected path is not a folder.")

    results = []

    # Read only files directly inside the selected folder
    for file_path in folder.iterdir():

        if not file_path.is_file():
            continue

        try:
            category = get_file_type(file_path.suffix)

            category_folder = folder / category
            destination = category_folder / file_path.name

            # Prevent moving a file onto itself
            destination = get_unique_destination(destination)

            if dry_run:
                results.append({
                    "name": file_path.name,
                    "category": category,
                    "destination": str(destination),
                    "status": "Preview"
                })

            else:
                # Create category folder only when needed
                category_folder.mkdir(exist_ok=True)

                # Recheck destination before moving
                destination = get_unique_destination(destination)

                shutil.move(str(file_path), str(destination))

                results.append({
                    "name": file_path.name,
                    "category": category,
                    "destination": str(destination),
                    "status": "Success"
                })

        except (PermissionError, OSError, shutil.Error) as error:

            results.append({
                "name": file_path.name,
                "category": "Unknown",
                "destination": "",
                "status": f"Failed: {error}"
            })

    return results


if __name__ == "__main__":

    folder_path = input(
        "Enter the folder path to organize: "
    ).strip().strip('"')

    try:
        print("\n========== ORGANIZATION PREVIEW ==========\n")

        preview_results = organize_folder(
            folder_path,
            dry_run=True
        )

        if not preview_results:
            print("No files found to organize.")

        for item in preview_results:
            print(f"File      : {item['name']}")
            print(f"Category  : {item['category']}")
            print(f"Destination: {item['destination']}")
            print("-" * 45)

        # Ask permission before moving files
        if preview_results:

            choice = input(
                "\nDo you want to organize these files? (y/n): "
            ).strip().lower()

            if choice == "y":

                print("\nOrganizing files...\n")

                results = organize_folder(
                    folder_path,
                    dry_run=False
                )

                for item in results:
                    print(
                        f"{item['name']} --> "
                        f"{item['category']} : {item['status']}"
                    )

                successful = sum(
                    1 for item in results
                    if item["status"] == "Success"
                )

                failed = len(results) - successful

                print("\n========== SUMMARY ==========")
                print(f"Successfully organized: {successful}")
                print(f"Failed: {failed}")

            else:
                print("\nOrganization cancelled. No files moved.")

    except (FileNotFoundError, NotADirectoryError) as error:
        print(f"\nError: {error}")

    except OSError as error:
        print(f"\nUnable to organize folder: {error}")
