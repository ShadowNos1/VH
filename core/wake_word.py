from fuzzywuzzy import fuzz
import random


class WakeWordDetector:
    def __init__(self, config: dict):
        self.name = config["name"]
        self.wake_words = [w.lower() for w in config.get("wake_words", ["макс"])]
        self.min_command_length = 3
        self.threshold = 75
    
    def detect(self, text: str) -> bool:
        """Проверить наличие wake word в тексте"""
        text_lower = text.lower().strip()
        
        # Точное совпадение
        for word in self.wake_words:
            if word in text_lower:
                return True
        
        # Нечёткое совпадение
        words = text_lower.split()
        for text_word in words:
            for wake_word in self.wake_words:
                similarity = fuzz.ratio(text_word, wake_word)
                if similarity >= self.threshold:
                    return True
        
        # Если текст длинный — считаем командой
        if len(text) > 10:
            return True
        
        return False
    
    def clean(self, text: str) -> str:
        """Убрать wake word из текста"""
        text_lower = text.lower()
        original = text
        
        # Ищем какое wake word было использовано
        found_word = None
        for word in self.wake_words:
            if word in text_lower:
                found_word = word
                break
        
        # Нечёткий поиск
        if not found_word:
            words = text_lower.split()
            for text_word in words:
                for wake_word in self.wake_words:
                    if fuzz.ratio(text_word, wake_word) >= self.threshold:
                        found_word = text_word
                        break
                if found_word:
                    break
        
        # Убираем найденное слово
        if found_word:
            import re
            pattern = re.compile(re.escape(found_word), re.IGNORECASE)
            clean = pattern.sub("", original, count=1).strip()
            clean = clean.lstrip(" ,.-:;!")
            return clean
        
        return text.strip()
    
    def get_random_greeting(self) -> str:
        """Случайное приветствие"""
        greetings = [
            f"Да, я тут",
            f"Слушаю тебя",
            f"Да-да",
            f"Я готов",
            f"Что нужно, босс?",
            f"На связи",
            f"Готов к делу"
        ]
        return random.choice(greetings)