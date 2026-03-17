"""
Telegram Notification Bot - Sends job updates to your phone
FREE - Uses Telegram Bot API

Setup:
1. Message @BotFather on Telegram
2. Send /newbot and follow instructions
3. Copy the bot token
4. Message your new bot, then get chat_id from @userinfobot
"""

import requests
from datetime import datetime
from typing import List, Dict, Optional


class TelegramNotifier:
    """Send job updates via Telegram"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """Send a message to Telegram"""
        try:
            url = f"{self.api_url}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True,
            }
            response = requests.post(url, data=data, timeout=30)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Telegram error: {e}")
            return False
    
    def send_job_alert(self, job: Dict) -> bool:
        """Send alert for a new matching job"""
        score = job.get('score', 0)
        emoji = "🔥" if score >= 80 else "⭐" if score >= 70 else "📌"
        
        message = f"""
{emoji} <b>New Job Match!</b> ({score}% match)

<b>{job.get('title')}</b>
🏢 {job.get('company')}
📍 {job.get('location')}
💰 {job.get('salary', 'Not specified')}
🔗 {job.get('source')}

<a href="{job.get('url')}">View & Apply →</a>
"""
        return self.send_message(message.strip())
    
    def send_daily_summary(self, jobs: List[Dict], applied_count: int = 0) -> bool:
        """Send daily summary of job search"""
        today = datetime.now().strftime("%d %b %Y")
        
        high_match = len([j for j in jobs if j.get('score', 0) >= 80])
        medium_match = len([j for j in jobs if 70 <= j.get('score', 0) < 80])
        
        message = f"""
📊 <b>Daily Job Search Summary</b>
📅 {today}

<b>Jobs Found Today:</b>
🔥 High Match (80%+): {high_match}
⭐ Good Match (70-79%): {medium_match}
📝 Total Matches: {len(jobs)}

<b>Applications:</b>
✅ Auto-Applied: {applied_count}

"""
        # Top 5 jobs
        if jobs:
            message += "<b>Top Matches:</b>\n"
            for i, job in enumerate(jobs[:5], 1):
                message += f"{i}. [{job.get('score')}%] {job.get('title')[:30]} @ {job.get('company')[:20]}\n"
        
        message += "\n💪 Keep going! Your next opportunity is coming."
        
        return self.send_message(message.strip())
    
    def send_application_confirmation(self, job: Dict) -> bool:
        """Confirm when bot applies to a job"""
        message = f"""
✅ <b>Application Submitted!</b>

<b>{job.get('title')}</b>
🏢 {job.get('company')}
📍 {job.get('location')}
🕐 Applied at: {datetime.now().strftime("%H:%M")}

<a href="{job.get('url')}">View Job →</a>
"""
        return self.send_message(message.strip())
    
    def send_error_alert(self, error_message: str) -> bool:
        """Send error alert"""
        message = f"""
⚠️ <b>Job Bot Error</b>

{error_message}

🕐 Time: {datetime.now().strftime("%H:%M:%S")}
"""
        return self.send_message(message.strip())


def setup_telegram_bot():
    """Interactive setup for Telegram bot"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║           TELEGRAM BOT SETUP (FREE)                         ║
╚══════════════════════════════════════════════════════════════╝

Follow these steps to set up your Telegram notifications:

1. Open Telegram and search for @BotFather
2. Send /newbot
3. Give your bot a name (e.g., "Kishan Job Bot")
4. Give your bot a username (e.g., "kishan_job_bot")
5. Copy the BOT TOKEN that BotFather gives you

6. Start a chat with your new bot (search for it and click Start)
7. Search for @userinfobot and send /start
8. Copy your CHAT ID (the number it shows)

""")
    
    bot_token = input("Enter your BOT TOKEN: ").strip()
    chat_id = input("Enter your CHAT ID: ").strip()
    
    # Test connection
    notifier = TelegramNotifier(bot_token, chat_id)
    if notifier.send_message("✅ Job Bot connected successfully! You'll receive job updates here."):
        print("\n✅ Telegram bot configured successfully!")
        return bot_token, chat_id
    else:
        print("\n❌ Failed to connect. Please check your token and chat ID.")
        return None, None


if __name__ == "__main__":
    # Test or setup
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        setup_telegram_bot()
    else:
        # Test with sample data
        print("Run with 'python telegram_bot.py setup' to configure")
