import os
from pathlib import Path
from typing import Optional
from utils.fuzzy_search import FuzzyFinder


class FileManager:
    def __init__(self):
        self.finder = FuzzyFinder()
        self.desktop = Path.home() / "Desktop"
    
    def open_file_or_folder(self, name: str, speak_func=None) -> bool:
        """Открыть файл или папку на рабочем столе"""
        path = self.finder.find(name)
        
        if not path:
            if speak_func:
                speak_func(f"Не нашёл {name} на рабочем столе")
            return False
        
        try:
            os.startfile(path)
            
            if os.path.isdir(path):
                if speak_func:
                    speak_func(f"Открываю папку {name}")
            else:
                if speak_func:
                    speak_func(f"Открываю {name}")
            
            return True
            
        except Exception as e:
            if speak_func:
                speak_func(f"Не удалось открыть {name}")
            print(f"Ошибка: {e}")
            return False
    
    def get_desktop_items(self) -> list:
        """Получить список файлов рабочего стола"""
        return self.finder.refresh_cache()