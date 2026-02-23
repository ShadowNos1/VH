import json
import os
from datetime import datetime


class CacheManager:
    def __init__(self, cache_dir: str = "data/cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
    
    def get(self, key: str, max_age_minutes: int = 5):
        """Получить данные из кэша"""
        path = os.path.join(self.cache_dir, f"{key}.json")
        
        if not os.path.exists(path):
            return None
        
        # Проверяем возраст
        mtime = os.path.getmtime(path)
        age_minutes = (datetime.now().timestamp() - mtime) / 60
        
        if age_minutes > max_age_minutes:
            return None
        
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def set(self, key: str, data):
        """Сохранить данные в кэш"""
        path = os.path.join(self.cache_dir, f"{key}.json")
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)