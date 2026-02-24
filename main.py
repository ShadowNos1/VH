#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Голосовой ассистент Макс для Windows 11
"""

import sys
import os
import random
from pathlib import Path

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
        
        with open("config/config.json", "r", encoding="utf-8") as f:
            self.config = json.load(f)
        
        self.audio = AudioRecorder(self.config["audio"])
        self.stt = WhisperSTT(self.config["model"])
        self.tts = TTSEngine(self.config["assistant"])
        self.llm = LLMInterface()
        self.wake = WakeWordDetector(self.config["assistant"])
        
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
        
        # Приветствия
        if any(x in text_lower for x in ["привет", "здравствуй", "хай", "ку"]):
            self.speak(self.wake.get_random_greeting())
            return True
        
        # Как дела
        if any(x in text_lower for x in ["как дела", "как ты", "как поживаешь"]):
            responses = [
                "Отлично, готов помогать!",
                "Всё супер, жду команд",
                "Лучше всех, что нужно?",
                "Работаю на полную!"
            ]
            self.speak(random.choice(responses))
            return True
        
        # Кто ты
        if any(x in text_lower for x in ["кто ты", "как тебя зовут", "твое имя"]):
            self.speak("Я Макс, твой голосовой ассистент. Можешь звать меня Макс, Максик или Максончик!")
            return True
        
        # Системные команды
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
        """Извлечь цель команды"""
        for word in remove_words:
            text = text.replace(word, "")
        return " ".join(text.split()).strip()
    
    def chat_with_llm(self, text: str):
        """Общение через LLM"""
        system_prompt = f"""Ты голосовой ассистент по имени {self.config['assistant']['name']}. 
        Отвечай кратко (1-2 предложения). Если просят открыть программу/файл/сайт — скажи что открываешь."""
        
        response = self.llm.chat(text, system_prompt)
        self.speak(response)
    
    def run(self):
        """Главный цикл"""
        greetings = [
            "Макс на связи",
            "Привет, я Макс",
            "Макс готов к работе",
            "Я тут, что нужно?",
            "Слушаю тебя, босс"
        ]
        self.speak(random.choice(greetings))
        
        try:
            while True:
                audio_file = self.audio.record()
                text = self.stt.transcribe(audio_file)
                
                if not text:
                    continue
                
                print(f"🎯 Распознано: '{text}'")
                
                if not self.wake.detect(text):
                    continue
                
                command = self.wake.clean(text)
                
                if not command or len(command) < 2:
                    self.speak(self.wake.get_random_greeting())
                    
                    audio_file = self.audio.record(timeout=10)
                    command = self.stt.transcribe(audio_file)
                    print(f"🎯 Команда: '{command}'")
                
                if command:
                    if not self.process_command(command):
                        self.chat_with_llm(command)
                        
        except KeyboardInterrupt:
            farewells = [
                "Пока-пока",
                "До встречи",
                "Если что, я тут",
                "Выключаюсь",
                "Был рад помочь"
            ]
            self.speak(random.choice(farewells))
            self.logger.info("Выключение по запросу пользователя")


if __name__ == "__main__":
    assistant = VoiceAssistant()
    assistant.run()