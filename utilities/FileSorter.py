import argparse
import shutil
from datetime import datetime
from pathlib import Path


class FileSorter:
    FILE_TYPES = {
        "Images": [".png", ".jpg", ".jpeg", ".gif", ".svg", ".bmp", ".webp", ".ico"],
        "Documents": [".pdf", ".docx", ".doc", ".txt", ".md", ".rtf", ".odt"],
        "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".go", ".rs"],
        "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
        "Videos": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm"],
        "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
        "Spreadsheets": [".xlsx", ".xls", ".csv", ".ods"],
        "Presentations": [".pptx", ".ppt", ".key", ".odp"],
        "Executables": [".exe", ".msi", ".app", ".dmg", ".deb", ".rpm"],
        "Fonts": [".ttf", ".otf", ".woff", ".woff2"],
    }

    def __init__(self, source_folder, dry_run=False, by_date=False):
        self.source_path = Path(source_folder).resolve()
        self.dry_run = dry_run
        self.by_date = by_date
        self.stats = {"moved": 0, "skipped": 0, "errors": 0}
        self.planned = set()

    def get_folder_for_extension(self, extension):
        for folder, extensions in self.FILE_TYPES.items():
            if extension.lower() in extensions:
                return folder
        return "Others"

    def get_date_folder(self, file_path):
        timestamp = file_path.stat().st_mtime
        date = datetime.fromtimestamp(timestamp)
        return date.strftime("%Y-%m")

    def sort_files(self):
        if not self.source_path.exists():
            print(f"Error: {self.source_path} does not exist")
            return

        if not self.source_path.is_dir():
            print(f"Error: {self.source_path} is not a directory")
            return

        print(f"\n{'DRY RUN MODE' if self.dry_run else 'SORTING FILES'}")
        print(f"Source: {self.source_path}")
        print("=" * 60)

        try:
            items = sorted(self.source_path.iterdir())
        except PermissionError:
            print(f"Permission denied: {self.source_path}")
            self.stats["errors"] += 1
            self._print_summary()
            return

        for item in items:
            if item.is_file() and not item.name.startswith("."):
                self._process_file(item)
            else:
                self.stats["skipped"] += 1

        self._print_summary()

    def _process_file(self, file_path):
        try:
            ext = file_path.suffix
            type_folder = self.get_folder_for_extension(ext)

            if self.by_date:
                target_folder = (
                    self.source_path / type_folder / self.get_date_folder(file_path)
                )
            else:
                target_folder = self.source_path / type_folder

            target_path = target_folder / file_path.name

            counter = 1
            while target_path.exists() or target_path in self.planned:
                target_path = target_folder / f"{file_path.stem}_{counter}{ext}"
                counter += 1

            relative_folder = target_folder.relative_to(self.source_path)

            if self.dry_run:
                print(f"Would move: {file_path.name} -> {relative_folder}")
            else:
                target_folder.mkdir(parents=True, exist_ok=True)
                shutil.move(str(file_path), str(target_path))
                print(f"Moved: {file_path.name} -> {relative_folder}")

            self.planned.add(target_path)
            self.stats["moved"] += 1

        except PermissionError:
            print(f"Permission denied: {file_path.name}")
            self.stats["errors"] += 1
        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")
            self.stats["errors"] += 1

    def _print_summary(self):
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"Files moved: {self.stats['moved']}")
        print(f"Skipped (folders and hidden files): {self.stats['skipped']}")
        print(f"Errors: {self.stats['errors']}")

        if self.dry_run:
            print("\nRun without --dry-run to actually move files")


def main():
    parser = argparse.ArgumentParser(
        description="Enhanced File Sorter - Organize your messy folders!",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python FileSorter.py ~/Downloads
  python FileSorter.py ~/Downloads --dry-run
  python FileSorter.py ~/Downloads --by-date
        """,
    )

    parser.add_argument("folder", help="Path to folder to sort")

    parser.add_argument(
        "--dry-run", action="store_true", help="Preview changes without moving files"
    )

    parser.add_argument(
        "--by-date",
        action="store_true",
        help="Organize files by modification date within type folders",
    )

    args = parser.parse_args()

    sorter = FileSorter(args.folder, args.dry_run, args.by_date)
    sorter.sort_files()


if __name__ == "__main__":
    main()
