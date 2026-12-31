import telebot


def register_cs_handlers(bot: telebot.TeleBot) -> None:
    @bot.message_handler(commands=["start"])
    def handle_start(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Selamat datang di layanan informasi Homestay MHP.\n"
            "Kami menyediakan informasi profil, fasilitas, tarif, lokasi, dan kontak pengelola.\n"
            "Ketik /help untuk melihat daftar perintah.",
        )

    @bot.message_handler(commands=["help"])
    def handle_help(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Daftar perintah Homestay MHP:\n"
            "/start - Menu awal & sambutan\n"
            "/help - Daftar perintah\n"
            "/info - Profil, fasilitas, lokasi, kontak & tarif\n"
            "/promo - Paket sewa & info deposit",
        )

    @bot.message_handler(commands=["info"])
    def handle_info(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Homestay MHP (rumah/vila 2 lantai, disewakan satu rumah penuh)\n"
            "- Mulai beroperasi: Mei 2024\n"
            "- Fasilitas rumah: carport 1 mobil, teras luas, ruang keluarga, mini kitchen, "
            "mesin cuci, 3 kamar tidur ber-AC, 2 kamar mandi/toilet, balkon luas/tempat jemuran\n"
            "- Fasilitas tambahan: treadmill, kebun tanaman buah, kolam ikan, gazebo\n"
            "- Check-in/check-out: fleksibel sesuai kesepakatan pengelola\n"
            "- Tarif: Harian Rp800.000 | Mingguan Rp3.500.000 | Bulanan Rp6.000.000\n"
            "- Alamat: Perum Banjar Permai Jl. Gemilang C-VII, Godangan, Banjarnegoro, "
            "Kec. Mertoyudan, Kab. Magelang, Jawa Tengah 56172\n"
            "- Google Maps: https://maps.app.goo.gl/Fd8gMSa6cLV6GFdu6\n"
            "- Pengelola: Ibu Juni SUR (WhatsApp: 0812-2714-4111)\n"
            "- Catatan: Kapasitas maksimal tamu silakan konfirmasi langsung ke pengelola.",
        )

    @bot.message_handler(commands=["promo"])
    def handle_promo(message: telebot.types.Message) -> None:
        bot.reply_to(
            message,
            "Paket sewa Homestay MHP:\n"
            "- Harian: Rp800.000/hari\n"
            "- Mingguan: Rp3.500.000/minggu\n"
            "- Bulanan: Rp6.000.000/bulan\n"
            "Pembayaran memakai deposit sebagai tanda jadi/komitmen. "
            "Konfirmasi pemesanan & detail deposit hubungi Ibu Juni SUR (WA: 0812-2714-4111).",
        )
        