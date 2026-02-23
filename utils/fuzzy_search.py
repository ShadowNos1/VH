import os
import json
from pathlib import Path
from fuzzywuzzy import fuzz, process
from typing import Optional, Dict


class FuzzyFinder:
    def __init__(self, cache_path: str = "data/cache/desktop_cache.json"):
        self.desktop = Path.home() / "Desktop"
        self.cache_path = cache_path
        self.cache: Dict[str, str] = {}
        self.load_cache()
        
        if not self.cache:
            self.refresh_cache()
    
    def refresh_cache(self) -> Dict[str, str]:
        """Обновить кэш файлов рабочего стола"""
        self.cache = {}
        
        if not self.desktop.exists():
            return self.cache
        
        for item in self.desktop.iterdir():
            name = item.stem.lower()
            full_name = item.name.lower()
            
            self.cache[name] = str(item)
            self.cache[full_name] = str(item)
            
            # Добавляем варианты без цифр/версий
            clean_name = ''.join(c for c in name if c.isalpha() or c.isspace()).strip()
            if clean_name and clean_name != name:
                self.cache[clean_name] = str(item)
        
        self.save_cache()
        return self.cache
    
    def find(self, query: str, threshold: int = 70) -> Optional[str]:
        """Найти файл по нечёткому совпадению"""
        query = query.lower().strip()
        
        # Точное совпадение
        if query in self.cache:
            return self.cache[query]
        
        # Нечёткий поиск
        matches = process.extract(query, self.cache.keys(), limit=3)
        
        if matches and matches[0][1] >= threshold:
            best_match = matches[0][0]
            return self.cache[best_match]
        
        # Частичное совпадение
        for name, path in self.cache.items():
            if query in name or name in query:
                return path
        
        return None
    
    def save_cache(self):
        """Сохранить кэш"""
        os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
        with open(self.cache_path, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=2)
    
    def load_cache(self):
        """Загрузить кэш"""
        if os.path.exists(self.cache_path):
            try:
                with open(self.cache_path, 'r', encoding='utf-8') as f:
                    self.cache = json.load(f)
            except:
                self.cache = {}