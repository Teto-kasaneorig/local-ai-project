# 🥖 Kasane Teto AI — Interactive Python Portfolio Bot 🎤

Language Selection / Выбор языка / 言語選択:
* [🇬🇧 English](#-english)
* [🇯🇵 日本語](#-日本語)
* [🇷🇺 Русский](#-русский)

---

## 🇷🇺 Русский

Данный проект представляет собой интерактивное Telegram-бот портфолио, выполненное в рамках конкурса CapEducation (Уровень: Middle Python). Бот полноценно реализует обязательные блоки ТЗ и совмещает в себе продвинутого локального ИИ-собеседника на базе ollama (qwen2.5:7b), системный промпт которого кастомизирован под характер персонажа Касанэ Тэто (Kasane Teto) и историю автора.

###  Основной функционал бота
*  Интерактивное портфолио: Команды /about, /goal, /history, /mentor, /progress, /hobby, /works, /github.
*  Kasane Teto AI: Текстовые сообщения обрабатываются локальной нейросетью Ollama с прописанной личностью персонажа.
* ⚡ **Команда /raw:** Прямой запрос к ИИ для получения точных технических ответов.
*Реакция на медиафайлы:ы:** Бот распознает photo и sticker, отвечая на них случайными кастомными репликами.
*Встроенная статистика:а:** Учет отправленных сообщений, стикеров и фото с динамическим сохранением.

###  Инструкция по запуску
1. Склонируйте репозиторий и установите зависимости:
  
   pip install pyTelegramBotAPI ollama
   
2. Убедитесь, что на компьютере запущен локальный сервер Ollama с нужной моделью:
  
   ollama run qwen2.5:7b
   
3. Откройте главный скрипт, вставьте токен и запустите бота:
  
   python main.py
   
---

## 🇬🇧 English

###  Overview
An interactive Telegram Bot Portfolio built for CapEducation Middle Python Contestst**. It functions as a personal portfolio and features an integrated local AI companion via ollama (qwen2.5:7b), replicating the personalityKasane Tetoto**.

###  Features:
* Full implementation of portfolio blocks via commands (/about, /goal, etc.).
* Built-in user interaction statistics and state saving.
* Media handling for photos and stickers with custom character reactions.

---

## 🇯🇵 日本語

### CapEducation Middle Python コンテストスト**のために開発された、インタラクティブなTelegramボットポートフォリオです。ローカルLLM（ollama / qwen2.5:7b）を統合して、バーチャル重音テトテト**のキャラクター性を再現したAI相棒としても動作します。

### 🛠 特徴:
* 課題要件であるポートフォリオブロックをコマンド（/about、/goal など）で完全実装。
* ユーザーごとの統計データ記録と状態保存機能。
* 写真やスタンプに対するキャラクター特有のランダム返信機能。