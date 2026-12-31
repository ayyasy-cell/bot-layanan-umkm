from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import telebot
from telebot import types


DATA_DIR = Path(__file__).resolve().parent
SUBMISSIONS_FILE = DATA_DIR / "submissions.json"

MENU_ITEMS = [
    ("1", "Profil Homestay"),
    ("2", "Informasi Fasilitas"),
    ("3", "Informasi Harga"),
    ("4", "Informasi Kamar & Kapasitas"),
    ("5", "Cek Ketersediaan"),
    ("6", "Informasi Lokasi"),
    ("7", "Hubungi Pengelola"),
    ("8", "Permintaan Pemesanan"),
    ("9", "Komplain"),
    ("10", "Rating Kepuasan"),
]

# State percakapan per chat_id:
# {"step": "cek_tanggal" | "booking" | "komplain" | "rating_nilai" | "rating_ulasan", "draft": {...}}
USER_STATES: dict[int, dict[str, Any]] = {}


def _load_submissions() -> dict[str, list[dict[str, Any]]]:
    default_data = {
        "availability_checks": [],
        "bookings": [],
        "complaints": [],
        "ratings": [],
    }
    if not SUBMISSIONS_FILE.exists():
        return default_data
    try:
        raw = json.loads(SUBMISSIONS_FILE.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return default_data
        for key in default_data:
            if not isinstance(raw.get(key), list):
                raw[key] = []
        return raw
    except Exception:
        return default_data


def _save_submissions(data: dict[str, list[dict[str, Any]]]) -> None:
    tmp_file = SUBMISSIONS_FILE.with_suffix(".json.tmp")
    tmp_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_file, SUBMISSIONS_FILE)


def _main_menu_markup() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    buttons = [types.KeyboardButton(f"{num}. {label}") for num, label in MENU_ITEMS]
    markup.add(*buttons)
    markup.add(types.KeyboardButton("Kembali ke Menu Utama"), types.KeyboardButton("Selesai"))
    return markup


def _rating_markup() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=5)
    markup.add(
        types.KeyboardButton("⭐ 1"),
        types.KeyboardButton("⭐ 2"),
        types.KeyboardButton("⭐ 3"),
        types.KeyboardButton("⭐ 4"),
        types.KeyboardButton("⭐ 5"),
    )
    markup.add(types.KeyboardButton("Kembali ke Menu Utama"))
    return markup


def _back_markup() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("Kembali ke Menu Utama"), types.KeyboardButton("Selesai"))
    return markup


def _text_profil() -> str:
    return (
        "1. Profil Homestay MHP\n"
        "Homestay MHP merupakan rumah/vila 2 lantai yang mulai beroperasi pada Mei 2024 "
        "dan disewakan secara keseluruhan (satu rumah penuh), bukan per kamar.\n"
        "Pilihan masa sewa: Harian, Mingguan, dan Bulanan.\n"
        "Check-in/check-out fleksibel sesuai kesepakatan dengan pengelola."
    )


def _text_fasilitas() -> str:
    return (
        "2. Informasi Fasilitas Homestay MHP\n"
        "Fasilitas rumah:\n"
        "- Carport untuk 1 mobil\n"
        "- Teras rumah yang luas\n"
        "- Ruang keluarga\n"
        "- Mini kitchen dengan peralatan lengkap\n"
        "- Mesin cuci\n"
        "- 3 kamar tidur ber-AC\n"
        "- 2 kamar mandi/toilet\n"
        "- Balkon luas (dapat juga untuk menjemur pakaian)\n"
        "Fasilitas tambahan & lingkungan:\n"
        "- Treadmill untuk olahraga\n"
        "- Halaman samping dengan kebun tanaman buah\n"
        "- Kolam ikan & gazebo\n"
        "- Suasana alami dengan ayam jantan"
    )


def _text_harga() -> str:
    return (
        "3. Informasi Harga Sewa Homestay MHP\n"
        "- Harian: Rp800.000 / hari\n"
        "- Mingguan: Rp3.500.000 / minggu\n"
        "- Bulanan: Rp6.000.000 / bulan\n"
        "Pembayaran memakai deposit sebagai tanda jadi/komitmen."
    )


def _text_kamar() -> str:
    return (
        "4. Informasi Kamar & Kapasitas\n"
        "- Jumlah kamar tidur: 3 kamar (semua ber-AC)\n"
        "- Jumlah kamar mandi/toilet: 2\n"
        "- Jumlah lantai: 2 lantai\n"
        "- Sistem sewa: satu rumah penuh (bukan per kamar)\n"
        "- Kapasitas maksimal tamu: silakan konfirmasi kepada pengelola (Ibu Juni SUR)."
    )


def _text_lokasi() -> str:
    return (
        "6. Informasi Lokasi Homestay MHP\n"
        "Alamat: Perum Banjar Permai Jl. Gemilang C-VII, Godangan, Banjarnegoro, "
        "Kec. Mertoyudan, Kabupaten Magelang, Jawa Tengah 56172, Indonesia\n"
        "Google Maps: https://maps.app.goo.gl/Fd8gMSa6cLV6GFdu6"
    )


def _text_kontak() -> str:
    return (
        "7. Hubungi Pengelola Homestay MHP\n"
        "Nama Pengelola: Ibu Juni SUR\n"
        "WhatsApp: 0812-2714-4111\n"
        "Catatan: Konfirmasi jadwal, kapasitas tamu, dan detail deposit mengikuti pengelola."
    )


def _menu_text(header: str = "Selamat datang di layanan informasi Homestay MHP.") -> str:
    lines = [
        header,
        "Silakan pilih fitur yang ingin digunakan (ketik nomor 1-10 atau tombol menu):",
    ]
    for num, label in MENU_ITEMS:
        lines.append(f"{num}. {label}")
    return "\n".join(lines)


def _send_menu(bot: telebot.TeleBot, chat_id: int, header: str = "") -> None:
    msg = _menu_text(header) if header else _menu_text()
    bot.send_message(chat_id, msg, reply_markup=_main_menu_markup())


def _handle_menu_choice(bot: telebot.TeleBot, chat_id: int, choice: str) -> bool:
    USER_STATES.pop(chat_id, None)

    if choice == "1":
        bot.send_message(chat_id, _text_profil(), reply_markup=_back_markup())
        return True
    if choice == "2":
        bot.send_message(chat_id, _text_fasilitas(), reply_markup=_back_markup())
        return True
    if choice == "3":
        bot.send_message(chat_id, _text_harga(), reply_markup=_back_markup())
        return True
    if choice == "4":
        bot.send_message(chat_id, _text_kamar(), reply_markup=_back_markup())
        return True
    if choice == "5":
        USER_STATES[chat_id] = {"step": "cek_tanggal", "draft": {}}
        bot.send_message(
            chat_id,
            "5. Cek Ketersediaan\n"
            "Silakan masukkan tanggal mulai dan tanggal selesai penyewaan "
            "(contoh: 5 Januari sampai 7 Januari).",
            reply_markup=_back_markup(),
        )
        return True
    if choice == "6":
        bot.send_message(
            chat_id,
            _text_lokasi(),
            reply_markup=_back_markup(),
            link_preview_options=types.LinkPreviewOptions(is_disabled=False),
        )
        return True
    if choice == "7":
        bot.send_message(chat_id, _text_kontak(), reply_markup=_back_markup())
        return True
    if choice == "8":
        USER_STATES[chat_id] = {"step": "booking", "draft": {}}
        bot.send_message(
            chat_id,
            "8. Permintaan Pemesanan\n"
            "Silakan kirimkan data pemesanan dalam satu pesan (atau baris terpisah):\n"
            "1. Nama pelanggan\n"
            "2. Nomor WhatsApp\n"
            "3. Tanggal mulai menginap\n"
            "4. Tanggal selesai menginap\n"
            "5. Jenis penyewaan (harian / mingguan / bulanan)",
            reply_markup=_back_markup(),
        )
        return True
    if choice == "9":
        USER_STATES[chat_id] = {"step": "komplain", "draft": {}}
        bot.send_message(
            chat_id,
            "9. Komplain\n"
            "Silakan tuliskan keluhan atau kendala terkait pelayanan maupun fasilitas Homestay MHP.",
            reply_markup=_back_markup(),
        )
        return True
    if choice == "10":
        USER_STATES[chat_id] = {"step": "rating_nilai", "draft": {}}
        bot.send_message(
            chat_id,
            "10. Rating Kepuasan\n"
            "Silakan pilih nilai 1 sampai 5 bintang:\n"
            "⭐ 1 = Sangat Kurang\n"
            "⭐⭐ 2 = Kurang\n"
            "⭐⭐⭐ 3 = Cukup\n"
            "⭐⭐⭐⭐ 4 = Baik\n"
            "⭐⭐⭐⭐⭐ 5 = Sangat Baik",
            reply_markup=_rating_markup(),
        )
        return True
    return False


def register_cs_handlers(bot: telebot.TeleBot) -> None:
    @bot.message_handler(commands=["start", "menu"])
    def handle_start(message: telebot.types.Message) -> None:
        USER_STATES.pop(message.chat.id, None)
        _send_menu(bot, message.chat.id)

    @bot.message_handler(commands=["help"])
    def handle_help(message: telebot.types.Message) -> None:
        USER_STATES.pop(message.chat.id, None)
        bot.reply_to(
            message,
            "Daftar perintah & fitur Homestay MHP:\n"
            "/start atau /menu - Tampilkan 10 menu utama\n"
            "/help - Bantuan penggunaan bot\n"
            "/info - Profil, fasilitas, tarif, lokasi & kontak\n"
            "/promo - Paket sewa & info deposit\n"
            "Bisa juga ketik angka 1-10 atau pertanyaan bahasa sehari-hari.",
            reply_markup=_main_menu_markup(),
        )

    @bot.message_handler(commands=["info"])
    def handle_info(message: telebot.types.Message) -> None:
        USER_STATES.pop(message.chat.id, None)
        info_text = "\n\n".join(
            [_text_profil(), _text_fasilitas(), _text_harga(), _text_kamar(), _text_lokasi(), _text_kontak()]
        )
        bot.reply_to(
            message,
            info_text,
            reply_markup=_main_menu_markup(),
            link_preview_options=types.LinkPreviewOptions(is_disabled=False),
        )

    @bot.message_handler(commands=["promo"])
    def handle_promo(message: telebot.types.Message) -> None:
        USER_STATES.pop(message.chat.id, None)
        bot.reply_to(
            message,
            f"{_text_harga()}\n"
            "Konfirmasi pemesanan & detail deposit hubungi Ibu Juni SUR (WA: 0812-2714-4111).",
            reply_markup=_main_menu_markup(),
        )

    @bot.message_handler(func=lambda m: bool(m.text) and not m.text.startswith("/"))
    def handle_text(message: telebot.types.Message) -> None:
        chat_id = message.chat.id
        text = message.text.strip()
        lower = text.lower()

        if lower in {"kembali ke menu utama", "menu", "menu utama"}:
            USER_STATES.pop(chat_id, None)
            _send_menu(bot, chat_id, "Kembali ke Menu Utama.")
            return

        if lower in {"selesai", "exit", "tutup"}:
            USER_STATES.pop(chat_id, None)
            bot.send_message(
                chat_id,
                "Terima kasih telah menghubungi layanan Homestay MHP. "
                "Ketik /start kapan saja jika ingin membuka menu lagi.",
                reply_markup=types.ReplyKeyboardRemove(),
            )
            return

        # Lanjutkan state percakapan multi-langkah (fitur 5, 8, 9, 10)
        state = USER_STATES.get(chat_id)
        if state:
            step = state["step"]
            now = datetime.now().isoformat(timespec="seconds")
            store = _load_submissions()

            if step == "cek_tanggal":
                store["availability_checks"].append(
                    {
                        "chat_id": chat_id,
                        "username": message.from_user.username if message.from_user else None,
                        "rentang_tanggal": text,
                        "status": "menunggu_konfirmasi",
                        "created_at": now,
                    }
                )
                _save_submissions(store)
                USER_STATES.pop(chat_id, None)
                bot.reply_to(
                    message,
                    f"Baik, permintaan pengecekan ketersediaan untuk ({text}) telah diterima.\n"
                    "Permintaan Anda akan diteruskan kepada pengelola (Ibu Juni SUR, WA: 0812-2714-4111) "
                    "untuk diperiksa. Silakan tunggu konfirmasi lebih lanjut.",
                    reply_markup=_main_menu_markup(),
                )
                return

            if step == "booking":
                store["bookings"].append(
                    {
                        "chat_id": chat_id,
                        "username": message.from_user.username if message.from_user else None,
                        "data_pemesanan": text,
                        "status": "menunggu_konfirmasi",
                        "created_at": now,
                    }
                )
                _save_submissions(store)
                USER_STATES.pop(chat_id, None)
                bot.reply_to(
                    message,
                    "Terima kasih telah mengajukan permintaan pemesanan Homestay MHP.\n"
                    "Data pemesanan Anda telah diterima dan akan diteruskan kepada pengelola.\n"
                    "Pemesanan belum dinyatakan berhasil sebelum mendapatkan konfirmasi & deposit.",
                    reply_markup=_main_menu_markup(),
                )
                return

            if step == "komplain":
                store["complaints"].append(
                    {
                        "chat_id": chat_id,
                        "username": message.from_user.username if message.from_user else None,
                        "pesan_komplain": text,
                        "status": "diterima",
                        "created_at": now,
                    }
                )
                _save_submissions(store)
                USER_STATES.pop(chat_id, None)
                bot.reply_to(
                    message,
                    "Terima kasih telah menyampaikan keluhan.\n"
                    "Komplain Anda telah diterima dan akan diteruskan kepada pengelola Homestay MHP.",
                    reply_markup=_main_menu_markup(),
                )
                return

            if step == "rating_nilai":
                match = re.search(r"\b([1-5])\b", text)
                if not match:
                    bot.reply_to(
                        message,
                        "Silakan pilih ⭐ 1 sampai ⭐ 5 (atau tekan 'Kembali ke Menu Utama').",
                        reply_markup=_rating_markup(),
                    )
                    return
                nilai = int(match.group(1))
                USER_STATES[chat_id] = {"step": "rating_ulasan", "draft": {"nilai": nilai}}
                bot.reply_to(
                    message,
                    f"Nilai {'⭐' * nilai} ({nilai}/5) dipilih. Silakan tulis ulasan/masukan singkat Anda "
                    "(atau ketik '-' jika tanpa ulasan).",
                    reply_markup=_back_markup(),
                )
                return

            if step == "rating_ulasan":
                nilai = int(state["draft"].get("nilai") or 0)
                ulasan = "" if text == "-" else text
                store["ratings"].append(
                    {
                        "chat_id": chat_id,
                        "username": message.from_user.username if message.from_user else None,
                        "nilai_rating": nilai,
                        "ulasan": ulasan,
                        "created_at": now,
                    }
                )
                _save_submissions(store)
                USER_STATES.pop(chat_id, None)
                stars = "⭐" * nilai if 1 <= nilai <= 5 else ""
                bot.reply_to(
                    message,
                    f"Terima kasih atas penilaian {stars} yang telah diberikan.\n"
                    "Masukan Anda sangat berarti untuk meningkatkan kualitas layanan Homestay MHP.",
                    reply_markup=_main_menu_markup(),
                )
                return

        # Cek pilihan nomor 1-10 atau label tombol menu (hanya saat tidak di tengah state rating_nilai)
        prefix = text.split(".", 1)[0].strip()
        if prefix in {num for num, _ in MENU_ITEMS}:
            _handle_menu_choice(bot, chat_id, prefix)
            return

        # Hybrid intent matching untuk bahasa sehari-hari
        if any(k in lower for k in ["pesan", "booking", "sewa", "dp", "deposit", "cara pesan"]):
            _handle_menu_choice(bot, chat_id, "8")
        elif any(k in lower for k in ["kosong", "tersedia", "availability", "jadwal", "tanggal"]):
            _handle_menu_choice(bot, chat_id, "5")
        elif any(k in lower for k in ["komplain", "keluhan", "rusak", "bocor", "masalah"]):
            _handle_menu_choice(bot, chat_id, "9")
        elif any(k in lower for k in ["rating", "ulasan", "review", "bintang", "nilai"]):
            _handle_menu_choice(bot, chat_id, "10")
        elif any(k in lower for k in ["harga", "tarif", "harian", "mingguan", "bulanan", "promo"]):
            bot.reply_to(message, _text_harga(), reply_markup=_main_menu_markup())
        elif any(k in lower for k in ["kamar", "kapasitas", "orang", "lantai", "mandi", "ac"]):
            bot.reply_to(message, _text_kamar(), reply_markup=_main_menu_markup())
        elif any(k in lower for k in ["fasilitas", "parkir", "carport", "dapur", "mesin cuci", "gazebo", "treadmill"]):
            bot.reply_to(message, _text_fasilitas(), reply_markup=_main_menu_markup())
        elif any(k in lower for k in ["lokasi", "alamat", "maps", "map", "dimana", "di mana"]):
            bot.reply_to(
                message,
                _text_lokasi(),
                reply_markup=_main_menu_markup(),
                link_preview_options=types.LinkPreviewOptions(is_disabled=False),
            )
        elif any(k in lower for k in ["kontak", "wa", "whatsapp", "pengelola", "pemilik", "ibu juni", "hubungi"]):
            bot.reply_to(message, _text_kontak(), reply_markup=_main_menu_markup())
        elif any(k in lower for k in ["profil", "tentang", "beroperasi", "check-in", "checkin", "check out"]):
            bot.reply_to(message, _text_profil(), reply_markup=_main_menu_markup())
        else:
            bot.reply_to(
                message,
                "Maaf, informasi tersebut belum tersedia atau belum dikenali.\n"
                "Silakan pilih menu 1-10 atau hubungi Ibu Juni SUR (WA: 0812-2714-4111).",
                reply_markup=_main_menu_markup(),
            )