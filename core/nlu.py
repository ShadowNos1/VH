import os
import json
from typing import List, Dict, Optional
from openai import OpenAI
import ollama


class LLMInterface:
    def __init__(self, config_path: str = "config/llm_config.json"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.backend = self.config["primary_backend"]
        self.fallback = self.config["fallback_backend"]
        self.messages: List[Dict] = []
        
        self._init_backend()
    
    def _init_backend(self):
        """Инициализация текущего бэкенда"""
        if self.backend == "openai_compatible":
            cfg = self.config["openai_compatible"]
            api_key = os.getenv(cfg["api_key_env"]) or os.getenv("OPENAI_API_KEY")
            
            if not api_key:
                print("⚠️ OPENAI_API_KEY не найден, переключаюсь на Ollama")
                self.backend = "ollama"
                return
            
            self.client = OpenAI(
                api_key=api_key,
                base_url=cfg["base_url"],
                timeout=cfg["timeout"]
            )
            self.model = cfg["model"]
    
    def chat(self, user_message: str, system_prompt: Optional[str] = None) -> str:
        """Отправить сообщение к LLM"""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": user_message})
        
        try:
            if self.backend == "openai_compatible":
                return self._chat_openai(messages)
            else:
                return self._chat_ollama(messages)
                
        except Exception as e:
            print(f"Ошибка {self.backend}: {e}")
            if self.backend != self.fallback:
                print(f"Переключение на {self.fallback}...")
                self.backend = self.fallback
                return self.chat(user_message, system_prompt)
            return "Извините, произошла ошибка"
    
    def _chat_openai(self, messages: List[Dict]) -> str:
        """Через OpenAI-compatible API"""
        cfg = self.config["openai_compatible"]
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=cfg["max_tokens"],
            temperature=cfg["temperature"],
            stream=False
        )
        
        return response.choices[0].message.content
    
    def _chat_ollama(self, messages: List[Dict]) -> str:
        """Через локальный Ollama"""
        cfg = self.config["ollama"]
        
        response = ollama.chat(
            model=cfg["model"],
            messages=messages
        )
        
        return response['message']['content']