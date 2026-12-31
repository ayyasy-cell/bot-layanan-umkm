import os
import telebot
from dotenv import load_dotenv

from cs import register_cs_handlers


def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN belum diatur di .env")

    bot = telebot.TeleBot(token)
    register_cs_handlers(bot)
    print("Bot berjalan...")
    bot.infinity_polling(skip_pending=True)


if __name__ == "__main__":
    main()
    
