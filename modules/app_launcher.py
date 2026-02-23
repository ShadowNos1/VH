import os
import subprocess
import webbrowser
from pathlib import Path
from typing import Optional
from utils.path_resolver import PathResolver


class AppLauncher:
    def __init__(self):
        self.resolver = PathResolver()
        self.vs_code_path = self.resolver.find_vscode()
        self.opera_path = self.resolver.find_opera_gx()
    
    def open_vscode(self, target: Optional[str] = None):
        """Открыть VS Code с файлом/папкой"""
        if not self.vs_code_path:
            print("VS Code не найден")
            return False
        
        cmd = [self.vs_code_path]
        if target:
            # Ищем на рабочем столе
            from utils.fuzzy_search import FuzzyFinder
            finder = FuzzyFinder()
            path = finder.find(target)
            
            if path:
                cmd.append(path)
            elif os.path.exists(target):
                cmd.append(target)
        
        subprocess.Popen(cmd, shell=True)
        return True
    
    def open_opera_gx(self, url: Optional[str] = None):
        """Открыть Opera GX"""
        if url:
            if not url.startswith(('http://', 'https://')):
                if '.' not in url:
                    url = f"https://www.google.com/search?q={url}"
                else:
                    url = f"https://{url}"
            webbrowser.open(url)
        else:
            # Пробуем открыть Opera GX напрямую
            if self.opera_path:
                subprocess.Popen([self.opera_path])
            else:
                webbrowser.open("https://google.com")
        return True
    
    def run_program(self, name: str, speak_func=None):
        """Запустить программу с рабочего стола"""
        from utils.fuzzy_search import FuzzyFinder
        finder = FuzzyFinder()
        
        path = finder.find(name)
        
        if not path:
            if speak_func:
                speak_func(f"Не нашёл {name} на рабочем столе")
            return False
        
        # Проверяем расширение
        ext = Path(path).suffix.lower()
        
        if ext in ['.exe', '.lnk', '.bat', '.cmd']:
            try:
                os.startfile(path)
                if speak_func:
                    speak_func(f"Запускаю {name}")
                return True
            except Exception as e:
                if speak_func:
                    speak_func(f"Ошибка запуска {name}")
                print(e)
                return False
        else:
            # Открываем как файл
            os.startfile(path)
            if speak_func:
                speak_func(f"Открываю {name}")
            return True