import os
from database_json import simpan_cek_ketersediaan
from telebot import types

ADMIN_ID = os.getenv("ADMIN_ID")


def register_stok_handlers(bot):
  # Saat user memilih Menu 7 atau ketik /cek
  @bot.message_handler(
      func=lambda msg: msg.text in ["7", "/cek", "7. Cek Ketersediaan"]
  )
  def mulai_cek_ketersediaan(message):
    pesan = (
        "🗓 *Cek Ketersediaan Kamar*\n\n"
        "Silakan masukkan *tanggal mulai (check-in)* Anda.\n"
        "Contoh: `25-12-2026`"
    )
    msg = bot.send_message(message.chat.id, pesan, parse_mode="Markdown")
    bot.register_next_step_handler(msg, proses_tgl_mulai)

  def proses_tgl_mulai(message):
    tgl_mulai = message.text.strip()
    msg = bot.send_message(
        message.chat.id,
        f"Check-in: *{tgl_mulai}*\n\nSekarang masukkan *tanggal selesai"
        " (check-out)*.\nContoh: `27-12-2026`",
        parse_mode="Markdown",
    )
    bot.register_next_step_handler(msg, proses_tgl_selesai, tgl_mulai)

  def proses_tgl_selesai(message, tgl_mulai):
    tgl_selesai = message.text.strip()
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.first_name

    # Simpan ke JSON
    simpan_cek_ketersediaan(user_id, username, tgl_mulai, tgl_selesai)

    # Kirim notifikasi ke Admin
    if ADMIN_ID:
      notif_admin = (
          "🔔 *Permintaan Cek Ketersediaan Baru*\n"
          f"• Pelanggan: @{username} (ID: `{user_id}`)\n"
          f"• Check-in: {tgl_mulai}\n"
          f"• Check-out: {tgl_selesai}"
      )
      try:
        bot.send_message(int(ADMIN_ID), notif_admin, parse_mode="Markdown")
      except Exception as e:
        print(f"Gagal kirim notif ke admin: {e}")

    # Kirim konfirmasi ke Pelanggan
    konfirmasi = (
        "✅ Permintaan pengecekan ketersediaan Anda telah diterima dan"
        " diteruskan ke pengelola.\n"
        f"• Check-in: *{tgl_mulai}*\n"
        f"• Check-out: *{tgl_selesai}*\n\n"
        "Mohon tunggu konfirmasi dari pengelola Homestay MHP."
    )
    bot.send_message(message.chat.id, konfirmasi, parse_mode="Markdown")

    # Tanya kembali ke menu utama
    markup = types.ReplyKeyboardMarkup(
        resize_keyboard=True, one_time_keyboard=True
    )
    markup.add("Ya", "Tidak")
    msg_lanjut = bot.send_message(
        message.chat.id,
        "Apakah Anda ingin kembali ke menu utama?",
        reply_markup=markup,
    )
    bot.register_next_step_handler(msg_lanjut, konfirmasi_kembali)

  def konfirmasi_kembali(message):
    pilihan = message.text.strip().lower()
    if pilihan == "ya":
      bot.send_message(
          message.chat.id,
          "Silakan ketik /start untuk membuka Menu Utama.",
          reply_markup=types.ReplyKeyboardRemove(),
      )
    else:
      bot.send_message(
          message.chat.id,
          "Terima kasih telah menghubungi Homestay MHP! Sampai jumpa kembali.",
          reply_markup=types.ReplyKeyboardRemove(),
      )
