
import os

from telegram import (
    Update,
    WebAppInfo,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
)

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    PreCheckoutQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")

URL = "https://real313m-droid.github.io/Al-maydan/almaydan.html"

STAR_TIERS = [10, 25, 50, 100, 250, 500]

TEXT = (
    "الميدان 🧨\n\n"
    "اللعبة مجانية! كبوس «العب» وبتفتح فوراً هون، جوّا تلغرام، بلا تنزيل ولا تثبيت.\n\n"
    "أول مرة تلغرام بيسألك إذا بدك تفتحها: وافق.\n"
    "لتسكّرها، كبوس إشارة الإغلاق فوق.\n"
    "لترجع تلعب بأي وقت، ابعت /start.\n\n"
    "اللعبة بدها إنترنت. وإذا حبّيتها، فيك تدعمنا من زر «ادعمنا»."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kb = [
        [
            InlineKeyboardButton(
                "العب 🎮",
                web_app=WebAppInfo(url=URL)
            )
        ],
        [
            InlineKeyboardButton(
                "ادعمنا ⭐",
                callback_data="donate"
            )
        ],
    ]

    await update.message.reply_text(
        TEXT,
        reply_markup=InlineKeyboardMarkup(kb)
    )


async def donate_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    if q.data == "donate":
        kb = [
            [
                InlineKeyboardButton(
                    f"{a} ⭐",
                    callback_data=f"d_{a}"
                )
                for a in STAR_TIERS[:3]
            ],
            [
                InlineKeyboardButton(
                    f"{a} ⭐",
                    callback_data=f"d_{a}"
                )
                for a in STAR_TIERS[3:]
            ],
        ]

        await q.message.reply_text(
            "اختر مبلغ الدعم بالنجوم ⭐",
            reply_markup=InlineKeyboardMarkup(kb)
        )
        return

    amt = int(q.data.split("_")[1])

    if amt not in STAR_TIERS:
        return

    await q.message.reply_invoice(
        title="دعم الميدان ⭐",
        description="دعم تطوعي لتطوير اللعبة واستمراريتها.",
        payload=f"maydan_{amt}",
        currency="XTR",
        prices=[LabeledPrice("دعم", amt)],
    )


async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)


async def paid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    s = update.message.successful_payment.total_amount
    await update.message.reply_text(
        f"شكراً لدعمك! وصلتنا {s} ⭐"
    )


if not TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(
    CallbackQueryHandler(
        donate_cb,
        pattern=r"^(donate|d_\d+)$"
    )
)
app.add_handler(PreCheckoutQueryHandler(precheckout))
app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, paid))

app.run_polling()

