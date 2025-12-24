import random
import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
import json
from datetime import date

# ======= НАСТРОЙКИ =======
import os
TOKEN = os.environ.get("TOKEN")

# Список палочек (photo_id из альбома)
STICKS = [
    "photo-186383610_457239804",
    "photo-186383610_457239805",
    "photo-186383610_457239806",
    "photo-186383610_457239807",
    "photo-186383610_457239808",
    "photo-186383610_457239809"
]

# ======= ПОДКЛЮЧЕНИЕ К VK =======
vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)

# ======= Ограничение 1 палочки в день =======
used_today = {}

def can_pull(user_id):
    today = date.today()
    if used_today.get(user_id) == today:
        return False
    used_today[user_id] = today
    return True

# ======= Клавиатура с кнопкой =======
keyboard = {
    "one_time": False,
    "buttons": [[{
        "action": {
            "type": "text",
            "label": " Вытянуть палочку"
        },
        "color": "primary"
    }]]
}

# ======= Функция отправки палочки =======
def send_stick(user_id):
    if not can_pull(user_id):
        vk.messages.send(
            user_id=user_id,
            random_id=random.randint(1, 100000),
            message="Ты уже тянул палочку сегодня!"
        )
        return

    stick = random.choice(STICKS)
    vk.messages.send(
        user_id=user_id,
        random_id=random.randint(1, 100000),
        attachment=stick,
        message="Палочка выбрана.\nПрими знак.",
        keyboard=json.dumps(keyboard)
    )

# ======= Основной цикл =======
print("Бот запущен и слушает сообщения...")
for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:
        send_stick(event.user_id)
