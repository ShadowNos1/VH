from datetime import datetime
import os


class SystemControl:
    def handle(self, text: str, speak_func) -> bool:
        """Обработать системную команду"""
        
        # Время
        if any(x in text for x in ["время", "который час", "сколько времени"]):
            now = datetime.now().strftime("%H:%M")
            speak_func(f"Сейчас {now}")
            return True
        
        # Дата
        if any(x in text for x in ["дата", "число", "какой сегодня", "какое сегодня"]):
            now = datetime.now().strftime("%d %B %Y")
            speak_func(f"Сегодня {now}")
            return True
        
        # Выключение (с подтверждением)
        if "выключи компьютер" in text:
            speak_func("Выключаю компьютер")
            # os.system("shutdown /s /t 0")  # Раскомментировать для реальной работы
            return True
        
        # Перезагрузка
        if "перезагрузи" in text or "перезагрузка" in text:
            speak_func("Перезагружаю компьютер")
            # os.system("shutdown /r /t 0")  # Раскомментировать
            return True
        
        # Блокировка
        if "заблокируй" in text or "блокировка" in text:
            speak_func("Блокирую компьютер")
            # os.system("rundll32.exe user32.dll,LockWorkStation")
            return True
        
        return False