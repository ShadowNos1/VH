import os
import shutil
from pathlib import Path


class PathResolver:
    """Определение путей к программам"""
    
    @staticmethod
    def find_vscode() -> str:
        """Найти VS Code"""
        # Проверяем PATH
        code_path = shutil.which("code")
        if code_path:
            return code_path
        
        # Стандартные пути Windows
        possible_paths = [
            Path.home() / "AppData/Local/Programs/Microsoft VS Code/bin/code.cmd",
            Path.home() / "AppData/Local/Programs/Microsoft VS Code/bin/code.exe",
            Path("C:/Program Files/Microsoft VS Code/bin/code.exe"),
            Path("C:/Program Files (x86)/Microsoft VS Code/bin/code.exe"),
        ]
        
        for path in possible_paths:
            if path.exists():
                return str(path)
        
        return ""
    
    @staticmethod
    def find_opera_gx() -> str:
        """Найти Opera GX"""
        possible_paths = [
            Path.home() / "AppData/Local/Programs/Opera GX/launcher.exe",
            Path("C:/Program Files/Opera GX/launcher.exe"),
            Path("C:/Program Files (x86)/Opera GX/launcher.exe"),
        ]
        
        for path in possible_paths:
            if path.exists():
                return str(path)
        
        return ""
    
    @staticmethod
    def get_desktop_path() -> Path:
        """Получить путь к рабочему столу"""
        return Path.home() / "Desktop"