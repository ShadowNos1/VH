#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Голосовой ассистент для Windows 11
Использует GPT-OSS 120B Cloud + Whisper локально
"""

import sys
import os
from pathlib import Path

# Добавляем корень проекта в PATH
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.audio import AudioRecorder
from core.stt import WhisperSTT
from core.tts import TTSEngine
from core.nlu import LLMInterface
from core.wake_word import WakeWordDetector
from modules.app_launcher import AppLauncher
from modules.file_manager import FileManager
from modules.system_control import SystemControl
from utils.cache_manager import CacheManager
from utils.logger import Logger
import json


class VoiceAssistant:
    def __init__(self):
        self.logger = Logger()
        self.logger.info("Инициализация ассистента...")
        
        # Загрузка конфига
        with open("config/config.json", "r", encoding="utf-8") as f:
            self.config = json.load(f)
        
        # Инициализация компонентов
        self.audio = AudioRecorder(self.config["audio"])
        self.stt = WhisperSTT(self.config["model"])
        self.tts = TTSEngine(self.config["assistant"])
        self.llm = LLMInterface()
        self.wake = WakeWordDetector(self.config["assistant"]["wake_word"])
        
        # Модули
        self.apps = AppLauncher()
        self.files = FileManager()
        self.system = SystemControl()
        self.cache = CacheManager()
        
        self.logger.info("Ассистент готов")
    
    def speak(self, text: str):
        """Озвучить текст"""
        print(f"🤖: {text}")
        self.tts.speak(text)
    
    def process_command(self, text: str) -> bool:
        """Обработать команду, возвращает True если обработано"""
        text_lower = text.lower().strip()
        
        # Системные команды (время, дата)
        if self.system.handle(text_lower, self.speak):
            return True
        
        # VS Code
        if any(x in text_lower for x in ["код", "vscode", "vs code"]):
            target = self._extract_target(text_lower, ["код", "vscode", "vs code", "открой", "папку", "файл"])
            self.apps.open_vscode(target)
            self.speak(f"Открываю VS Code{' с ' + target if target else ''}")
            return True
        
        # Opera GX
        if any(x in text_lower for x in ["опера", "браузер", "интернет"]):
            url = self._extract_target(text_lower, ["опера", "браузер", "открой", "сайт"])
            self.apps.open_opera_gx(url)
            return True
        
        # Файлы и папки
        if any(x in text_lower for x in ["открой", "покажи", "файл", "папку"]):
            target = self._extract_target(text_lower, ["открой", "покажи", "файл", "папку", "на", "рабочем", "столе"])
            if target:
                self.files.open_file_or_folder(target, self.speak)
                return True
        
        # Запуск программ
        if any(x in text_lower for x in ["запусти", "включи", "игру", "программу"]):
            target = self._extract_target(text_lower, ["запусти", "включи", "игру", "программу", "приложение"])
            if target:
                self.apps.run_program(target, self.speak)
                return True
        
        return False
    
    def _extract_target(self, text: str, remove_words: list) -> str:
        """Извлечь цель команды, убрав служебные слова"""
        for word in remove_words:
            text = text.replace(word, "")
        # Очищаем от лишних пробелов
        return " ".join(text.split()).strip()
    
    def chat_with_llm(self, text: str):
        """Общение через LLM"""
        system_prompt = """Ты голосовой ассистент Windows. Отвечай кратко (1-2 предложения).
        Если просят открыть программу/файл/сайт — скажи что открываешь."""
        
        response = self.llm.chat(text, system_prompt)
        self.speak(response)
    
    def run(self):
        """Главный цикл"""
        self.speak("Ассистент запущен. Скажите 'ассистент' для активации")
        
        try:
            while True:
                # Слушаем
                audio_file = self.audio.record()
                text = self.stt.transcribe(audio_file)
                
                if not text:
                    continue
                
                print(f"🎯 Распознано: '{text}'")
                
                # Проверяем wake word
                if not self.wake.detect(text):
                    continue
                
                # Убираем wake word
                command = self.wake.clean(text)
                if not command:
                    self.speak("Слушаю")
                    audio_file = self.audio.record(timeout=10)
                    command = self.stt.transcribe(audio_file)
                    print(f"🎯 Команда: '{command}'")
                
                if command:
                    # Пробуем выполнить системную команду
                    if not self.process_command(command):
                        # Или через LLM
                        self.chat_with_llm(command)
                        
        except KeyboardInterrupt:
            self.speak("До свидания")
            self.logger.info("Выключение по запросу пользователя")


if __name__ == "__main__":
    assistant = VoiceAssistant()
    assistant.run()