import os
import time
import telebot

from bot.parser import parse_questions

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN env variable is missing")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)


@bot.message_handler(commands=["start"])
def start_handler(message):
    bot.send_message(
        message.chat.id,
        "مرحباً بك في بوت نشر الاختبارات 📚\n\n"
        "أرسل ملف .txt يحتوي على الأسئلة، وسأحوّله إلى اختبارات في القناة.\n\n"
        "الأوامر:\n"
        "/upload — لبدء العملية\n"
        "/status — عرض القناة\n"
    )


@bot.message_handler(commands=["status"])
def status_handler(message):
    bot.send_message(message.chat.id, f"📌 القناة: {CHANNEL_ID}")


@bot.message_handler(commands=["upload"])
def upload_handler(message):
    bot.send_message(message.chat.id, "أرسل لي الآن ملف .txt")


@bot.message_handler(content_types=["document"])
def handle_document(message):
    doc = message.document

    if not doc.file_name.endswith(".txt"):
        bot.send_message(message.chat.id, "❌ الملف يجب أن يكون .txt")
        return

    if not CHANNEL_ID:
        bot.send_message(message.chat.id, "❌ لم يتم تعيين القناة.")
        return

    try:
        file_info = bot.get_file(doc.file_id)
        downloaded = bot.download_file(file_info.file_path)
        text = downloaded.decode("utf-8")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ خطأ في تنزيل الملف: {e}")
        return

    lessons = parse_questions(text)

    if not lessons:
        bot.send_message(message.chat.id, "⚠️ لم أجد أسئلة في الملف. تحقق من الصيغة.")
        return

    total = sum(len(l["questions"]) for l in lessons)

    bot.send_message(
        message.chat.id,
        f"📖 تم العثور على {len(lessons)} دروس • {total} سؤال.\n"
        f"سيبدأ النشر في القناة الآن...",
    )

    published = 0
    failed = 0

    for lesson in lessons:
        try:
            bot.send_message(CHANNEL_ID, f"📘 {lesson['lesson']}")
            time.sleep(2)
        except Exception:
            pass

        for q in lesson["questions"]:
            try:
                if q["type"] == "tf":
                    options = ["صح", "خطأ"]
                else:
                    options = q["options"]

                bot.send_poll(
                    chat_id=CHANNEL_ID,
                    question=q["q"],
                    options=options,
                    type="quiz",
                    correct_option_id=q["correct"],
                    is_anonymous=True,
                )

                published += 1
                time.sleep(3)

            except Exception as e:
                failed += 1
                print(f"[send error] {e}")

    bot.send_message(
        message.chat.id,
        f"✅ تم النشر: {published} سؤال\n"
        f"⚠️ فشل: {failed}\n"
    )


@bot.message_handler(func=lambda m: True)
def fallback(message):
    bot.send_message(message.chat.id, "استخدم /upload لرفع ملف .txt")
