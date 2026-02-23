class WakeWordDetector:
    def __init__(self, wake_word: str = "ассистент"):
        self.wake_word = wake_word.lower()
        self.min_command_length = 3
    
    def detect(self, text: str) -> bool:
        """Проверить наличие wake word в тексте"""
        text_lower = text.lower()
        
        # Прямое совпадение
        if self.wake_word in text_lower:
            return True
        
        # Проверяем похожие варианты (опечатки)
        if len(text) > len(self.wake_word):
            # Если текст длинный, считаем что это команда
            return True
        
        return False
    
    def clean(self, text: str) -> str:
        """Убрать wake word из текста"""
        text_lower = text.lower()
        
        # Убираем wake word
        clean = text_lower.replace(self.wake_word, "").strip()
        
        # Возвращаем оригинальный регистр (кроме wake word)
        if clean:
            # Находим позицию в оригинале
            start = text_lower.find(self.wake_word)
            if start != -1:
                # Берём часть до и после
                before = text[:start]
                after = text[start + len(self.wake_word):]
                clean = (before + after).strip()
        
        return clean