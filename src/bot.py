import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import telebot


BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


def _try_register(bot: telebot.TeleBot, module_name: str, func_names: tuple[str, ...]) -> None:
    """Daftarkan handler modul tim secara aman jika tersedia."""
    try:
        module = __import__(module_name, fromlist=list(func_names))
    except ModuleNotFoundError:
        print(f"[SKIP] Modul {module_name}.py belum tersedia.")
        return
    except Exception as exc:
        print(f"[WARN] Gagal mengimpor {module_name}: {exc}")
        return

    for func_name in func_names:
        register_fn = getattr(module, func_name, None)
        if callable(register_fn):
            register_fn(bot)
            print(f"[OK] Handler {module_name}.{func_name} terdaftar.")
            return

    print(f"[SKIP] Tidak ada fungsi register yang cocok di {module_name}.py.")


def register_fallback_handlers(bot: telebot.TeleBot) -> None:
    """Fallback darurat jika cs.py gagal dimuat."""
    @bot.message_handler(commands=["start", "help"])
    def handle_start_help(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Layanan informasi Homestay MHP (mode darurat).\n"
            "Perintah: /start, /help, /info, /promo\n"
            "Pengelola: Ibu Juni SUR (WA: 0812-2714-4111).",
        )

    @bot.message_handler(commands=["info"])
    def handle_info(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Homestay MHP (sewa 1 rumah penuh, 2 lantai, mulai Mei 2024)\n"
            "- Fasilitas: 3 kamar tidur AC, 2 kamar mandi, carport 1 mobil, "
            "mini kitchen, mesin cuci, treadmill, kebun, kolam ikan, gazebo\n"
            "- Tarif: Harian Rp800.000 | Peak season Rp1.000.000 | "
            "Mingguan Rp3.500.000 | Bulanan Rp6.000.000\n"
            "- Check-in/check-out: tidak ada jam tetap (konfirmasi pengelola)\n"
            "- Pengelola: Ibu Juni SUR (WA: 0812-2714-4111)",
        )

    @bot.message_handler(commands=["promo"])
    def handle_promo(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Tarif Homestay MHP: Harian Rp800.000, Peak season Rp1.000.000, "
            "Mingguan Rp3.500.000, Bulanan Rp6.000.000 (sistem deposit/DP). "
            "Hubungi Ibu Juni SUR (WA: 0812-2714-4111).",
        )


def create_bot() -> telebot.TeleBot:
    env_path = BASE_DIR.parent / ".env"
    load_dotenv(dotenv_path=env_path)

    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN belum diatur di .env (jangan di-hardcode di kode).")

    bot = telebot.TeleBot(token, parse_mode=None)

    try:
        from cs import register_cs_handlers  # type: ignore

        register_cs_handlers(bot)
        print("[OK] Handler cs.register_cs_handlers terdaftar.")
    except Exception as exc:
        print(f"[WARN] Memakai fallback CS karena cs.py belum siap: {exc}")
        register_fallback_handlers(bot)

    _try_register(bot, "stok", ("register_stok_handlers", "register_handlers"))
    _try_register(bot, "admin", ("register_admin_handlers", "register_handlers"))
    return bot


def main() -> None:
    bot = create_bot()
    print("Bot Homestay MHP berjalan... Tekan Ctrl+C untuk berhenti.")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)


if __name__ == "__main__":
    main()