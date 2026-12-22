import os
import time
import telebot
from bot.telegram_handler import bot


def main():
    print("Bot starting...")
    try:
        bot.remove_webhook()
    except Exception:
        pass
    time.sleep(1)

    while True:
        try:
            bot.polling(none_stop=True, timeout=60, long_polling_timeout=30)
        except Exception as e:
            print(f"Polling error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()
