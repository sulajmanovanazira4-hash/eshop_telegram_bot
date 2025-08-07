#handlers/admin.py
import os
import telebot
from pyexpat.errors import messages
from telebot import types
from datebase import Session
from models import Product
from config import ADMIN_ID

session = Session()


def register_admin_handler(bot: telebot.TeleBot):
    @bot.message_handler(commands=['admin'])
    def admin_panel(message):
        if message.from_user.id != ADMIN_ID:
            return bot.send_message(message.chat.id, "⛔️ Доступ запрещен")

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add("➕ Добавить товар", "🗑 Удалить товар")
        markup.add("📋 Список товаров")
        bot.send_message(message.chat.id, "Админ-панель:", reply_markup=markup)

    # --- Добавление товара ---
    @bot.message_handler(func=lambda m: m.text == "➕ Добавить товар" and m.from_user.id == ADMIN_ID)
    def add_product_name(message):
        msg = bot.send_message(message.chat.id, "Введите название товара:")
        bot.register_next_step_handler(msg, add_product_price)

    def add_product_price(message):
        name = message.text
        msg = bot.send_message(message.chat.id, "Введите цену:")
        bot.register_next_step_handler(msg, lambda m: add_product_desc(name, m))

    def add_product_desc(name, message):
        try:
            price = float(message.text)
            msg = bot.send_message(message.chat.id, "Введите описание:")
            bot.register_next_step_handler(msg, lambda m: add_product_photo(name, price, m))
        except ValueError:
            bot.send_message(message.chat.id, "❌ Цена должна быть числом")

    def add_product_photo(name, price, message):
        desc = message.text
        msg = bot.send_message(message.chat.id, "Отправьте фото товара:")
        bot.register_next_step_handler(msg, lambda m: save_product(name, price, desc, m))

    def save_product(name, price, desc, message):
        if not message.photo:
            return bot.send_message(message.chat.id, "❌ Нужно отправить фото")

        file_info = bot.get_file(message.photo[-1].file_id)
        downloaded_file = bot.download_file(file_info.file_path)

        os.makedirs("product_images", exist_ok=True)
        file_path = f"product_images/{message.photo[-1].file_id}.jpg"

        with open(file_path, 'wb') as f:
            f.write(downloaded_file)

        product = Product(name=name, price=price, description=desc, image_path=file_path)
        session.add(product)
        session.commit()

        bot.send_message(message.chat.id, f"✅ Товар '{name}' добавлен!")

    @bot.message_handler(func=lambda m: m.text == "🗑 Удалить товар" and m.from_user.id == ADMIN_ID)
    def delete_product(message):
        products = session.query(Product).all()
        if not products:
            return bot.send_message(message.chat.id, "❌ Нет товаров")

        markup = types.InlineKeyboardMarkup()
        for product in products:
            markup.add(types.InlineKeyboardButton(
                f"❌ {product.name}", callback_data=f"del_{product.id}"
            ))
        bot.send_message(message.chat.id, "Выберите товар для удаления:", reply_markup=markup)

    @bot.callback_query_handler(func=lambda call: call.data.startswith("del_"))
    def confirm_delete(call):
        product_id = int(call.data.split("_")[1])
        product = session.query(Product).get(product_id)

        if product:
            session.delete(product)
            session.commit()
            if product.image_path and os.path.exists(product.image_path):
                os.remove(product.image_path)
            bot.answer_callback_query(call.id, "🗑 Удалено")
            bot.edit_message_text("✅ Товар удален", call.message.chat.id, call.message.message_id)
        else:
            bot.answer_callback_query(call.id, "❌ Не найден")

    @bot.message_handler(func=lambda m: m.text == "📋 Список товаров" and m.from_user.id == ADMIN_ID)
    def list_products(message):
        products = session.query((Product).all)
        if not products:
              return bot.send_message(messages.chat.id, 'нет товаров')

        for p in products :
            with open(p.image_path, 'rb') as img:
                availability = '✅ В наличии' if p.is_available else '❌ Нет в наличии'
                caption = f'{p.id}. {p.name}\n{p.price} сом\n{p.description}\n{availability}'
                bot.send_photo(message.chat.id, img, caption=caption)

            # --- Изменение доступности товара ( В наличии/Нет в наличии )---
            @bot.message_handler(func=lambda m: m.text == "🔄 Изменить доступность" and m.from_user.id == ADMIN_ID)
            def change_availability(message):
                products = session.query(Product).all()
                if not products:
                    return bot.send_message(message.chat.id, "❌ Нет товаров")

                markup = types.InlineKeyboardMarkup()
                for product in products:
                    status = '✅' if product.is_available else '❌'
                    markup.add(types.InlineKeyboardButton(
                        f'{status} {product.name}',
                        callback_data=f"avail_{product.id}"
                    ))
                bot.send_message(message.chat.id, "Выберите товар для изменения доступности:", reply_markup=markup)

            @bot.callback_query_handler(func=lambda call: call.data.startswith("avail_"))
            def toggle_availability(call):
                product_id = int(call.data.split("_")[1])
                product = session.query(Product).get(product_id)

                if not product:
                    return bot.answer_callback_query(call.id, "❌ Товар не найден")

                product.is_available = not product.is_available
                session.commit()

                new_status = '✅ в наличии' if product.is_available else '❌ нет в наличии'
                bot.answer_callback_query(call.id, f'{product.name} теперь {new_status}')

                products = session.query(Product).all()
                markup = types.InlineKeyboardMarkup()
                for p in products:
                    s = '✅' if p.is_available else '❌'
                    markup.add(types.InlineKeyboardButton(
                        f'{s} {p.name}', callback_data=f"avail_{p.id}"
                    ))
                try:
                    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=markup)
                except Exception:
                    pass



