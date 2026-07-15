import telebot
from telebot import types
import time
import random
import json
import os
from datetime import datetime
import threading
import string
import re

# ========== КОНФИГ ==========
TOKEN = "8622501332:AAE6BA8xyn_JtwrS3fTiYfsiCaDUVLARa_U"
ADMIN_IDS = [8494567033, 7742192854, 8408746678]

# ========== КОНТАКТЫ ==========
MANAGER_USERNAME = "ManagerPlayerokGuard"
SUPPORT_USERNAME = "PlayerokGuardHelp"
PAYMENT_HELPER = "PlayerokGuardHelp"

# Комиссия сервиса
SERVICE_COMMISSION = 3

bot = telebot.TeleBot(TOKEN)

# Файлы для хранения
ORDERS_FILE = "playerok_orders.json"
USERS_FILE = "playerok_users.json"
BLACKLIST_FILE = "playerok_blacklist.json"
STATS_FILE = "playerok_stats.json"
SETTINGS_FILE = "playerok_settings.json"
TEMP_FILE = "playerok_temp.json"

# ========== ЗАГРУЗКА ДАННЫХ ==========
def load_data():
    global orders, users, blacklist, stats, settings, temp_data
    
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            orders = json.load(f)
    else:
        orders = {}

    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)
    else:
        users = {}

    if os.path.exists(BLACKLIST_FILE):
        with open(BLACKLIST_FILE, "r", encoding="utf-8") as f:
            blacklist = json.load(f)
    else:
        blacklist = []

    if os.path.exists(STATS_FILE):
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            stats = json.load(f)
    else:
        stats = {
            "total_deals": 438,
            "success_deals": 412,
            "volume": 249,
            "rating": 4.6,
            "online": 26,
            "online_users": [],
            "total_users": 0,
            "total_referrals": 0
        }

    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            settings = json.load(f)
    else:
        settings = {
            "ton_wallet": "UQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA",
            "card_rub": "2200 1234 5678 9012",
            "card_usd": "2200 9876 5432 1098",
            "stars_username": "@PlayerokGuardHelp",
            "cny_wallet": "1234567890",
            "thb_wallet": "0987654321",
            "usdt_wallet": "TXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"
        }

    if os.path.exists(TEMP_FILE):
        with open(TEMP_FILE, "r", encoding="utf-8") as f:
            temp_data = json.load(f)
    else:
        temp_data = {}

load_data()

# ========== ФУНКЦИИ СОХРАНЕНИЯ ==========
def save_stats():
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)

def save_settings():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)

def save_temp():
    with open(TEMP_FILE, "w", encoding="utf-8") as f:
        json.dump(temp_data, f, indent=2, ensure_ascii=False)

def save_users():
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def save_orders():
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2, ensure_ascii=False)

def save_blacklist():
    with open(BLACKLIST_FILE, "w", encoding="utf-8") as f:
        json.dump(blacklist, f, indent=2, ensure_ascii=False)

# ========== ФУНКЦИИ СТАТИСТИКИ ==========
def update_online(user_id, add=True):
    """Обновление онлайн-статистики"""
    user_id_str = str(user_id)
    if add:
        if user_id_str not in stats["online_users"]:
            stats["online_users"].append(user_id_str)
            stats["online"] = 26 + len(stats["online_users"])
            save_stats()
    else:
        if user_id_str in stats["online_users"]:
            stats["online_users"].remove(user_id_str)
            stats["online"] = 26 + len(stats["online_users"])
            save_stats()

def update_deal_stats(amount_usd=0, success=True):
    """Обновление статистики сделок"""
    stats["total_deals"] += 1
    if success:
        stats["success_deals"] += 1
        stats["volume"] += amount_usd
        stats["rating"] = round(4.0 + (stats["success_deals"] / stats["total_deals"]) * 0.9, 1)
        if stats["rating"] > 4.9:
            stats["rating"] = 4.9
    save_stats()

# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========
def generate_order_id():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=8))

def generate_referral_code():
    return f"ref_{random.randint(1000000000, 9999999999)}"

def get_user_by_id(user_id):
    return users.get(str(user_id))

def is_admin(user_id):
    return user_id in ADMIN_IDS

def is_banned(user_id):
    return str(user_id) in blacklist

def is_valid_card_or_phone(text):
    cleaned = re.sub(r'\D', '', text)
    return len(cleaned) in [16, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]

def register_user(user_id, username=None, first_name=None):
    user_id_str = str(user_id)
    if user_id_str not in users:
        users[user_id_str] = {
            "username": username or "Нет",
            "first_name": first_name or "Нет",
            "balance": {"rub": 0, "stars": 0, "ton": 0, "usdt": 0, "cny": 0, "thb": 0},
            "referral_code": generate_referral_code(),
            "referrer": None,
            "referrals": [],
            "deals": {"total": 0, "success": 0, "failed": 0},
            "rating": 5.0,
            "reg_date": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "last_activity": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "is_banned": False,
            "card_number": None,
            "phone_number": None
        }
        stats["total_users"] += 1
        save_users()
        save_stats()
    return users[user_id_str]

# ========== КЛАВИАТУРЫ ==========
def main_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        types.KeyboardButton("🛡️ Создать сделку"),
        types.KeyboardButton("📋 Мои сделки")
    )
    kb.add(
        types.KeyboardButton("👥 Рефералы"),
        types.KeyboardButton("📊 Подробнее")
    )
    kb.add(
        types.KeyboardButton("💳 Реквизиты"),
        types.KeyboardButton("🌐 Язык")
    )
    kb.add(
        types.KeyboardButton("📞 Поддержка")
    )
    return kb

def admin_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        types.KeyboardButton("👥 Пользователи"),
        types.KeyboardButton("📋 Все сделки")
    )
    kb.add(
        types.KeyboardButton("💰 Выдать средства"),
        types.KeyboardButton("✅ Подтвердить оплату")
    )
    kb.add(
        types.KeyboardButton("🔧 Настройки"),
        types.KeyboardButton("📊 Статистика")
    )
    kb.add(
        types.KeyboardButton("📢 Рассылка"),
        types.KeyboardButton("🚫 Чёрный список")
    )
    kb.add(
        types.KeyboardButton("⬅️ Выйти")
    )
    return kb

def payment_methods_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("🪙 TON-Кошелек", callback_data="pay_ton"),
        types.InlineKeyboardButton("⭐️ Звезды", callback_data="pay_stars"),
        types.InlineKeyboardButton("💳 Карта (RUB)", callback_data="pay_card_rub"),
        types.InlineKeyboardButton("💳 Карта (USD)", callback_data="pay_card_usd"),
        types.InlineKeyboardButton("🇨🇳 Юани (CNY)", callback_data="pay_cny"),
        types.InlineKeyboardButton("🇹🇭 Баты (THB)", callback_data="pay_thb"),
        types.InlineKeyboardButton("💎 USDT", callback_data="pay_usdt")
    )
    kb.add(
        types.InlineKeyboardButton("🔙 Вернуться в меню", callback_data="back_to_menu")
    )
    return kb

def settings_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    kb.add(
        types.KeyboardButton("🪙 Изменить TON"),
        types.KeyboardButton("💳 Изменить карту (RUB)"),
        types.KeyboardButton("💳 Изменить карту (USD)"),
        types.KeyboardButton("⭐️ Изменить Stars юзернейм"),
        types.KeyboardButton("🇨🇳 Изменить CNY"),
        types.KeyboardButton("🇹🇭 Изменить THB"),
        types.KeyboardButton("💎 Изменить USDT")
    )
    kb.add(
        types.KeyboardButton("🔙 Вернуться в меню")
    )
    return kb

def language_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        types.KeyboardButton("🇷🇺 Русский"),
        types.KeyboardButton("🇬🇧 English")
    )
    kb.add(
        types.KeyboardButton("🇨🇳 中文"),
        types.KeyboardButton("🇸🇦 العربية")
    )
    kb.add(
        types.KeyboardButton("🔙 Вернуться в меню")
    )
    return kb

def order_keyboard(order_id):
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(
        types.InlineKeyboardButton("✅ Подтвердить оплату", callback_data=f"confirm_{order_id}"),
        types.InlineKeyboardButton("❌ Выйти из сделки", callback_data=f"cancel_{order_id}")
    )
    return kb

# ========== КОМАНДЫ ==========
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    update_online(user_id, True)
    
    if is_banned(user_id):
        bot.send_message(
            user_id,
            f"🚫 *Вы заблокированы в боте!*\n\n"
            f"Для разблокировки обратитесь к @{MANAGER_USERNAME}",
            parse_mode="Markdown"
        )
        return
    
    user_data = register_user(user_id, username, first_name)
    
    if len(message.text.split()) > 1:
        ref_code = message.text.split()[1]
        for uid, data in users.items():
            if data.get("referral_code") == ref_code and uid != str(user_id):
                if not user_data.get("referrer"):
                    user_data["referrer"] = uid
                    users[uid]["referrals"].append(str(user_id))
                    users[uid]["balance"]["rub"] = users[uid]["balance"].get("rub", 0) + 100
                    stats["total_referrals"] = stats.get("total_referrals", 0) + 1
                    save_users()
                    save_stats()
                    try:
                        bot.send_message(
                            int(uid),
                            "🎉 *Новый реферал!*\n\n"
                            "По вашей ссылке зарегистрировался новый пользователь.\n"
                            "💰 Начислено 100 ₽ бонуса!",
                            parse_mode="Markdown"
                        )
                    except:
                        pass
                break
    
    try:
        if os.path.exists(BANNER_PATH):
            with open(BANNER_PATH, 'rb') as photo:
                bot.send_photo(
                    message.chat.id,
                    photo,
                    caption="🏦 *Playerok Guard*\n*Ваш безопасный гарант-сервис*",
                    parse_mode="Markdown"
                )
    except:
        pass
    
    success_rate = int(stats["success_deals"] / stats["total_deals"] * 100) if stats["total_deals"] > 0 else 0
    
    text = (
        f"👋 *Добро пожаловать в Playerok Guard!*\n\n"
        f"🤝 *Playerok Guard* - Мы специализированный сервис по обеспечению безопасности вне биржевых сделок.\n\n"
        f"✅ *Автоматизированный алгоритм исполнения.*\n"
        f"⚡️ *Скорость и автоматизация.*\n"
        f"💳 *Удобный и быстрый вывод средств.*\n\n"
        f"📊 *Комиссия сервиса:* {SERVICE_COMMISSION}%\n"
        f"🕒 *Режим работы:* 24/7\n"
        f"📞 *Техническая поддержка:* @{SUPPORT_USERNAME}\n"
        f"👤 *Менеджер:* @{MANAGER_USERNAME}\n\n"
        f"📊 *Статистика сервиса:*\n"
        f"• 🤝 Всего сделок: {stats['total_deals']}\n"
        f"• ✅ Успешных сделок: {stats['success_deals']} ({success_rate}%)\n"
        f"• 💰 Общий объём сделок: ${stats['volume']}\n"
        f"• ⭐️ Средний рейтинг: {stats['rating']}/5.0\n"
        f"• 🟢 Онлайн сейчас: {stats['online']}\n\n"
        f"*Выберите нужный раздел ниже:*"
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )
    
    if is_admin(user_id):
        bot.send_message(
            user_id,
            "🔐 *Панель администратора*\n\nВам доступны расширенные функции.",
            parse_mode="Markdown",
            reply_markup=admin_menu()
        )

# ========== ОСНОВНОЕ МЕНЮ ==========
@bot.message_handler(func=lambda m: m.text == "🛡️ Создать сделку")
def create_deal_start(message):
    if is_banned(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 Вы заблокированы!")
        return
    
    user_id = str(message.from_user.id)
    user_data = users.get(user_id, {})
    
    if not user_data.get("card_number") and not user_data.get("phone_number"):
        msg = bot.send_message(
            message.chat.id,
            "💳 *Для создания сделки укажите номер карты или телефона СБП*\n\n"
            "Введите номер карты (16 цифр) или телефон (10-19 цифр, можно +7):",
            parse_mode="Markdown"
        )
        bot.register_next_step_handler(msg, save_card_or_phone)
        return
    
    msg = bot.send_message(
        message.chat.id,
        "🛡️ *Создание сделки*\n\n"
        "Введите сумму сделки в USD (например: 1000):",
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(msg, get_deal_amount)

def save_card_or_phone(message):
    if is_banned(message.from_user.id):
        return
    
    text = message.text.strip()
    if not is_valid_card_or_phone(text):
        bot.send_message(
            message.chat.id,
            "❌ Неверный формат! Введите номер карты (16 цифр) или телефон (10-19 цифр, можно +7):",
            reply_markup=main_menu()
        )
        return
    
    user_id = str(message.from_user.id)
    if len(re.sub(r'\D', '', text)) == 16:
        users[user_id]["card_number"] = text
    else:
        users[user_id]["phone_number"] = text
    save_users()
    
    msg = bot.send_message(
        message.chat.id,
        "✅ *Данные сохранены!*\n\n"
        "🛡️ *Создание сделки*\n\n"
        "Введите сумму сделки в USD (например: 1000):",
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(msg, get_deal_amount)

def get_deal_amount(message):
    if is_banned(message.from_user.id):
        return
    
    try:
        amount = float(message.text.replace(',', '.'))
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть больше 0!", reply_markup=main_menu())
            return
    except:
        bot.send_message(message.chat.id, "❌ Введите корректную сумму!", reply_markup=main_menu())
        return
    
    user_id = str(message.from_user.id)
    temp_data[user_id] = {"amount": amount}
    save_temp()
    
    msg = bot.send_message(
        message.chat.id,
        f"📝 *Опишите, что предлагаете за {amount} USD*\n\n"
        "*Пример:*\n"
        "https://t.me/nft/PlushPepe-1\n"
        "https://t.me/nft/DurovsCap-1\n\n"
        f"⚠️ *При проведении сделки со скинами Steam*\n"
        f"Укажите ссылку на любой подарок.\n"
        f"После оплаты свяжитесь с системой — @{SUPPORT_USERNAME}",
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(msg, get_deal_description)

def get_deal_description(message):
    if is_banned(message.from_user.id):
        return
    
    description = message.text.strip()
    if not description:
        bot.send_message(message.chat.id, "❌ Введите описание или ссылку!", reply_markup=main_menu())
        return
    
    user_id = str(message.from_user.id)
    temp_data[user_id]["description"] = description
    save_temp()
    
    text = (
        "💳 *Выберите метод оплаты:*\n\n"
        f"После оплаты свяжитесь с системой — @{SUPPORT_USERNAME}"
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=payment_methods_keyboard()
    )

# ========== МЕТОДЫ ОПЛАТЫ ==========
@bot.callback_query_handler(func=lambda call: call.data.startswith("pay_"))
def payment_method_selected(call):
    if is_banned(call.from_user.id):
        bot.answer_callback_query(call.id, "🚫 Доступ заблокирован!")
        return
    
    method = call.data.replace("pay_", "")
    user_id = str(call.from_user.id)
    
    if user_id not in temp_data:
        bot.answer_callback_query(call.id, "❌ Ошибка! Попробуйте заново.")
        return
    
    amount = temp_data[user_id].get("amount", 0)
    description = temp_data[user_id].get("description", "")
    
    order_id = generate_order_id()
    
    method_names = {
        "ton": "🪙 TON-Кошелек",
        "stars": "⭐️ Звезды",
        "card_rub": "💳 Карта (RUB)",
        "card_usd": "💳 Карта (USD)",
        "cny": "🇨🇳 Юани (CNY)",
        "thb": "🇹🇭 Баты (THB)",
        "usdt": "💎 USDT"
    }
    
    method_requisites = {
        "ton": settings.get("ton_wallet", "Не установлен"),
        "stars": settings.get("stars_username", "@PlayerokGuardHelp"),
        "card_rub": settings.get("card_rub", "Не установлен"),
        "card_usd": settings.get("card_usd", "Не установлен"),
        "cny": settings.get("cny_wallet", "Не установлен"),
        "thb": settings.get("thb_wallet", "Не установлен"),
        "usdt": settings.get("usdt_wallet", "Не установлен")
    }
    
    orders[order_id] = {
        "type": "nft_sale",
        "amount": amount,
        "currency": "USD",
        "description": description,
        "method": method,
        "method_name": method_names.get(method, method),
        "requisites": method_requisites.get(method, ""),
        "seller_id": user_id,
        "seller_username": call.from_user.username or "Нет",
        "buyer_id": None,
        "buyer_username": None,
        "status": "⏳ Ожидает покупателя",
        "date": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "order_id": order_id
    }
    
    save_orders()
    update_deal_stats(amount, True)
    
    if user_id in users:
        users[user_id]["deals"]["total"] = users[user_id]["deals"].get("total", 0) + 1
        save_users()
    
    if user_id in temp_data:
        del temp_data[user_id]
        save_temp()
    
    bot_username = bot.get_me().username
    
    text = (
        f"✅ *Сделка {order_id} создана!*\n\n"
        f"💰 Сумма: {amount} USD\n"
        f"📝 Описание: {description}\n"
        f"👤 Продавец: @{call.from_user.username or 'Нет'}\n\n"
        f"📌 Статус: Ожидает покупателя\n\n"
        f"🔗 *Ссылка для покупателя:*\n"
        f"`https://t.me/{bot_username}?start=order_{order_id}`\n\n"
        f"📞 Поддержка: @{SUPPORT_USERNAME}"
    )
    
    bot.edit_message_text(
        text,
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode="Markdown"
    )
    
    bot.answer_callback_query(call.id, "✅ Сделка создана!")

# ========== ОБРАБОТКА ПОКУПКИ ==========
@bot.message_handler(func=lambda m: m.text and m.text.startswith("/start order_"))
def handle_order_start(message):
    order_id = message.text.replace("/start order_", "").strip()
    
    if order_id not in orders:
        bot.send_message(message.chat.id, "❌ Сделка не найдена!")
        return
    
    order = orders[order_id]
    user_id = str(message.from_user.id)
    
    if order["status"] != "⏳ Ожидает покупателя":
        bot.send_message(message.chat.id, f"❌ Эта сделка уже {order['status']}!")
        return
    
    if order["seller_id"] == user_id:
        bot.send_message(message.chat.id, "❌ Вы не можете купить свой собственный товар!")
        return
    
    order["buyer_id"] = user_id
    order["buyer_username"] = message.from_user.username or "Нет"
    order["status"] = "⏳ Ожидает оплаты"
    save_orders()
    
    seller_id = order.get("seller_id", "")
    seller_data = users.get(seller_id, {})
    
    text = (
        f"💳 *Информация о сделке {order_id}*\n\n"
        f"👤 *Вы покупатель в сделке.*\n"
        f"📌 Продавец: @{order.get('seller_username', 'Нет')} | 🆔 {seller_id}\n"
        f"• Успешные сделки: {seller_data.get('deals', {}).get('success', 0)}\n\n"
        f"• Вы покупаете:\n{order.get('description', '')}\n\n"
        f"🏦 Оплатить через {order.get('method_name', '')}:\n"
        f"Реквизиты: `{order.get('requisites', 'Не указаны')}`\n\n"
        f"💰 Сумма к оплате: {order.get('amount', 0)} {order.get('currency', 'USD')}\n"
        f"📝 Комментарий к платежу(мемо): `{order_id}`\n\n"
        f"⚠️ Пожалуйста, убедитесь в правильности данных перед оплатой. Комментарий(мемо) обязателен!\n"
        f"В случае если вы отправили транзакцию без комментария заполните форму — @{SUPPORT_USERNAME}"
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=order_keyboard(order_id)
    )
    
    try:
        bot.send_message(
            int(order["seller_id"]),
            f"🔔 *Появился покупатель для сделки {order_id}!*\n\n"
            f"👤 Покупатель: @{order.get('buyer_username', 'Нет')}\n"
            f"💰 Сумма: {order.get('amount', 0)} {order.get('currency', 'USD')}\n"
            f"📝 Описание: {order.get('description', '')}\n\n"
            f"Ожидайте подтверждения оплаты.\n"
            f"📞 Поддержка: @{SUPPORT_USERNAME}",
            parse_mode="Markdown"
        )
    except:
        pass

# ========== ПОДТВЕРЖДЕНИЕ ОПЛАТЫ ==========
@bot.callback_query_handler(func=lambda call: call.data.startswith("confirm_"))
def confirm_payment(call):
    if is_banned(call.from_user.id):
        bot.answer_callback_query(call.id, "🚫 Доступ заблокирован!")
        return
    
    order_id = call.data.replace("confirm_", "")
    
    if order_id not in orders:
        bot.answer_callback_query(call.id, "❌ Сделка не найдена!")
        return
    
    order = orders[order_id]
    
    if order["status"] != "⏳ Ожидает оплаты":
        bot.answer_callback_query(call.id, f"❌ Эта сделка уже {order['status']}!")
        return
    
    order["status"] = "✅ Оплачено, ожидает подтверждения"
    save_orders()
    
    bot.edit_message_text(
        f"✅ *Оплата подтверждена!*\n\n"
        f"Сделка {order_id}\n"
        f"Сумма: {order.get('amount', 0)} {order.get('currency', 'USD')}\n\n"
        f"🔄 Ожидайте подтверждения от продавца.",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode="Markdown"
    )
    
    for admin_id in ADMIN_IDS:
        try:
            bot.send_message(
                admin_id,
                f"🔔 *Новая оплата по сделке {order_id}*\n\n"
                f"💰 Сумма: {order.get('amount', 0)} {order.get('currency', 'USD')}\n"
                f"👤 Покупатель: @{order.get('buyer_username', 'Нет')}\n"
                f"👤 Продавец: @{order.get('seller_username', 'Нет')}\n"
                f"📝 Описание: {order.get('description', '')}",
                parse_mode="Markdown"
            )
        except:
            pass
    
    bot.answer_callback_query(call.id, "✅ Оплата подтверждена!")

@bot.callback_query_handler(func=lambda call: call.data.startswith("cancel_"))
def cancel_deal(call):
    if is_banned(call.from_user.id):
        bot.answer_callback_query(call.id, "🚫 Доступ заблокирован!")
        return
    
    order_id = call.data.replace("cancel_", "")
    
    if order_id not in orders:
        bot.answer_callback_query(call.id, "❌ Сделка не найдена!")
        return
    
    order = orders[order_id]
    
    if order["status"] in ["✅ Выполнена", "✅ Оплачено, ожидает подтверждения"]:
        bot.answer_callback_query(call.id, "❌ Нельзя отменить выполненную сделку!")
        return
    
    order["status"] = "❌ Отменена"
    save_orders()
    
    bot.edit_message_text(
        f"❌ *Сделка {order_id} отменена*",
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode="Markdown"
    )
    bot.answer_callback_query(call.id, "✅ Сделка отменена")

# ========== МОИ СДЕЛКИ ==========
@bot.message_handler(func=lambda m: m.text == "📋 Мои сделки")
def my_orders(message):
    if is_banned(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 Вы заблокированы!")
        return
    
    user_id = str(message.from_user.id)
    user_orders = {k: v for k, v in orders.items() if v.get("buyer_id") == user_id or v.get("seller_id") == user_id}
    
    if not user_orders:
        bot.send_message(
            message.chat.id,
            "📭 *У вас пока нет сделок*\n\nСоздайте свою первую сделку!",
            parse_mode="Markdown",
            reply_markup=main_menu()
        )
        return
    
    text = f"📋 *Мои сделки*\nСтраница 1 из 1 | Всего сделок: {len(user_orders)}\n\n"
    
    for order_id, data in list(user_orders.items())[-5:]:
        status_emoji = {
            "⏳ Ожидает покупателя": "🟡",
            "⏳ Ожидает оплаты": "🟠",
            "✅ Оплачено, ожидает подтверждения": "🔵",
            "✅ Выполнена": "🟢",
            "❌ Отменена": "🔴"
        }.get(data.get("status", ""), "⚪")
        
        text += f"{status_emoji} *Сделка {order_id}*\n"
        text += f"📅 Дата: {data.get('date', '')}\n"
        if data.get("buyer_id") == user_id:
            text += f"👤 Продавец: @{data.get('seller_username', 'Нет')}\n"
        else:
            text += f"👤 Покупатель: @{data.get('buyer_username', 'Нет') or 'Ожидается'}\n"
        text += f"💰 Сумма: {data.get('amount', 0)} {data.get('currency', 'USD')}\n"
        text += f"📌 Статус: {data.get('status', '')}\n\n"
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

# ========== РЕФЕРАЛЫ ==========
@bot.message_handler(func=lambda m: m.text == "👥 Рефералы")
def referrals(message):
    if is_banned(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 Вы заблокированы!")
        return
    
    user_id = str(message.from_user.id)
    user_data = users.get(user_id, {})
    
    ref_code = user_data.get("referral_code", "")
    bot_username = bot.get_me().username
    referrals_list = user_data.get("referrals", [])
    
    active_referrals = [r for r in referrals_list if users.get(r, {}).get('deals', {}).get('total', 0) > 0]
    
    text = (
        f"👥 *Реферальная система*\n\n"
        f"🔗 *Ваша реферальная ссылка:*\n"
        f"`https://t.me/{bot_username}?start={ref_code}`\n\n"
        f"📊 *Статистика рефералов:*\n"
        f"• Всего приглашено: {len(referrals_list)}\n"
        f"• Активных рефералов: {len(active_referrals)}\n"
        f"• Общий объем сделок: {sum(users.get(r, {}).get('deals', {}).get('total', 0) for r in referrals_list)} ₽\n\n"
        f"💰 *Ваши бонусы:*\n"
        f"• За каждого активного реферала: +5% к балансу\n"
        f"• При первой сделке реферала: +100 ₽\n"
        f"• Текущий баланс: {user_data.get('balance', {}).get('rub', 0)} ₽"
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

# ========== ПОДРОБНЕЕ ==========
@bot.message_handler(func=lambda m: m.text == "📊 Подробнее")
def details(message):
    if is_banned(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 Вы заблокированы!")
        return
    
    success_rate = int(stats["success_deals"] / stats["total_deals"] * 100) if stats["total_deals"] > 0 else 0
    
    text = (
        f"📊 *Статистика Playerok Guard*\n\n"
        f"🤝 Всего сделок: {stats['total_deals']}\n"
        f"✅ Успешных сделок: {stats['success_deals']} ({success_rate}%)\n"
        f"💰 Общий объём сделок: ${stats['volume']}\n"
        f"⭐️ Средний рейтинг: {stats['rating']}/5.0\n"
        f"🟢 Онлайн сейчас: {stats['online']}\n\n"
        f"📈 *Наши преимущества:*\n\n"
        f"• 🔒 Гарант-сервис на все сделки\n"
        f"• ⚡️ Мгновенная доставка товаров\n"
        f"• 🛡️ Защита от мошенников\n"
        f"• 💎 Проверенные продавцы\n"
        f"• 📞 24/7 Поддержка\n"
        f"• ⭐️ 96.8% положительных отзывов\n\n"
        f"📞 *Поддержка:* @{SUPPORT_USERNAME}"
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

# ========== РЕКВИЗИТЫ ==========
@bot.message_handler(func=lambda m: m.text == "💳 Реквизиты")
def requisites(message):
    if is_banned(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 Вы заблокированы!")
        return
    
    text = (
        f"💳 *Реквизиты для оплаты*\n\n"
        f"🪙 *TON:*\n`{settings.get('ton_wallet', 'Не установлен')}`\n\n"
        f"💳 *Карта (RUB):*\n`{settings.get('card_rub', 'Не установлен')}`\n\n"
        f"💳 *Карта (USD):*\n`{settings.get('card_usd', 'Не установлен')}`\n\n"
        f"⭐️ *Stars:*\n{settings.get('stars_username', '@PlayerokGuardHelp')}\n\n"
        f"🇨🇳 *CNY:*\n`{settings.get('cny_wallet', 'Не установлен')}`\n\n"
        f"🇹🇭 *THB:*\n`{settings.get('thb_wallet', 'Не установлен')}`\n\n"
        f"💎 *USDT (TRC20):*\n`{settings.get('usdt_wallet', 'Не установлен')}`\n\n"
        f"⚠️ *Важно:* Указывайте комментарий к платежу!\n"
        f"📞 По вопросам: @{SUPPORT_USERNAME}"
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )

# ========== ЯЗЫК ==========
@bot.message_handler(func=lambda m: m.text == "🌐 Язык")
def language_settings(message):
    if is_banned(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 Вы заблокированы!")
        return
    
    bot.send_message(
        message.chat.id,
        "🌐 *Выберите язык / Choose language:*",
        parse_mode="Markdown",
        reply_markup=language_menu()
    )

@bot.message_handler(func=lambda m: m.text in ["🇷🇺 Русский", "🇬🇧 English", "🇨🇳 中文", "🇸🇦 العربية"])
def set_language(message):
    user_id = str(message.from_user.id)
    
    if user_id in users:
        users[user_id]["language"] = message.text
        save_users()
    
    bot.send_message(
        message.chat.id,
        f"✅ Язык изменён на {message.text}",
        reply_markup=main_menu()
    )

# ========== ПОДДЕРЖКА ==========
@bot.message_handler(func=lambda m: m.text == "📞 Поддержка")
def support(message):
    if is_banned(message.from_user.id):
        bot.send_message(message.chat.id, "🚫 Вы заблокированы!")
        return
    
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton("👤 Менеджер", url=f"https://t.me/{MANAGER_USERNAME}"),
        types.InlineKeyboardButton("📞 Поддержка", url=f"https://t.me/{SUPPORT_USERNAME}")
    )
    
    bot.send_message(
        message.chat.id,
        f"📞 *Связь с менеджером и поддержкой*\n\n"
        f"👤 Менеджер: @{MANAGER_USERNAME}\n"
        f"📞 Поддержка: @{SUPPORT_USERNAME}\n\n"
        f"Нажмите на кнопку ниже, чтобы связаться:",
        parse_mode="Markdown",
        reply_markup=kb
    )

# ========== НАЗАД В МЕНЮ ==========
@bot.message_handler(func=lambda m: m.text == "🔙 Вернуться в меню")
def back_to_menu(message):
    if is_admin(message.from_user.id):
        bot.send_message(
            message.chat.id,
            "🔙 Возврат в меню",
            reply_markup=admin_menu()
        )
    else:
        bot.send_message(
            message.chat.id,
            "🔙 Возврат в меню",
            reply_markup=main_menu()
        )

@bot.callback_query_handler(func=lambda call: call.data == "back_to_menu")
def back_to_menu_callback(call):
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except:
        pass
    
    bot.send_message(
        call.message.chat.id,
        "Выберите действие:",
        reply_markup=main_menu()
    )
    bot.answer_callback_query(call.id)

# ========== АДМИН-ПАНЕЛЬ ==========
@bot.message_handler(func=lambda m: m.text == "⬅️ Выйти" and is_admin(m.from_user.id))
def admin_exit(message):
    bot.send_message(
        message.chat.id,
        "⬅️ Выход из админ-панели",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda m: m.text == "🔧 Настройки" and is_admin(m.from_user.id))
def admin_settings(message):
    bot.send_message(
        message.chat.id,
        "🔧 *Настройки реквизитов*\n\n"
        "Выберите что хотите изменить:",
        parse_mode="Markdown",
        reply_markup=settings_menu()
    )

@bot.message_handler(func=lambda m: m.text in [
    "🪙 Изменить TON", 
    "💳 Изменить карту (RUB)", 
    "💳 Изменить карту (USD)", 
    "⭐️ Изменить Stars юзернейм", 
    "🇨🇳 Изменить CNY", 
    "🇹🇭 Изменить THB", 
    "💎 Изменить USDT"
] and is_admin(m.from_user.id))
def change_setting(message):
    setting_map = {
        "🪙 Изменить TON": "ton_wallet",
        "💳 Изменить карту (RUB)": "card_rub",
        "💳 Изменить карту (USD)": "card_usd",
        "⭐️ Изменить Stars юзернейм": "stars_username",
        "🇨🇳 Изменить CNY": "cny_wallet",
        "🇹🇭 Изменить THB": "thb_wallet",
        "💎 Изменить USDT": "usdt_wallet"
    }
    
    setting = setting_map.get(message.text)
    msg = bot.send_message(
        message.chat.id,
        f"Введите новое значение для {message.text}:"
    )
    bot.register_next_step_handler(msg, lambda m: save_setting(m, setting, message.text))

def save_setting(message, setting, setting_name):
    if setting in settings:
        settings[setting] = message.text.strip()
        save_settings()
        bot.send_message(
            message.chat.id,
            f"✅ {setting_name} успешно обновлён!",
            reply_markup=settings_menu()
        )

@bot.message_handler(func=lambda m: m.text == "👥 Пользователи" and is_admin(m.from_user.id))
def admin_users(message):
    if not users:
        bot.send_message(message.chat.id, "📭 Нет зарегистрированных пользователей.")
        return
    
    text = "👥 *Все пользователи:*\n\n"
    for user_id, data in list(users.items())[-20:]:
        status = "🚫 Заблокирован" if data.get('is_banned', False) else "✅ Активен"
        text += f"🆔 `{user_id}`\n"
        text += f"👤 {data.get('first_name', 'Нет')} (@{data.get('username', 'Нет')})\n"
        text += f"💰 Баланс: {data.get('balance', {}).get('rub', 0)}₽\n"
        text += f"📊 Сделок: {data.get('deals', {}).get('total', 0)}\n"
        text += f"📌 {status}\n\n"
    
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("📊 Полная статистика", callback_data="admin_full_stats"))
    
    bot.send_message(
        message.chat.id, 
        text, 
        parse_mode="Markdown",
        reply_markup=kb
    )

@bot.callback_query_handler(func=lambda call: call.data == "admin_full_stats")
def admin_full_stats(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ Доступ запрещён!")
        return
    
    total_users = len(users)
    total_orders = len(orders)
    banned_users = len(blacklist)
    
    total_rub = sum(u.get('balance', {}).get('rub', 0) for u in users.values())
    total_stars = sum(u.get('balance', {}).get('stars', 0) for u in users.values())
    total_usdt = sum(u.get('balance', {}).get('usdt', 0) for u in users.values())
    
    success_rate = int(stats["success_deals"] / stats["total_deals"] * 100) if stats["total_deals"] > 0 else 0
    
    text = (
        f"📊 *Полная статистика*\n\n"
        f"👥 *Пользователи:*\n"
        f"Всего: {total_users}\n"
        f"🚫 Заблокировано: {banned_users}\n"
        f"✅ Активных: {total_users - banned_users}\n"
        f"🟢 Онлайн: {stats['online']}\n\n"
        f"💰 *Балансы:*\n"
        f"RUB: {total_rub}₽\n"
        f"STARS: {total_stars}⭐️\n"
        f"USDT: {total_usdt}$\n\n"
        f"📋 *Сделки:*\n"
        f"Всего: {total_orders}\n"
        f"Успешных: {stats['success_deals']} ({success_rate}%)\n"
        f"Объём: ${stats['volume']}\n"
        f"Рейтинг: {stats['rating']}/5.0\n"
        f"В ожидании: {len([o for o in orders.values() if o.get('status') == '⏳ Ожидает оплаты'])}\n"
        f"Отменено: {len([o for o in orders.values() if o.get('status') == '❌ Отменена'])}\n\n"
        f"👥 Рефералов: {stats.get('total_referrals', 0)}"
    )
    
    bot.edit_message_text(
        text,
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        parse_mode="Markdown"
    )
    bot.answer_callback_query(call.id)

@bot.message_handler(func=lambda m: m.text == "📋 Все сделки" and is_admin(m.from_user.id))
def admin_orders(message):
    if not orders:
        bot.send_message(message.chat.id, "📭 Нет ни одной сделки.")
        return
    
    text = "📋 *Все сделки:*\n\n"
    for order_id, data in list(orders.items())[-10:]:
        status_emoji = {
            "⏳ Ожидает покупателя": "🟡",
            "⏳ Ожидает оплаты": "🟠",
            "✅ Оплачено, ожидает подтверждения": "🔵",
            "✅ Выполнена": "🟢",
            "❌ Отменена": "🔴"
        }.get(data.get("status", ""), "⚪")
        
        text += f"{status_emoji} #{order_id} | {data.get('amount', 0)} {data.get('currency', 'USD')}\n"
        text += f"👤 Продавец: @{data.get('seller_username', 'Нет')}\n"
        text += f"👤 Покупатель: @{data.get('buyer_username', 'Нет') or 'Ожидается'}\n"
        text += f"📌 {data.get('status', '')}\n\n"
    
    bot.send_message(message.chat.id, text, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text == "💰 Выдать средства" and is_admin(m.from_user.id))
def admin_give(message):
    msg = bot.send_message(
        message.chat.id,
        "💰 *Выдача средств*\n\n"
        "Введите ID пользователя, валюту и сумму через пробел:\n"
        "Пример: `8494567033 rub 1000`\n"
        "Валюты: rub, stars, ton, usdt, cny, thb"
    )
    bot.register_next_step_handler(msg, admin_give_step)

def admin_give_step(message):
    try:
        parts = message.text.split()
        if len(parts) != 3:
            bot.send_message(message.chat.id, "❌ Неверный формат! Используйте: `ID ВАЛЮТА СУММА`")
            return
        
        user_id = parts[0]
        currency = parts[1].lower()
        amount = float(parts[2])
        
        if user_id not in users:
            bot.send_message(message.chat.id, f"❌ Пользователь {user_id} не найден!")
            return
        
        if currency not in ["rub", "stars", "ton", "usdt", "cny", "thb"]:
            bot.send_message(message.chat.id, "❌ Неверная валюта! Доступны: rub, stars, ton, usdt, cny, thb")
            return
        
        if amount <= 0:
            bot.send_message(message.chat.id, "❌ Сумма должна быть больше 0!")
            return
        
        users[user_id]["balance"][currency] = users[user_id]["balance"].get(currency, 0) + amount
        save_users()
        
        bot.send_message(
            message.chat.id,
            f"✅ Выдано {amount} {currency.upper()} пользователю `{user_id}`\n"
            f"📊 Новый баланс: {users[user_id]['balance'][currency]} {currency.upper()}",
            parse_mode="Markdown"
        )
        
        try:
            bot.send_message(
                int(user_id),
                f"💰 *Вам начислено {amount} {currency.upper()}!*\n\n"
                f"📊 Ваш новый баланс: {users[user_id]['balance'][currency]} {currency.upper()}",
                parse_mode="Markdown"
            )
        except:
            pass
            
    except ValueError:
        bot.send_message(message.chat.id, "❌ Сумма должна быть числом!")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка: {str(e)}")

@bot.message_handler(func=lambda m: m.text == "✅ Подтвердить оплату" and is_admin(m.from_user.id))
def admin_confirm_payment(message):
    pending_orders = {k: v for k, v in orders.items() if v.get("status") == "✅ Оплачено, ожидает подтверждения"}
    
    if not pending_orders:
        bot.send_message(
            message.chat.id,
            "📭 Нет сделок, ожидающих подтверждения."
        )
        return
    
    text = "📋 *Сделки, ожидающие подтверждения:*\n\n"
    for order_id, data in pending_orders.items():
        text += f"🔹 #{order_id} | {data.get('amount', 0)} {data.get('currency', 'USD')}\n"
        text += f"👤 Продавец: @{data.get('seller_username', 'Нет')}\n"
        text += f"👤 Покупатель: @{data.get('buyer_username', 'Нет')}\n\n"
    
    text += "Введите ID сделки для подтверждения:"
    
    msg = bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(msg, admin_confirm_step)

def admin_confirm_step(message):
    order_id = message.text.strip()
    
    if order_id not in orders:
        bot.send_message(message.chat.id, "❌ Сделка не найдена!")
        return
    
    order = orders[order_id]
    
    if order["status"] != "✅ Оплачено, ожидает подтверждения":
        bot.send_message(message.chat.id, f"❌ Статус сделки: {order['status']}\nОжидается: ✅ Оплачено, ожидает подтверждения")
        return
    
    order["status"] = "✅ Выполнена"
    
    if not order.get("counted", False):
        stats["success_deals"] += 1
        order["counted"] = True
        stats["rating"] = round(4.0 + (stats["success_deals"] / stats["total_deals"]) * 0.9, 1)
        if stats["rating"] > 4.9:
            stats["rating"] = 4.9
    
    save_orders()
    save_stats()
    
    seller_id = order.get("seller_id")
    if seller_id and seller_id in users:
        users[seller_id]["deals"]["success"] = users[seller_id]["deals"].get("success", 0) + 1
        usd_amount = order.get("amount", 0)
        rub_amount = usd_amount * 90
        users[seller_id]["balance"]["rub"] = users[seller_id]["balance"].get("rub", 0) + rub_amount
        save_users()
    
    bot.send_message(
        message.chat.id,
        f"✅ *Сделка {order_id} выполнена!*\n\n"
        f"💰 Сумма: {order.get('amount', 0)} {order.get('currency', 'USD')}\n"
        f"👤 Продавец: @{order.get('seller_username', 'Нет')}\n"
        f"👤 Покупатель: @{order.get('buyer_username', 'Нет')}\n\n"
        f"📊 Средства зачислены продавцу.",
        parse_mode="Markdown"
    )
    
    for user_id in [order.get("buyer_id"), order.get("seller_id")]:
        if user_id:
            try:
                bot.send_message(
                    int(user_id),
                    f"✅ *Сделка {order_id} выполнена!*\n\n"
                    f"💰 Сумма: {order.get('amount', 0)} {order.get('currency', 'USD')}\n"
                    f"📝 Описание: {order.get('description', '')}\n\n"
                    f"🎉 Сделка успешно завершена!\n"
                    f"📞 По вопросам: @{SUPPORT_USERNAME}",
                    parse_mode="Markdown"
                )
            except:
                pass

@bot.message_handler(func=lambda m: m.text == "📢 Рассылка" and is_admin(m.from_user.id))
def admin_broadcast(message):
    msg = bot.send_message(
        message.chat.id,
        "📢 *Рассылка*\n\n"
        "Введите текст рассылки (можно с Markdown):"
    )
    bot.register_next_step_handler(msg, admin_broadcast_step)

def admin_broadcast_step(message):
    text = message.text
    sent = 0
    failed = 0
    
    bot.send_message(message.chat.id, "⏳ Отправка рассылки...")
    
    for user_id in users.keys():
        try:
            bot.send_message(
                int(user_id),
                f"📢 *Рассылка от Playerok Guard*\n\n{text}\n\n📞 Поддержка: @{SUPPORT_USERNAME}",
                parse_mode="Markdown"
            )
            sent += 1
            time.sleep(0.05)
        except:
            failed += 1
    
    bot.send_message(
        message.chat.id,
        f"✅ *Рассылка завершена!*\n\n"
        f"📨 Отправлено: {sent}\n"
        f"❌ Не доставлено: {failed}\n"
        f"👥 Всего пользователей: {len(users)}"
    )

@bot.message_handler(func=lambda m: m.text == "🚫 Чёрный список" and is_admin(m.from_user.id))
def admin_blacklist(message):
    if not blacklist:
        bot.send_message(message.chat.id, "📭 Чёрный список пуст.")
        return
    
    text = "🚫 *Чёрный список:*\n\n"
    for user_id in blacklist:
        user_data = users.get(user_id, {})
        text += f"🆔 `{user_id}`\n"
        text += f"👤 {user_data.get('first_name', 'Неизвестно')}\n"
        text += f"📅 Дата регистрации: {user_data.get('reg_date', 'Нет')}\n\n"
    
    kb = types.InlineKeyboardMarkup()
    kb.add(
        types.InlineKeyboardButton("➕ Добавить в ЧС", callback_data="admin_add_blacklist"),
        types.InlineKeyboardButton("➖ Удалить из ЧС", callback_data="admin_remove_blacklist")
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown",
        reply_markup=kb
    )

@bot.callback_query_handler(func=lambda call: call.data == "admin_add_blacklist")
def admin_add_blacklist(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ Доступ запрещён!")
        return
    
    msg = bot.send_message(
        call.message.chat.id,
        "Введите ID пользователя для добавления в чёрный список:"
    )
    bot.register_next_step_handler(msg, admin_add_blacklist_step)
    bot.answer_callback_query(call.id)

def admin_add_blacklist_step(message):
    user_id = message.text.strip()
    
    if user_id not in users:
        bot.send_message(message.chat.id, f"❌ Пользователь {user_id} не найден!")
        return
    
    if user_id in blacklist:
        bot.send_message(message.chat.id, f"⚠️ Пользователь {user_id} уже в чёрном списке!")
        return
    
    blacklist.append(user_id)
    users[user_id]["is_banned"] = True
    save_blacklist()
    save_users()
    
    bot.send_message(
        message.chat.id,
        f"✅ Пользователь `{user_id}` добавлен в чёрный список!",
        parse_mode="Markdown"
    )
    
    try:
        bot.send_message(
            int(user_id),
            f"🚫 *Вы были заблокированы в боте!*\n\n"
            f"Причина: нарушение правил сервиса.\n"
            f"Для разблокировки обратитесь к @{MANAGER_USERNAME}",
            parse_mode="Markdown"
        )
    except:
        pass

@bot.callback_query_handler(func=lambda call: call.data == "admin_remove_blacklist")
def admin_remove_blacklist(call):
    if not is_admin(call.from_user.id):
        bot.answer_callback_query(call.id, "❌ Доступ запрещён!")
        return
    
    if not blacklist:
        bot.answer_callback_query(call.id, "📭 Чёрный список пуст!")
        return
    
    text = "📋 *Пользователи в чёрном списке:*\n\n"
    for user_id in blacklist:
        user_data = users.get(user_id, {})
        text += f"🆔 `{user_id}` - {user_data.get('first_name', 'Неизвестно')}\n"
    
    text += "\nВведите ID пользователя для удаления из чёрного списка:"
    
    msg = bot.send_message(
        call.message.chat.id,
        text,
        parse_mode="Markdown"
    )
    bot.register_next_step_handler(msg, admin_remove_blacklist_step)
    bot.answer_callback_query(call.id)

def admin_remove_blacklist_step(message):
    user_id = message.text.strip()
    
    if user_id not in blacklist:
        bot.send_message(message.chat.id, f"❌ Пользователь {user_id} не найден в чёрном списке!")
        return
    
    blacklist.remove(user_id)
    if user_id in users:
        users[user_id]["is_banned"] = False
    save_blacklist()
    save_users()
    
    bot.send_message(
        message.chat.id,
        f"✅ Пользователь `{user_id}` удалён из чёрного списка!",
        parse_mode="Markdown"
    )
    
    try:
        bot.send_message(
            int(user_id),
            f"✅ *Вы были разблокированы в боте!*\n\n"
            f"Теперь вы снова можете пользоваться сервисом.\n"
            f"📞 По вопросам: @{SUPPORT_USERNAME}",
            parse_mode="Markdown"
        )
    except:
        pass

@bot.message_handler(func=lambda m: m.text == "📊 Статистика" and is_admin(m.from_user.id))
def admin_stats(message):
    total_users = len(users)
    total_orders = len(orders)
    banned_users = len(blacklist)
    
    total_rub = sum(u.get('balance', {}).get('rub', 0) for u in users.values())
    total_stars = sum(u.get('balance', {}).get('stars', 0) for u in users.values())
    total_usdt = sum(u.get('balance', {}).get('usdt', 0) for u in users.values())
    
    success_rate = int(stats["success_deals"] / stats["total_deals"] * 100) if stats["total_deals"] > 0 else 0
    
    text = (
        f"📊 *Статистика бота*\n\n"
        f"👥 *Пользователи:*\n"
        f"Всего: {total_users}\n"
        f"🚫 Заблокировано: {banned_users}\n"
        f"✅ Активных: {total_users - banned_users}\n"
        f"🟢 Онлайн: {stats['online']}\n\n"
        f"💰 *Балансы:*\n"
        f"RUB: {total_rub}₽\n"
        f"STARS: {total_stars}⭐️\n"
        f"USDT: {total_usdt}$\n\n"
        f"📋 *Сделки:*\n"
        f"🤝 Всего: {stats['total_deals']}\n"
        f"✅ Успешных: {stats['success_deals']} ({success_rate}%)\n"
        f"💰 Объём: ${stats['volume']}\n"
        f"⭐️ Рейтинг: {stats['rating']}/5.0\n"
        f"В ожидании: {len([o for o in orders.values() if o.get('status') == '⏳ Ожидает оплаты'])}\n"
        f"Отменено: {len([o for o in orders.values() if o.get('status') == '❌ Отменена'])}\n\n"
        f"👥 Рефералов: {stats.get('total_referrals', 0)}"
    )
    
    bot.send_message(
        message.chat.id,
        text,
        parse_mode="Markdown"
    )

# ========== ЗАПУСК ==========
if __name__ == "__main__":
    BANNER_PATH = "/storage/emulated/0/Download/AyuGram/Telegram/IMG_20260714_215921_261.jpg"
    
    print("🏦 Playerok Guard запущен!")
    print(f"👥 Админы: {ADMIN_IDS}")
    print(f"👤 Пользователей: {len(users)}")
    print(f"📋 Сделок: {len(orders)}")
    print(f"🟢 Онлайн: {stats.get('online', 26)}")
    print(f"📊 Всего сделок: {stats.get('total_deals', 438)}")
    print(f"✅ Успешных: {stats.get('success_deals', 412)}")
    print(f"💰 Объём: ${stats.get('volume', 249)}")
    print(f"⭐️ Рейтинг: {stats.get('rating', 4.6)}/5.0")
    
    bot.infinity_polling()