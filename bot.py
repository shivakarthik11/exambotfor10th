from telegram import Update
from telegram.ext import ApplicationBuilder,CommandHandler,ContextTypes
from pypdf import PdfReader
import os
import subprocess
TOKEN="8472848852:AAE7mR2IFwdqAJ2yhsQfR9T3rG60g5jcR-w"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot is active and running!")

async def generate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Usage:\n/generate <subject>\nExample:\n/generate maths"
        )
        return

    subject = context.args[0].lower()
    if len(context.args)==1:
        if subject=="maths":
            await maths_engine(update)
        elif subject=="science":
            await science_engine(update) 
        else:
            await update.message.reply_text("invalid subject.")
        return 

    chapter = " ".join(context.args[1:])

    await update.message.reply_text(
        f"Subject: {subject}\nChapter: {chapter}"
    )
    if subject == "maths":
        await maths_engine(update, chapter)

    elif subject == "science":
        await science_engine(update, chapter)

    else:
        await update.message.reply_text("Invalid subject")

    

async def maths_engine(update: Update, chapter: str = None):

    files = os.listdir("maths")

    if chapter is None:
        await update.message.reply_text(
            f"Available chapters:\n{files}"
        )
        return

    found_file = None

    for file in files:
        if chapter.lower() in file.lower():
            found_file = file
            break

    if not found_file:
        await update.message.reply_text("Chapter not found in folder.")
        return

    file_path = os.path.join("maths", found_file)
    print("Reached after matching file")


    reader = PdfReader(file_path)

    chapter_text = ""

    for page in reader.pages:
        text = page.extract_text()
        if text:
            chapter_text += text

    await update.message.reply_text("Generating question paper...")

    questions = generate_questions_from_llama(chapter_text[:3000], "easy")

    await update.message.reply_text(questions)


        

async def science_engine(update: Update, chapter: str):
    await update.message.reply_text("Science engine placeholder")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("generate", generate))

    print("Bot is running...")
    app.run_polling()



def generate_questions_from_llama(chapter_text, difficulty):
    
    prompt = f"""
You are an exam question generator.

Based on the following chapter content, generate 10 {difficulty}-level math story problems.

Make sure:
- Questions are unique
- Do not repeat textbook questions directly
- Twist wording slightly
- Output only numbered questions
- Do NOT give answers
- Each time generate different questions.
- Avoid repeating patterns.


Chapter Content:
{chapter_text}
"""

    result = subprocess.run(
        ["ollama", "run", "llama3"],
        input=prompt,
        text=True,
        capture_output=True,
        encoding="utf-8"
    )

    return result.stdout
if __name__ == "__main__":
    main()
