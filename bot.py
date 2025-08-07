import telebot
from config import TOKEN
from database import init_db
from handlers.admin import register_admin_handler
from handlers.user import register_user_handler
from handlers.event import register_event_handler
bot = telebot.TeleBot(TOKEN)

init_db()

register_admin_handler(bot)
register_user_handler(bot)
register_event_handler(bot)

bot.infinity_polling()