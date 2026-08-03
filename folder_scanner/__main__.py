
import argparse
from pathlib import Path
from .scanner import FolderScanner


def parse_arguments():
    parser = argparse.ArgumentParser()

    parser.add_argument("--target", 
                        help="Folder to scan", 
                        type=Path)
    
    parser.add_argument("--output",
                        help="Give the path to the directory you want the results saved", 
                        type=Path)

    parser.add_argument(
        "--gui",
        action="store_true",
        help="Launch the GUI folder selector"
    )

    args = parser.parse_args()

    if args.target and not args.output:
        parser.error("--output is required when using --target")

    if args.output and not args.target:
        parser.error("--target is required when using --output")

    if args.target and not args.target.exists():
        parser.error(
            "Non-existent directory passed in"
        )

    if args.output and not args.output.exists():
        parser.error(
            "Non-existent directory passed in"
        )


    if args.target is None and args.output is None and not args.gui:
            parser.error(
                "Either provide --target and --output, or use --gui"
            )


    return args






def main():
    args = parse_arguments()

    if args.gui:
        target_folder = FolderScanner.select_folder()
        if not target_folder:
            print("Invalid Folder Selected...")
            return
        output_folder = FolderScanner.select_folder()
        if not output_folder:
            print("Invalid Folder Selected...")
            return
    else:
        target_folder = args.target
        output_folder = args.output



    if not target_folder:
        print("No target Selected")
        return

    scanner = FolderScanner(target_folder, output_folder)
    scanner.scan()


if __name__ == "__main__":
    main()