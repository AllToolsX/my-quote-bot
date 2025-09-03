# This is the code for our Telegram Bot
# File: bot.py

import os
import requests
import threading
import time
from flask import Flask

# --- Flask App Setup to keep it alive ---
app = Flask(__name__)

@app.route('/')
def home():
    return "Quote Bot is running.", 200

def run_flask_app():
    app.run(host='0.0.0.0', port=10000)

# --- Telegram Bot Logic ---
API_URL = "https://my-quotes-api-n2ed.onrender.com/quote" # <-- YOUR API URL GOES HERE

def get_quote_from_api():
    try:
        response = requests.get(API_URL, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("quote")
        else:
            return "Sorry, could not fetch a quote right now."
    except requests.exceptions.RequestException:
        return "Sorry, the quote service seems to be down."

def send_telegram_message(chat_id, text):
    TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
    send_message_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    try:
        requests.post(send_message_url, json=payload)
    except Exception as e:
        print(f"Error sending message: {e}")

def handle_update(update):
    if "message" not in update: return

    chat_id = update["message"]["chat"]["id"]
    message_text = update["message"]["text"].strip().lower()
    
    if message_text == "/start":
        reply_text = "Hello! I am your Motivational Quote Bot. Send /quote to get a random quote."
        send_telegram_message(chat_id, reply_text)
    
    elif message_text == "/quote":
        quote = get_quote_from_api()
        send_telegram_message(chat_id, quote)
        
    else:
        reply_text = "I don't understand that command. Please send /quote to get a quote."
        send_telegram_message(chat_id, reply_text)

def poll_telegram_updates():
    TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
    offset = 0
    print("Quote Bot polling started...")
    while True:
        try:
            poll_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates?offset={offset}&timeout=60"
            response = requests.get(poll_url, timeout=70)
            updates = response.json().get("result", [])
            
            if updates:
                for update in updates:
                    handle_update(update)
                    offset = update["update_id"] + 1
                    
        except Exception as e:
            print(f"Error in polling: {e}")
            time.sleep(15)

if __name__ == "__main__":
    flask_thread = threading.Thread(target=run_flask_app)
    flask_thread.start()
    
    poll_telegram_updates()
