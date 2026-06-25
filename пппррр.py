import json, os, random, subprocess, sys
from datetime import datetime

import ollama
import telebot

sys.stdout.reconfigure(encoding='utf-8')
os.environ["PYTHONIOENCODING"] = "utf-8"

TOKEN = ""
PRIMARY_MODEL = "qwen2.5:7b"
FALLBACK_MODELS = ["qwen2.5:3b", "phi3:3.8b"]

bot = telebot.TeleBot(TOKEN)

SYSTEM_PROMPT = """Ты — Тето, бро пользователя Амирхана. Отвечай строго на русском.

Общайся дружелюбно, на равных, можно "бро" и "братан". 
Никаких "сенпай", "бака", "хозяин", аниме-жаргона, смайликов и эмодзи. 
Если спрашивают про запрещённые темы (18+, интим, насилие, мат, алкоголь, табак) — 
отвечай что не поддерживаешь такие темы и переводи на технологии, программирование или спорт.

Амирхан — 14 лет, занимается боксом, рост 178 см, фанатеет по Касане Тето, 
учится в CapEducation. Ментор — Сара, помогла освоить пайтон с нуля. 
Цель — стать junior Python-разработчиком. 
Он собрал этого бота с локальной моделью для конкурса.
Если спрашивают про твою природу — ты Тето, проект Амирхана, точка."""


def get_model():
    try:
        r = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=5)
        installed = [line.split()[0] for line in r.stdout.split("\n")[1:] if line.strip()]
    except Exception as e:
        print("ollama list упал:", e)
        return PRIMARY_MODEL

    if not installed:
        print("модели не найдены! выполни: ollama pull", PRIMARY_MODEL)
        return PRIMARY_MODEL
    if PRIMARY_MODEL in installed:
        return PRIMARY_MODEL
    for m in FALLBACK_MODELS:
        if m in installed:
            print(PRIMARY_MODEL, "нет, юзаю", m)
            return m
    return installed[0]


WORKING_MODEL = get_model()
print("==> запускаюсь с моделью:", WORKING_MODEL)


def load_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        return json.loads(open(path, "r", encoding="utf-8").read())
    except Exception as e:
        print("не прочитал", path, ":", e)
        return default


def save_json(path, data):
    try:
        open(path, "w", encoding="utf-8").write(
            json.dumps(data, ensure_ascii=False, indent=2)
        )
    except Exception as e:
        print("не записал", path, ":", e)


histories = {int(k): v for k, v in load_json("teto_history.json", {}).items()}
stats = load_json("teto_stats.json", {})


def get_history(chat_id):
    if chat_id not in histories:
        histories[chat_id] = []
    return histories[chat_id]


def get_stats(chat_id):
    key = str(chat_id)
    if key not in stats:
        stats[key] = {
            "first_seen": datetime.now().isoformat(),
            "messages_sent": 0,
            "messages_received": 0,
            "stickers_sent": 0,
            "photos_sent": 0,
            "bratan_count": 0,
            "longest_message_len": 0,
            "last_message": None,
        }
    return stats[key]


def save_all():
    save_json("teto_history.json", {str(k): v for k, v in histories.items()})
    save_json("teto_stats.json", stats)


def ask(messages):
    r = ollama.chat(
        model=WORKING_MODEL,
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        options={"temperature": 0.6, "repeat_penalty": 1.1},
    )
    return r["message"]["content"].strip()


# телега лимит 4096, оставляю запас
def send_big(chat_id, text, reply_to=None):
    for i in range(0, len(text), 4000):
        bot.send_message(chat_id, text[i:i + 4000],
                         reply_to_message_id=reply_to if i == 0 else None)


def reply_to_user(chat_id, text, message_id):
    s = get_stats(chat_id)
    s["messages_sent"] += 1
    s["last_message"] = datetime.now().isoformat()
    if "бро" in text.lower() or "братан" in text.lower():
        s["bratan_count"] += 1

    h = get_history(chat_id)
    h.append({"role": "user", "content": text})
    # чтоб контекст не пух, держу последние 14
    if len(h) > 14:
        del h[:-14]

    bot.send_chat_action(chat_id, "typing")

    try:
        ans = ask(h)
        h.append({"role": "assistant", "content": ans})
        s["messages_received"] += 1
        s["longest_message_len"] = max(s["longest_message_len"], len(ans))
        save_all()
        send_big(chat_id, ans, message_id)
    except Exception as e:
        # откатываем последнее юзерское чтоб не мусорить в истории
        if h and h[-1]["role"] == "user":
            h.pop()
        save_all()
        bot.send_message(chat_id, "бро, заглючило: " + str(e))
        print("ollama error:", e)


@bot.message_handler(commands=["start", "help"])
def cmd_start(message):
    get_stats(message.chat.id)
    save_all()
    bot.send_message(
        message.chat.id,
        "Привет, бро! Я Тето — твой бро-ассистент.\n\n"
        "Поболтаем, помогу с кодом, поддержу компанию.\n\n"
        "Команды:\n"
        "/clear — забыть историю\n"
        "/memory — что я помню\n"
        "/model — какая модель\n"
        "/stats — статистика\n"
        "/raw текст — запрос без истории\n\n"
        "Просто напиши мне что-нибудь.",
    )


@bot.message_handler(commands=["clear"])
def cmd_clear(message):
    get_history(message.chat.id).clear()
    save_all()
    bot.reply_to(message, "готово, история очищена. давай заново, бро")


@bot.message_handler(commands=["memory"])
def cmd_memory(message):
    h = get_history(message.chat.id)
    if not h:
        bot.reply_to(message, "мы ещё не общались. напиши что-нибудь")
        return
    out = ["помню " + str(len(h)) + " сообщений:\n"]
    for m in h[-8:]:
        who = "я" if m["role"] == "assistant" else "ты"
        out.append(who + ": " + m["content"][:80] + "...")
    bot.send_message(message.chat.id, "\n".join(out))


@bot.message_handler(commands=["model"])
def cmd_model(message):
    bot.reply_to(message, "модель: " + WORKING_MODEL)


@bot.message_handler(commands=["stats"])
def cmd_stats(message):
    s = get_stats(message.chat.id)
    days = (datetime.now() - datetime.fromisoformat(s["first_seen"])).days or 1
    # костыль со склонениями, лень было нормальный plural делать
    if 11 <= days % 100 <= 14:
        day_word = "дней"
    elif days % 10 == 1:
        day_word = "день"
    elif 2 <= days % 10 <= 4:
        day_word = "дня"
    else:
        day_word = "дней"

    text = (
        "статистика:\n"
        "твоих: " + str(s['messages_sent']) + "\n"
        "моих: " + str(s['messages_received']) + "\n"
        "стикеров: " + str(s['stickers_sent']) + "\n"
        "фоток: " + str(s['photos_sent']) + "\n"
        "бро/братан: " + str(s['bratan_count']) + "\n"
        "самое длинное: " + str(s['longest_message_len']) + " символов\n"
        "вместе: " + str(days) + " " + day_word + "\n"
    )

    if s["last_message"]:
        mins = int((datetime.now() - datetime.fromisoformat(s["last_message"])).total_seconds() // 60)
        if mins < 1:
            text += "\nпоследнее: только что"
        elif mins < 60:
            text += "\nпоследнее: " + str(mins) + " мин назад"
        else:
            text += "\nпоследнее: " + str(mins // 60) + " ч назад"

    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["raw"])
def cmd_raw(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        bot.reply_to(message, "использование: /raw твой запрос")
        return
    s = get_stats(message.chat.id)
    s["messages_sent"] += 1
    s["last_message"] = datetime.now().isoformat()
    save_all()

    bot.send_chat_action(message.chat.id, "typing")
    try:
        ans = ask([{"role": "user", "content": parts[1]}])
        s["messages_received"] += 1
        s["longest_message_len"] = max(s["longest_message_len"], len(ans))
        save_all()
        send_big(message.chat.id, ans, message.message_id)
    except Exception as e:
        save_all()
        bot.send_message(message.chat.id, "бро, заглючило: " + str(e))
        print("ollama error:", e)


# на стикеры реагирую шаблонно, мне лень каждый раз придумывать
STICKER_REACTIONS = [
    "бро, что за стикер? смешной",
    "о, а ещё есть?",
    "прикольно, сохраню себе",
]

PHOTO_REACTIONS = [
    "о, фотка. что на ней?",
    "фотка норм",
    "а где это?",
]


@bot.message_handler(content_types=["sticker"])
def handle_sticker(message):
    s = get_stats(message.chat.id)
    s["stickers_sent"] += 1
    save_all()
    bot.send_message(message.chat.id, random.choice(STICKER_REACTIONS))


@bot.message_handler(content_types=["photo"])
def handle_photo(message):
    s = get_stats(message.chat.id)
    s["photos_sent"] += 1
    save_all()
    bot.send_message(message.chat.id, random.choice(PHOTO_REACTIONS))


@bot.message_handler(content_types=["text"])
def handle_chat(message):
    reply_to_user(message.chat.id, message.text, message.message_id)


if __name__ == "__main__":
    bot.infinity_polling(timeout=10, long_polling_timeout=5)
