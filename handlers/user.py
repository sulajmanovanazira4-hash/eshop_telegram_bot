# from telebot import types
# from urllib3.contrib.emscripten.fetch import is_worker_available
#
# from admin import session
# from datebase import   Session
# from models import Product
# from bot import bot
#
# session = session()
#
# def register_user_handler(bot):
#     @bot.message_handler(commands=['start', 'products'])
#     def show_products(message):
#         products = session.query(Product).filter_by(is_available=True).all()
#         markup = types.InlineKeyboardMarkup()
#         for product in products:
#             markup.add(types.InlineKeyboardButton(
#                 f'{product.name} - {product.price} сом',
#                 callback_data=f'buy_{product.id}'
#             ))
#         bot.send_message(message.chat.id, 'Наши товары: ', reply_markup=markup)