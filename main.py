from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    filters,
    ContextTypes,
    CallbackQueryHandler,
    CommandHandler,
)


async def send_main_menu(
    chat_id: int,
    context: ContextTypes.DEFAULT_TYPE,
    caption: str = "Salom! Quyidagi menyudan tanlang:",
) -> None:
    keyboard = [
        [InlineKeyboardButton("📱 Телефон номерни киритинг", callback_data="phone")],
        [InlineKeyboardButton("👤 Исмингизни киритинг", callback_data="name")],
        [InlineKeyboardButton("📋 Мои данные", callback_data="view_data")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    try:
        with open("Logo.jpg", "rb") as logo_file:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=logo_file,
                caption=caption,
                reply_markup=reply_markup,
            )
    except FileNotFoundError:
        await context.bot.send_message(
            chat_id=chat_id,
            text=caption,
            reply_markup=reply_markup,
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await send_main_menu(update.effective_chat.id, context)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_data = context.user_data
    if user_data.get("waiting_for_phone"):
        phone_number = update.message.text
        user_data["phone"] = phone_number
        user_data["waiting_for_phone"] = False
        await update.message.reply_text(
            f"✅ Telefon raqamingiz saqlandi: {phone_number}"
        )
    elif user_data.get("waiting_for_name"):
        name = update.message.text
        user_data["name"] = name
        user_data["waiting_for_name"] = False
        await update.message.reply_text(f"✅ Ismingiz saqlandi: {name}")
    else:
        await update.message.reply_text(
            "Iltimos, /start buyrug'ini bosing yoki menyudan tanlang."
        )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    user_data = context.user_data
    if query.data == "phone":
        user_data["waiting_for_phone"] = True
        await query.edit_message_text("📱 Iltimos, telefon raqamingizni kiriting:")
    elif query.data == "name":
        user_data["waiting_for_name"] = True
        await query.edit_message_text("👤 Iltimos, ismingizni kiriting:")
    elif query.data == "view_data":
        name = user_data.get("name", "Kiritilmagan")
        phone = user_data.get("phone", "Kiritilmagan")
        text = f"📋 Sizning ma'lumotlaringiz:\n\n👤 Ism: {name}\n📱 Telefon: {phone}"
        keyboard = [
            [InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_menu")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup)
    elif query.data == "back_to_menu":
        keyboard = [
            [
                InlineKeyboardButton(
                    "📱 Телефон номерни киритинг", callback_data="phone"
                )
            ],
            [InlineKeyboardButton("👤 Исмингизни кирitинг", callback_data="name")],
            [InlineKeyboardButton("📋 Мои данные", callback_data="view_data")],
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        try:
            with open("Logo.jpg", "rb") as logo_file:
                media = InputMediaPhoto(
                    logo_file, caption="Salom! Quyidagi menyudan tanlang:"
                )
                await query.edit_message_media(media=media, reply_markup=reply_markup)
        except FileNotFoundError:
            await query.edit_message_text(
                "Salom! Quyidagi menyudan tanlang:", reply_markup=reply_markup
            )


def main():
    # Замените 'YOUR_BOT_TOKEN' на токен вашего бота от BotFather
    application = (
        ApplicationBuilder()
        .token("8646458619:AAGQxv9eFINqV4YllZLS3MVdyQCtblW0uco")
        .build()
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    application.add_handler(CallbackQueryHandler(button_callback))

    application.run_polling()


if __name__ == "__main__":
    main()
