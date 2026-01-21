import requests
import time

# === НАСТРОЙКИ ===
TOKEN = "8569681664:AAHcawT2v9ISZyPHWoibv3sUBI0bUoGeL5U"  # от @BotFather
OWNER_ID = 2024747823  # твой ID
CHANNEL_LINK = "https://t.me/+iaV0cvlfhNZlMmE6"  # ссылка на твой канал

# Храним участников батла
battle_users = []
added_by = {}

# === ФУНКЦИИ ===
def send_message(chat_id, text, keyboard=None):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    if keyboard:
        data["reply_markup"] = keyboard
    requests.post(url, json=data)

def get_updates(offset=None):
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
    params = {"offset": offset, "timeout": 30}
    return requests.get(url, params=params).json()

# === ОСНОВНОЙ ЦИКЛ ===
last_update_id = 0
print("Бот запущен...")

while True:
    try:
        updates = get_updates(last_update_id + 1)
        
        if "result" in updates:
            for update in updates["result"]:
                last_update_id = update["update_id"]
                
                if "message" not in update:
                    continue
                    
                msg = update["message"]
                chat_id = msg["chat"]["id"]
                text = msg.get("text", "").strip()
                user = msg.get("from", {})
                user_id = user.get("id")
                username = user.get("username", "")
                
                # /start
                if text == "/start":
                    # Клавиатура с кнопкой на канал
                    keyboard = {
                        "inline_keyboard": [[
                            {"text": "📢 Наш канал", "url": CHANNEL_LINK}
                        ]]
                    }
                    
                    send_message(chat_id, 
                        "⚔️ <b>Батл юзеров</b>\n\n"
                        "Присылай юзернейм в формате <code>@username</code>\n"
                        "и этот юзер попадёт в батл!\n\n"
                        "/battle — посмотреть участников батла\n"
                        "/channel — ссылка на канал",
                        keyboard)
                
                # /channel - ссылка на канал
                elif text == "/channel":
                    keyboard = {
                        "inline_keyboard": [[
                            {"text": "📢 Перейти в канал", "url": CHANNEL_LINK}
                        ]]
                    }
                    send_message(chat_id, f"👉 Наш канал: {CHANNEL_LINK}", keyboard)
                
                # Посмотреть участников батла
                elif text == "/battle":
                    if not battle_users:
                        send_message(chat_id, "В батле пока никого нет.")
                    else:
                        battle_list = "<b>🎯 Участники батла:</b>\n\n"
                        for i, user in enumerate(battle_users, 1):
                            adder = added_by.get(user, "неизвестно")
                            battle_list += f"{i}. {user} (добавил: {adder})\n"
                        
                        # Добавляем ссылку на канал внизу
                        battle_list += f"\n👉 Наш канал: {CHANNEL_LINK}"
                        send_message(chat_id, battle_list)
                
                # Добавление юзера в батл
                elif text.startswith("@") and len(text) > 1:
                    target_user = text
                    
                    # Проверяем, не добавлен ли уже
                    if target_user in battle_users:
                        send_message(chat_id, f"❌ {target_user} уже в батле!")
                    else:
                        # Добавляем в батл
                        battle_users.append(target_user)
                        adder_name = f"@{username}" if username else f"id{user_id}"
                        added_by[target_user] = adder_name
                        
                        send_message(chat_id, 
                            f"✅ {target_user} добавлен в батл!\n\n"
                            f"👉 Не забудь подписаться на наш канал:\n{CHANNEL_LINK}")
                        
                        # Уведомляем владельца
                        send_message(OWNER_ID,
                            f"🆕 <b>Новый участник батла!</b>\n"
                            f"🎯 Добавлен: {target_user}\n"
                            f"👤 Добавил: {adder_name}\n"
                            f"📊 Всего участников: {len(battle_users)}")
                
                # Любой другой текст
                elif text:
                    send_message(chat_id, 
                        f"Отправь юзернейм формата <code>@username</code>\n\n"
                        f"👉 Наш канал: {CHANNEL_LINK}")
    
    except Exception as e:
        print(f"Ошибка: {e}")
    
    time.sleep(1)