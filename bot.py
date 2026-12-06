import telebot
from telebot import types
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

from database import (
    init_db,
    get_nominations,
    get_participants,
    has_voted,
    add_vote,
    get_results
)


bot = telebot.TeleBot(TOKEN)


# Главное меню
def main_menu(chat_id):
    markup = types.InlineKeyboardMarkup()

    button1 = types.InlineKeyboardButton(
        "Голосовать",
        callback_data="vote"
    )

    button2 = types.InlineKeyboardButton(
        "Участники",
        callback_data="participants"
    )

    button3 = types.InlineKeyboardButton(
        "О конкурсе",
        callback_data="about"
    )

    markup.add(button1)
    markup.add(button2)
    markup.add(button3)

    bot.send_message(
        chat_id,
        "Добро пожаловать на Номинацию Роблоксеров!\n\n"
        "Выбери, что хочешь сделать:",
        reply_markup=markup
    )


# Команда /start
@bot.message_handler(commands=["start"])
def start(message):
    main_menu(message.chat.id)


# Команда /help
@bot.message_handler(commands=["help"])
def help_command(message):
    bot.send_message(
        message.chat.id,
        "Команды бота:\n\n"
        "/start — открыть главное меню\n"
        "/help — помощь\n"
    )


# Показ номинаций для голосования
def show_nominations(chat_id):
    nominations = get_nominations()

    markup = types.InlineKeyboardMarkup()

    for nomination_id, nomination_name in nominations:
        button = types.InlineKeyboardButton(
            nomination_name,
            callback_data=f"nom_{nomination_id}"
        )

        markup.add(button)

    bot.send_message(
        chat_id,
        "Выбери номинацию:",
        reply_markup=markup
    )


# Показ участников выбранной номинации
def show_participants(chat_id, nomination_id):
    participants = get_participants(nomination_id)

    markup = types.InlineKeyboardMarkup()

    for participant_id, participant_name in participants:
        button = types.InlineKeyboardButton(
            participant_name,
            callback_data=f"choose_{nomination_id}_{participant_id}"
        )

        markup.add(button)

    bot.send_message(
        chat_id,
        "Выбери участника, за которого хочешь проголосовать:",
        reply_markup=markup
    )


# Обработка нажатий на кнопки
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):

    # Голосование
    if call.data == "vote":
        bot.answer_callback_query(call.id)
        show_nominations(call.message.chat.id)

    # Просмотр участников
    elif call.data == "participants":
        bot.answer_callback_query(call.id)

        nominations = get_nominations()
        markup = types.InlineKeyboardMarkup()

        for nomination_id, nomination_name in nominations:
            button = types.InlineKeyboardButton(
                nomination_name,
                callback_data=f"list_{nomination_id}"
            )

            markup.add(button)

        bot.send_message(
            call.message.chat.id,
            "Выбери номинацию, чтобы посмотреть её участников:",
            reply_markup=markup
        )

    # Информация о конкурсе
    elif call.data == "about":
        bot.answer_callback_query(call.id)

        bot.send_message(
            call.message.chat.id,
            "Номинация роблоксеров — конкурс, в котором "
            "пользователи выбирают лучших роблоксеров "
            "в разных номинациях.\n\n"
            "В каждой номинации можно проголосовать "
            "только один раз."
        )

    # Выбор номинации для голосования
    elif call.data.startswith("nom_"):
        bot.answer_callback_query(call.id)

        nomination_id = int(call.data.split("_")[1])
        user_id = call.from_user.id

        if has_voted(user_id, nomination_id):
            bot.send_message(
                call.message.chat.id,
                "Ты уже голосовал в этой номинации!"
            )
            return

        show_participants(
            call.message.chat.id,
            nomination_id
        )

    # Просмотр участников номинации
    elif call.data.startswith("list_"):
        bot.answer_callback_query(call.id)

        nomination_id = int(call.data.split("_")[1])
        participants = get_participants(nomination_id)

        text = "Участники этой номинации:\n\n"

        for participant_id, participant_name in participants:
            text += f"• {participant_name}\n"

        bot.send_message(
            call.message.chat.id,
            text
        )

    # Голос за выбранного участника
    elif call.data.startswith("choose_"):
        bot.answer_callback_query(call.id)

        data = call.data.split("_")

        nomination_id = int(data[1])
        participant_id = int(data[2])
        user_id = call.from_user.id

        if has_voted(user_id, nomination_id):
            bot.send_message(
                call.message.chat.id,
                "Ты уже голосовал в этой номинации!"
            )
            return

        if add_vote(user_id, nomination_id, participant_id):
            bot.send_message(
                call.message.chat.id,
                "Твой голос успешно засчитан! Спасибо за участие."
            )
        else:
            bot.send_message(
                call.message.chat.id,
                "Не удалось засчитать голос. "
                "Возможно, ты уже голосовал."
            )


# Команда /results — только для администратора
@bot.message_handler(commands=["results"])
def results(message):

    if message.from_user.id != ADMIN_ID:
        bot.send_message(
            message.chat.id,
            "У тебя нет доступа к результатам."
        )
        return

    results = get_results()

    text = "РЕЗУЛЬТАТЫ КОНКУРСА\n\n"

    current_nomination = ""

    for nomination, participant, votes in results:

        if nomination != current_nomination:
            current_nomination = nomination
            text += f"\n{nomination}\n"

        text += f"{participant} — {votes} голосов\n"

    bot.send_message(
        message.chat.id,
        text
    )


# Создание базы данных при запуске
init_db()


# Запуск бота
print("Бот запущен!")

bot.infinity_polling()