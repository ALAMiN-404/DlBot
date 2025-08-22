import os
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from yt_dlp import YoutubeDL

# টেলিগ্রাম বট টোকেন (Railway environment variable থেকে নেবে)
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command to welcome user"""
    welcome_text = """
    🤖 **YouTube Download Bot**
    
    🎯 **How to use:**
    - Send me a YouTube video link
    - I'll download and send it to you
    
    📌 **Example:**
    `https://www.youtube.com/watch?v=example`
    
    ⚠️ **Note:**
    - Videos under 20MB work best
    - Support: @your_username
    """
    await update.message.reply_text(welcome_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming messages"""
    try:
        url = update.message.text.strip()
        chat_id = update.message.chat_id
        
        # Check if it's a YouTube URL
        if "youtube.com" in url or "youtu.be" in url:
            await download_youtube_video(update, context, url, chat_id)
        else:
            await update.message.reply_text("❌ Please send a valid YouTube URL\n\nExample: `https://www.youtube.com/watch?v=example`")
            
    except Exception as e:
        error_message = f"❌ Error: {str(e)}"
        await update.message.reply_text(error_message[:1000])
        print(f"Error: {e}")

async def download_youtube_video(update, context, url, chat_id):
    """Download and send YouTube video"""
    try:
        # Send initial message
        await update.message.reply_text("⬇️ Downloading your video... Please wait!")
        
        # YouTube download options
        ydl_opts = {
            'format': 'best[filesize<20M]',  # 20MB limit
            'outtmpl': 'downloads/video.%(ext)s',
            'quiet': True,
            'no_warnings': True,
        }
        
        # Download video
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
        
        # Check file size
        file_size = os.path.getsize(filename)
        if file_size > 50 * 1024 * 1024:  # 50MB limit
            await update.message.reply_text("❌ File is too large (max 50MB)")
            os.remove(filename)
            return
        
        # Send video
        await update.message.reply_text("✅ Download complete! Sending video...")
        await context.bot.send_video(
            chat_id=chat_id,
            video=open(filename, 'rb'),
            caption="📥 Here's your downloaded video!"
        )
        
        # Clean up
        os.remove(filename)
        await update.message.reply_text("🎉 Done! Send another link if you want.")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Download failed: {str(e)}")
        print(f"Download error: {e}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command"""
    help_text = """
    ℹ️ **Help Guide**
    
    **Commands:**
    /start - Start the bot
    /help - Show this help message
    
    **Features:**
    - Download YouTube videos
    - Auto file size optimization
    - Fast downloading
    
    **Limitations:**
    - Max 50MB file size
    - YouTube links only
    
    **Support:** @your_username
    """
    await update.message.reply_text(help_text)

def main():
    """Main function to run the bot"""
    try:
        # Create application
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        # Start bot
        print("✅ Bot is starting...")
        application.run_polling()
        
    except Exception as e:
        print(f"❌ Failed to start bot: {e}")

if __name__ == "__main__":
    # Create downloads directory
    os.makedirs("downloads", exist_ok=True)
    
    # Run bot
    main()
