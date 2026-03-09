import asyncio
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

# LOAD ENV VARIABLES
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = os.getenv("CHANNEL")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

# PARSE MCQ QUESTIONS
def parse_questions(text):

    questions = text.strip().split("\n\n")
    parsed = []

    for q in questions:

        lines = q.split("\n")

        if len(lines) < 6:
            continue

        question = lines[0]

        options = [
            lines[1][3:].strip(),
            lines[2][3:].strip(),
            lines[3][3:].strip(),
            lines[4][3:].strip()
        ]

        answer_letter = lines[5][-1].upper()

        map_index = {
            "A": 0,
            "B": 1,
            "C": 2,
            "D": 3
        }

        correct = map_index.get(answer_letter, 0)

        parsed.append((question, options, correct))

    return parsed


# START COMMAND
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "PGCET Info Bot Started ✅\n\n"
        "Send MCQ questions with subject like:\n\n"
        "Subject: Computer Awareness"
    )


# HANDLE MCQ MESSAGE
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    # ADMIN CHECK
    if update.message.from_user.id != ADMIN_ID:
        return

    text = update.message.text

    # DETECT SUBJECT
    subject = "PGCET"

    lines = text.split("\n")

    if lines[0].lower().startswith("subject:"):
        subject = lines[0].split(":",1)[1].strip()
        text = "\n".join(lines[1:])   # remove subject line

    questions = parse_questions(text)

    if not questions:
        await update.message.reply_text("❌ Invalid MCQ format.")
        return

    # HEADER MESSAGE
    header = f"""📚 PGCET Practice Quiz

Subject: {subject}
Questions: {len(questions)}

Attempt the quiz below 👇
"""

    await context.bot.send_message(
        chat_id=CHANNEL,
        text=header
    )

    # SEND POLLS
    for i, q in enumerate(questions, start=1):

        question_text = f"Q{i}. {q[0]}"

        await context.bot.send_poll(
            chat_id=CHANNEL,
            question=question_text,
            options=q[1],
            type="quiz",
            correct_option_id=q[2],
            is_anonymous=True
        )

        await asyncio.sleep(10)


# CREATE BOT
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("Bot started...")

app.run_polling()