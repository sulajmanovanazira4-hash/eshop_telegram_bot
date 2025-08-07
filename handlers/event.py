from database import Session
from handlers.admin import session
from config import ADMIN_ID
from models import User

session = Session()


def register_event_handler(bot):
    def send_event_notifications(event_message, photo=None):
        users = session.query(User).all()
        for user in users:
            try:
                if photo:
                    # Если фото передано, отправляем фотографию
                    with open(photo, 'rb') as photo_file:
                        bot.send_photo(user.chat_id, photo_file, caption=event_message)
                else:
                    # Если фото не передано, просто отправляем текстовое сообщение
                    bot.send_message(user.chat_id, event_message)
            except Exception as e:
                print(f"Error sending message to {user.chat_id}: {e}")

    # Пример события для рассылки
    @bot.message_handler(commands=['send_event'])
    def send_event(message):
        if message.from_user.id == ADMIN_ID:  # ID администратора
            bot.send_message(message.chat.id, "Введите текст мероприятия для рассылки.")
            bot.register_next_step_handler(message, handle_event_message)

    def handle_event_message(message):
        event_message = message.text
        bot.send_message(message.chat.id, "Теперь отправьте фотографию для мероприятия (если есть).")
        bot.register_next_step_handler(message, handle_event_photo, event_message)

    def handle_event_photo(message, event_message):
        # Проверяем, если отправлена фотография
        if message.photo:
            # Получаем файл фото
            file_info = bot.get_file(message.photo[-1].file_id)
            downloaded_file = bot.download_file(file_info.file_path)

            # Сохраняем фотографию временно
            with open("event_photo.jpg", 'wb') as new_file:
                new_file.write(downloaded_file)

            # Отправляем уведомление с фотографией
            send_event_notifications(event_message, photo="event_photo.jpg")
            bot.send_message(message.chat.id, "Мероприятие с фотографией было разослано всем пользователям!")
        else:
            # Если фото не было отправлено, просто рассылаем текст
            send_event_notifications(event_message)
            bot.send_message(message.chat.id, "Мероприятие без фотографии было разослано всем пользователям!")
