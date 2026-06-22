import logging
import re
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, CallbackContext

# -------------------------------------------------------------------------
# 1. CONFIGURATION & CORE PROJECT DATA
# -------------------------------------------------------------------------
# Your secret token pulled from image_2.png
TOKEN = "8900962650:AAHd1l1W-u---4FbYGMbeUryQzao6wjHFMg" 

PROJECT_NAME = "RagnaMod Community"
OFFICIAL_WEBSITE = "https://yourproject.io"  # Change this to your link when ready
OFFICIAL_TWITTER = "https://x.com/yourproject"  # Change this to your link when ready

# 2. THE BOT'S KNOWLEDGE VAULT (Replaces GitBook for now)
KNOWLEDGE_BASE = {
    "roadmap": "🚀 Our Q3 2026 roadmap focuses on Core Infrastructure deployment and DePIN network expansion. Stay tuned to official channels!",
    "airdrop": "🎁 There is no active airdrop right now. Anyone DMing you about a claim link is a scammer. Be safe!",
    "team": "💼 The founding team consists of vetted Web3 operators and developers. We will never DM you first for funds or seed phrases.",
    "utility": f"⚡ The native token powers our infrastructure network, offering staking rewards and governance utility. See {OFFICIAL_WEBSITE} for details."
}

# 3. ANTI-SPAM HARDENING (Banned keywords and pattern matchers)
BANNED_KEYWORDS = [
    "p u m p", "d r a i n e r", "free eth", "claim airdrop here", 
    "giveaway link", "fast profit", "whatsapp group", "telegram channel link"
]

# Configure logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# -------------------------------------------------------------------------
# 2. POWERHOUSE MODERATION ENGINE
# -------------------------------------------------------------------------
async def moderate_and_reply(update: Update, context: CallbackContext):
    if not update.message or not update.message.text:
        return

    user_text = update.message.text.lower()
    user = update.message.from_user
    chat_id = update.message.chat_id
    message_id = update.message.message_id

    # --- DEFENSE MATRIX: SPAM & SCAM FILTER ---
    # Check for banned keywords
    is_spam = any(keyword in user_text for keyword in BANNED_KEYWORDS)
    
    # Check for unapproved external links (Filters out non-project URLs)
    has_link = bool(re.search(r'(https?://[^\s]+)', user_text))
    is_unauthorized_link = has_link and (OFFICIAL_WEBSITE not in user_text and "x.com" not in user_text)

    if is_spam or is_unauthorized_link:
        try:
            # Action: Vaporize the scam message immediately
            await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
            # Action: Restrict or ban the user from sending messages
            await context.bot.ban_chat_member(chat_id=chat_id, user_id=user.id)
            
            # Notify the chat to maintain authority
            alert_msg = f"🛡️ **Security Protocol Triggered:** Malicious content detected from user @{user.username or user.first_name}. Threat neutralized."
            await context.bot.send_message(chat_id=chat_id, text=alert_msg, parse_mode="Markdown")
            return
        except Exception as e:
            logging.error(f"Failed to execute moderation: {e}")

    # --- SMART ASSISTANT: KNOWLEDGE MATCHING ---
    if "roadmap" in user_text:
        await update.message.reply_text(KNOWLEDGE_BASE["roadmap"])
    elif "airdrop" in user_text or "claim" in user_text:
        await update.message.reply_text(KNOWLEDGE_BASE["airdrop"])
    elif "team" in user_text or "dev" in user_text:
        await update.message.reply_text(KNOWLEDGE_BASE["team"])
    elif "utility" in user_text or "token" in user_text:
        await update.message.reply_text(KNOWLEDGE_BASE["utility"])
    elif "link" in user_text or "website" in user_text:
        await update.message.reply_text(f"🌐 **Official Links:**\nWebsite: {OFFICIAL_WEBSITE}\nTwitter: {OFFICIAL_TWITTER}")

# -------------------------------------------------------------------------
# 3. INITIALIZATION
# -------------------------------------------------------------------------
if __name__ == '__main__':
    app = Application.builder().token(TOKEN).build()
    
    # Monitor every incoming message in the community chat
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, moderate_and_reply))
    
    print(f"⚡ {PROJECT_NAME} Powerhouse Bot is online and protecting the chat...")
    app.run_polling()
