import telebot, requests

TELEGRAM_TOKEN = "8912222396:AAE6-d8UEyxrgZyCZQUqDqgDPKUTW3YeQfU"
GROQ_TOKEN = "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"

bot = telebot.TeleBot(TELEGRAM_TOKEN)

@bot.message_handler(commands=['start'])
def start_message(message):
    bot.reply_to(message, "Саламалейкум! Veskick ботына қош келдің! 🤖🔥\n\nКомандалар:\n/video - Видеолар\n/books - Кітаптар\n/donate - Донат\n/img [сипаттама] - Сурет салу")

@bot.message_handler(commands=['video'])
def video_message(message):
    text = """🎥 Сен үшін арнайы таңдалған алтын контенттер:

🎙️ Нұрсұлтан ұстаз (Шаршап жүрсеңіз):
👉 https://youtu.be/VN8bvuPGh8Q?si=ZwDFasWXQCFnwvCo

🔥 Саған күш беретін ерекше мотивация:
👉 https://youtu.be/BWoFf0kFuY4?si=1Hu9G2rE0osjapHl"""
    bot.reply_to(message, text)

@bot.message_handler(commands=['books'])
def books_message(message):
    text = """📚 Қаржылық сауаттылықты арттыратын үздік аудиокітаптар:

1️⃣ «Бай әке, кедей әке» — Роберт Кийосаки
👉 https://www.youtube.com/results?search_query=бай+әке+кедей+әке+аудиокітап

2️⃣ «Вавилондағы ең бай адам» — Джордж Клейсон
👉 https://www.youtube.com/results?search_query=вавилондағы+ең+бай+адам+аудиокітап

3️⃣ «Ақша немесе сәттілік заңдылықтары» — Бодо Шефер
👉 https://www.youtube.com/results?search_query=бодо+шефер+аудиокітап"""
    bot.reply_to(message, text)
@bot.message_handler(commands=['donate'])
def donate_message(message):
    bot.reply_to(message, "💳 Карта (Kaspi): [4400430375614747]")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    text = message.text.strip()

    # 1. СУРЕТ САЛУ БӨЛІМІ
    if text.startswith('/img'):
        kz_prompt = text.replace('/img', '').strip()
        if not kz_prompt:
            bot.reply_to(message, "Сурет сипаттамасын жаз. Мысалы: /img машина")
            return

        bot.reply_to(message, "Суретті салып жатырмын... 🎨")

        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {GROQ_TOKEN}", "Content-Type": "application/json"}

            # Қазақша сипаттаманы ағылшыншаға аудару
            trans_payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "Translate to English for image generation. Return ONLY the English words, no extra text."},
                    {"role": "user", "content": kz_prompt}
                ]
            }
            res = requests.post(url, json=trans_payload, headers=headers).json()
            en_prompt = res["choices"][0]["message"]["content"].strip() if "choices" in res else kz_prompt

            # Суретті жасап, Telegram-ға жіберу
            image_url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(en_prompt)}?width=1024&height=1024&nologo=true"
            bot.send_photo(message.chat.id, image_url, caption=f"Дайын: {kz_prompt}")
        except Exception as e:
            bot.reply_to(message, "Сурет салу кезінде қате кетті. Қайта көріңіз.")

    # 2. МӘТІНДІК ЖАУАП БӨЛІМІ (Қазақша сөйлесу)
    else:
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {GROQ_TOKEN}", "Content-Type": "application/json"}
            payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {
                        "role": "system",
                        "content": "Сен Ахидің (Akhi) жеке ЖИ көмекшісісің. Тек қазақ тілінде жауап бер. Ешқашан Meta немесе Llama туралы айтпа. Сені Ахи жасады. Сұрақтарға нақты, қысқа әрі түсінікті жауап бер."
                    },
                    {"role": "user", "content": text}
                ]
            }
            res = requests.post(url, json=payload, headers=headers).json()
            reply = res["choices"][0]["message"]["content"] if "choices" in res else "Түсінбедім, қайта жазып көріңізші."
            bot.reply_to(message, reply)
        except Exception as e:
            bot.reply_to(message, "Жауап беру кезінде қате шықты.")
            import random

# Пайдаланушылардың ойлаған сандарын сақтауға арналған сөздік
secret_numbers = {}

@bot.message_handler(commands=['igra', 'game'])
def game_menu(message):
    markup = telebot.types.InlineKeyboardMarkup()
    btn1 = telebot.types.InlineKeyboardButton("🧠 Қазақша Квиз", callback_data="play_quiz")
    btn2 = telebot.types.InlineKeyboardButton("🔢 Сан табу ойыны", callback_data="play_guess")
    markup.add(btn1, btn2)
    
    bot.send_message(
        message.chat.id, 
        "🎮 **Нақты ойын мәзіріне қош келдің!**\nТөмендегі ойындардың бірін басып ойна:", 
        parse_mode="Markdown", 
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data in ["play_quiz", "quiz_correct", "quiz_wrong", "play_guess"])
def callback_handler(call):
    chat_id = call.message.chat.id
    
    if call.data == "play_quiz":
        markup = telebot.types.InlineKeyboardMarkup()
        btn_true = telebot.types.InlineKeyboardButton("Астана", callback_data="quiz_wrong")
        btn_false = telebot.types.InlineKeyboardButton("Түркістан", callback_data="quiz_correct")
        markup.add(btn_true, btn_false)
        
        bot.send_message(chat_id, "❓ Квиз сұрағы: Қазақстанның көне тарихи шаһарларының бірі қай қала?", parse_mode="Markdown", reply_markup=markup)
        
    elif call.data == "quiz_correct":
        bot.answer_callback_query(call.id, "Дұрыс! 👏")
        bot.send_message(chat_id, "🎉 Жарайсың! Дұрыс таптың, бұл — көне Түркістан!")
        
    elif call.data == "quiz_wrong":
        bot.answer_callback_query(call.id, "Қате! ❌")
        bot.send_message(chat_id, "❌ Қате, бұл жолы дұрыс емес.")
        
    elif call.data == "play_guess":
        secret_numbers[chat_id] = random.randint(1, 100)
        bot.send_message(chat_id, "🔢 Мен 1 мен 100 арасында бір сан ойладым. Соны табуға тырысып көр!\nМаған кез келген санды чатқа жазып жібер.")

@bot.message_handler(func=lambda message: message.chat.id in secret_numbers)
def check_guess_number(message):
    chat_id = message.chat.id
    try:
        user_num = int(message.text)
        target = secret_numbers[chat_id]
        
        if user_num < target:
            bot.send_message(chat_id, "📈 Мен ойлаған сан үлкенірек!")
        elif user_num > target:
            bot.send_message(chat_id, "📉 Мен ойлаған сан кішірек!")
        else:
            bot.send_message(chat_id, f"🏆 Құттықтаймын! Дұрыс таптың, бұл шынымен де {target} еді!")
            del secret_numbers[chat_id] # Ойын аяқталды
    except ValueError:
        pass # Егер ойын кезінде басқа сөз жазса, қате бермеу үшін өткізіп жібереміз
if __name__ == '__main__':
    bot.infinity_polling()
