import telebot


def register_cs_handlers(bot: telebot.TeleBot) -> None:
    @bot.message_handler(commands=["start"])
    def handle_start(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Halo! Selamat datang di LayananUMKM_MHP_bot.\n"
            "Ketik /help untuk melihat daftar perintah.",
        )

    @bot.message_handler(commands=["help"])
    def handle_help(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Daftar perintah:\n"
            "/start - Sambutan awal\n"
            "/help - Daftar perintah\n"
            "/info - Fasilitas & tarif Homestay MHP\n"
            "/promo - Paket sewa & info deposit",
        )

    @bot.message_handler(commands=["info"])
    def handle_info(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Homestay MHP (penyewaan satu rumah keseluruhan):\n"
            "- 3 kamar tidur ber-AC\n"
            "- 2 kamar mandi\n"
            "- Carport untuk 1 mobil\n"
            "- Dapur mini & perlengkapan memasak\n"
            "- Mesin cuci, treadmill, balkon, teras, gazebo\n"
            "- Tarif: Harian Rp800.000 | Mingguan Rp3.500.000 | Bulanan Rp6.000.000\n"
            "Catatan: Alamat/Google Maps, kapasitas tamu, kontak WA, dan nominal deposit belum dikonfirmasi.",
        )

    @bot.message_handler(commands=["promo"])
    def handle_promo(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Paket sewa Homestay MHP:\n"
            "- Harian: Rp800.000/hari\n"
            "- Mingguan: Rp3.500.000/minggu\n"
            "- Bulanan: Rp6.000.000/bulan\n"
            "Pemesanan memakai deposit sebagai komitmen (ketentuan menyusul).",
        )
