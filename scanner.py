
import math
import time
import stat
import json
import platform
from pathlib import Path
from datetime import datetime
from tkinter import filedialog
from tqdm import tqdm
from termcolor import cprint
from termcolor import colored


PROGRESS_BAR_COLOR = "#32CD32"




class FolderScanner:

    def __init__(self, target_folder: Path, output_folder: Path):
        self.target_folder = target_folder
        self.output_folder = output_folder
        self.total_size : int = 0

        self.data_list = []
        self.total_directories_scanned = 0
        self.total_files_sized = 0
        self.root_folder_file_size = 0
        self.system = platform.system()



    @staticmethod
    def select_folder() -> Path:
        """Use a simple tkinter FileDialog for the user to specify a directory"""
        folder = filedialog.askdirectory(initialdir=Path.cwd(),mustexist=True)
        full_folder_path = Path(folder)
        return full_folder_path

    @staticmethod
    def convert_size(size_bytes) -> str:
        """Pass in the total number of bytes in a folder and return the size as kilo/mega/giga/terabytes"""
        if size_bytes == 0:
            return "0B"
        size_name = ("B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        return "%s %s" % (s, size_name[i])

 
    def get_dir_size(self, folderpath:Path) -> tuple[int, int]:
        """Return the total size in bytes and number of files under a directory."""
        size = 0
        filecount = 0
        for path, dirs, files in folderpath.walk():
            for f in files:
                
                fp = path / f
                if self.is_hidden(fp):
                    continue
                filecount += 1
                size += fp.stat().st_size
            
        return size, filecount

    def is_hidden(self, path : Path) -> bool:
        if self.system in ("Linux", "Darwin"):
            return path.name.startswith(".")
        if self.system == "Windows":
            stats = path.stat()
            return bool(stats.st_file_attributes & stat.FILE_ATTRIBUTE_HIDDEN)

        return False




    def create_filename(self) -> Path:
        """Take the target folder and generate a unique filename for its scan results"""
        ##First we create a folder with the same name as the target folder within the output folder
        storage_folder = self.output_folder / self.target_folder.name
        if not storage_folder.exists():
            storage_folder.mkdir(parents=True, exist_ok=True)
        now = datetime.now()
        filename = f"scan_{now.day}_{now.month}_{now.year}.json"
        dupe_count = 1
        while Path(storage_folder / filename).exists():
            filename = f"scan_{now.day}_{now.month}_{now.year}({dupe_count}).json"
            dupe_count += 1

        full_filepath = storage_folder / filename
        return full_filepath


    def scan(self):
        """Main method where we loop through the folders, get their size and collate this information in a list"""
        self.start_time : float = time.time()
        output_file = self.create_filename()

        self.entries = list(self.target_folder.iterdir())
        pbar = tqdm(iterable=self.entries, colour=PROGRESS_BAR_COLOR, total=len(self.entries))

        for file in pbar:
            full_path_of_file = self.target_folder / file
            try:
                stats = full_path_of_file.stat()
            except PermissionError:
                continue
            except FileNotFoundError:
                continue
            if self.is_hidden(full_path_of_file):
                continue
            self.total_directories_scanned +=1
            scan_description = "...scanning " + colored(file, "yellow") + " ..."
            pbar.set_description(scan_description)
            if not full_path_of_file.is_dir():
                self.root_folder_file_size += stats.st_size
                self.total_files_sized += 1
                continue
            bytecount, filecount = self.get_dir_size(full_path_of_file)
            self.total_files_sized += filecount
            readable_size = self.convert_size(bytecount)
            file_results = {
                "name" : file.name,
                "size" : readable_size,
                "size_in_bytes" : bytecount
            }
            self.total_size += bytecount
            self.data_list.append(file_results)
        pbar.set_description("Done!")
        pbar.close()


        sorted_data = sorted(self.data_list, key=lambda k: k["size_in_bytes"], reverse=True)
        self.total_size += self.root_folder_file_size
        self.total_size = self.convert_size(self.total_size)
        end_time = (time.time() - self.start_time)
        
        minutes, seconds = divmod(int(end_time), 60)
        self.save_results(sorted_data, output_file, minutes, seconds)
        self.print_summary(minutes, seconds, output_file)
        


    def save_results(self, data:list, output_file:Path, minutes :int, seconds : int):
        data_dict = {
            "folder" : self.target_folder.name,
            "scan_date" : datetime.now().strftime("%Y-%m-%d"),
            "total_size" : self.total_size,
            "files_checked" : self.total_files_sized,
            "directories_scanned" : self.total_directories_scanned,
            "scan_duration" : f"{minutes} minutes, {seconds} seconds",
            "contents" : data

        }
        with output_file.open("w", encoding="utf-8") as f:
            json.dump(data_dict, f, indent=4)

        

        

    def print_summary(self, minutes, seconds, output_file):
        cprint(f"Done!\nTime Taken {minutes} minutes, and {seconds} seconds\nFiles Scanned: {self.total_files_sized}\nThe Output File Is Stored At \"{colored(output_file, 'green')}\"")