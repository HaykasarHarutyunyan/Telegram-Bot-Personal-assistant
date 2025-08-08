import config
import telebot
import threading
from telebot import types
import os
import tempfile
from PIL import ImageGrab
from deep_translator import GoogleTranslator

bot = telebot.TeleBot(config.bot_token)
#bot = telebot.TeleBot('Your bot token')

def send_message_to_chat(chat_id, text):
    bot.send_message(chat_id, text)

def send_message_async(chat_id, message_text):
    threading.Thread(target=send_message_to_chat, args=(chat_id, message_text)).start()

@bot.message_handler(commands=['start'])
def send_welcome(message):
        
        chat_id = message.chat.id
        bot.send_message(chat_id, 'Welcome!')

        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn1 = types.KeyboardButton('📤 Translate')
        btn2 = types.KeyboardButton('📸 Screenshot')
        markup.add(btn1, btn2)
        bot.send_message(chat_id, 'Choose a command', reply_markup=markup)


def Translate_text(message):
    bot.send_message(message.chat.id, 'Please send the text you want to translate:')

    def save_text(msg):
        t_text = msg.text
        markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
        markup.add('English', 'Russian', 'French')
        bot.send_message(msg.chat.id, 'Select language to translate to:', reply_markup=markup)

        def save_lang(lang_msg):
            lang = lang_msg.text.lower()
            if lang == 'russian':
                l = 'ru'
            elif lang == 'french':
                l = 'fr'
            elif lang == 'english':
                l = 'en'
            else:
                bot.send_message(lang_msg.chat.id, 'Invalid language selected. Please try again.')
                return
            # synchronous translation call
            translated = GoogleTranslator(source='auto', target=l).translate(t_text)
            bot.send_message(lang_msg.chat.id, f'Translation:\n{translated}')

        bot.register_next_step_handler(msg, save_lang)

    bot.register_next_step_handler(message, save_text)



def Screen(message):
    path = os.path.join(tempfile.gettempdir(), 'screenshot.png')
    screenshot = ImageGrab.grab()
    screenshot.save(path, 'PNG')

    with open(path, 'rb') as photo:
        bot.send_photo(message.chat.id, photo)

@bot.message_handler(content_types=['text'])
def func(message):
    if message.text == '📤 Translate':
        Translate_text(message)

    elif message.text == '📸 Screenshot':
        Screen(message)

bot.polling(non_stop=True)
