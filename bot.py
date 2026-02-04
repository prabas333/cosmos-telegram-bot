import json
import requests
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from telegram.error import TelegramError

BOT_TOKEN = "8377886377:AAG-g0A7wnDtXtsnMujgFp83eGCfPhW7HSU"

ADMIN_IDS = [7738664137, 5155572600]

VERIFY_CHANNELS = [
    "@CosmosXinfomain",
    "@CosmosXinfoBackup",
    "@CosmosXinfoGroup"
]

GROUP_LINK = "https://t.me/CosmosXinfoGroup"
OWNER_TAG = "@cosmos_contact_bot"

API_URL = "https://phonenumber-cosmos.desenkamailha.workers.dev/"
API_KEY = "COSMOS_API_2025"

HELP_TEXT = "/num <mobile_number>\n/owner"
FAIL_TEXT = "Don't be Smart 🤓\nMUST JOIN ALL CHANNEL"

def join_buttons():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Join @CosmosXinfomain", url="https://t.me/CosmosXinfomain")],
        [InlineKeyboardButton("Join @CosmosXinfoBackup", url="https://t.me/CosmosXinfoBackup")],
        [InlineKeyboardButton("Join Group", url=GROUP_LINK)],
        [InlineKeyboardButton("✅ I have joined all channels", callback_data="recheck")]
    ])

def action_buttons(bot_username: str):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Use me here", url=GROUP_LINK),
            InlineKeyboardButton(
                "Add me in your group",
                url=f"https://t.me/{bot_username}?startgroup=true"
            )
        ]
    ])

async def is_verified(bot, user_id: int) -> bool:
    for ch in VERIFY_CHANNELS:
        try:
            member = await bot.get_chat_member(ch, user_id)
            if member.status not in ["member", "administrator", "creator"]:
                return False
        except TelegramError:
            return False
    return True

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT)

async def owner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Owner: {OWNER_TAG}")

async def num(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    bot = context.bot

    if not await is_verified(bot, user.id):
        await update.message.reply_text(
            FAIL_TEXT,
            reply_markup=join_buttons()
        )
        return

    if not context.args:
        await update.message.reply_text(HELP_TEXT)
        return

    term = context.args[0]
    searching = await update.message.reply_text("Searching...")

    try:
        r = requests.get(
            API_URL,
            params={"key": API_KEY, "term": term},
            timeout=15
        )
        data = r.json()
    except Exception:
        data = {
            "success": False,
            "message": "API error",
            "developer": OWNER_TAG
        }

    text = f"```json\n{json.dumps(data, indent=2)}\n```"
    me = await bot.get_me()

    await searching.delete()
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=action_buttons(me.username),
        reply_to_message_id=update.message.message_id
    )

async def recheck_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user
    bot = context.bot

    if await is_verified(bot, user.id):
        await query.message.edit_text(
            "✅ Successfully verified! Now you can use all bot features."
        )
    else:
        await query.answer("You still haven't joined all channels", show_alert=True)

async def admin_report(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat

    report = (
        "🚨 USER REPORT\n\n"
        f"Name: {user.full_name}\n"
        f"User ID: {user.id}\n"
        f"Username: @{user.username}\n"
        f"Chat Name: {chat.title}\n"
        f"Chat ID: {chat.id}"
    )

    for admin in ADMIN_IDS:
        try:
            await context.bot.send_message(admin, report)
        except:
            pass

    await update.message.reply_text("Report sent ✅")

async def fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT)

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("num", num))
app.add_handler(CommandHandler("owner", owner))
app.add_handler(CommandHandler("admin", admin_report))
app.add_handler(CallbackQueryHandler(recheck_callback, pattern="recheck"))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback))

app.run_polling()
