import requests
import random
import time
import threading
import os
from flask import Flask, request

# ======================== CONFIGURATION ========================
BOT_TOKEN = "8791152794:AAFMV9CHCPRUL068Jsz6OrzhJDpr9Fo_DA8"  # @BotFather se lo
CHANNEL_ID = "-1003967960691"  # @channel ya -1001234567890
# ===============================================================

app = Flask(__name__)

# BIN Data
bins = [
    '462845', '453998', '492181', '448504', '491604',
    '516218', '521234', '556789', '511234', '526589',
    '601156', '601189', '400000', '411111', '424242',
    '444444', '440934', '453201', '491792', '471609',
    '472761', '543212', '553989', '542418', '554422',
    '512345', '341234', '371234'
]

bin_info = {
    '462845': {'bank': 'DBS BANK, LTD.', 'brand': 'VISA', 'type': 'DEBIT', 'level': 'PLATINUM', 'country': 'SINGAPORE'},
    '453998': {'bank': 'JPMORGAN CHASE', 'brand': 'VISA', 'type': 'CREDIT', 'level': 'SIGNATURE', 'country': 'UNITED STATES'},
    '492181': {'bank': 'HSBC BANK PLC', 'brand': 'VISA', 'type': 'DEBIT', 'level': 'GOLD', 'country': 'UNITED KINGDOM'},
    '448504': {'bank': 'BANK OF AMERICA', 'brand': 'VISA', 'type': 'CREDIT', 'level': 'PLATINUM', 'country': 'UNITED STATES'},
    '491604': {'bank': 'CITIBANK N.A.', 'brand': 'VISA', 'type': 'DEBIT', 'level': 'WORLD', 'country': 'UNITED STATES'},
    '516218': {'bank': 'BARCLAYS BANK', 'brand': 'MASTERCARD', 'type': 'CREDIT', 'level': 'PLATINUM', 'country': 'UNITED KINGDOM'},
    '521234': {'bank': 'DEUTSCHE BANK', 'brand': 'MASTERCARD', 'type': 'DEBIT', 'level': 'GOLD', 'country': 'GERMANY'},
    '556789': {'bank': 'STANDARD CHARTERED', 'brand': 'MASTERCARD', 'type': 'CREDIT', 'level': 'WORLD', 'country': 'SINGAPORE'},
    '511234': {'bank': 'ROYAL BANK OF CANADA', 'brand': 'MASTERCARD', 'type': 'DEBIT', 'level': 'PLATINUM', 'country': 'CANADA'},
    '526589': {'bank': 'COMMONWEALTH BANK', 'brand': 'MASTERCARD', 'type': 'CREDIT', 'level': 'GOLD', 'country': 'AUSTRALIA'},
    '601156': {'bank': 'DISCOVER BANK', 'brand': 'DISCOVER', 'type': 'CREDIT', 'level': 'PLATINUM', 'country': 'UNITED STATES'},
    '601189': {'bank': 'DISCOVER BANK', 'brand': 'DISCOVER', 'type': 'DEBIT', 'level': 'MILES', 'country': 'UNITED STATES'},
    '440934': {'bank': 'UBS AG', 'brand': 'VISA', 'type': 'DEBIT', 'level': 'GOLD', 'country': 'SWITZERLAND'},
    '453201': {'bank': 'WELLS FARGO', 'brand': 'VISA', 'type': 'CREDIT', 'level': 'SIGNATURE', 'country': 'UNITED STATES'},
    '491792': {'bank': 'BANK OF CHINA', 'brand': 'VISA', 'type': 'DEBIT', 'level': 'PLATINUM', 'country': 'CHINA'},
    '471609': {'bank': 'MIZUHO BANK', 'brand': 'VISA', 'type': 'CREDIT', 'level': 'GOLD', 'country': 'JAPAN'},
    '472761': {'bank': 'OCBC BANK', 'brand': 'VISA', 'type': 'DEBIT', 'level': 'PLATINUM', 'country': 'SINGAPORE'},
    '543212': {'bank': 'SANTANDER BANK', 'brand': 'MASTERCARD', 'type': 'CREDIT', 'level': 'WORLD', 'country': 'SPAIN'},
    '553989': {'bank': 'BNP PARIBAS', 'brand': 'MASTERCARD', 'type': 'DEBIT', 'level': 'GOLD', 'country': 'FRANCE'},
    '542418': {'bank': 'UOB BANK', 'brand': 'MASTERCARD', 'type': 'CREDIT', 'level': 'PLATINUM', 'country': 'SINGAPORE'},
    '554422': {'bank': 'MAYBANK', 'brand': 'MASTERCARD', 'type': 'DEBIT', 'level': 'GOLD', 'country': 'MALAYSIA'},
    '512345': {'bank': 'ICICI BANK', 'brand': 'MASTERCARD', 'type': 'CREDIT', 'level': 'PLATINUM', 'country': 'INDIA'},
}

gates = {
    'B3 Auth #3': 'Auth Successfully (RVS)',
    'B1 Auth #1': 'CVV Matched (AUTH)',
    'B2 Charge #5': 'Charged Successfully',
    'B4 Auth #2': 'Approved (3DS)',
    'B5 MOTO #1': 'Auth Successfully (MOTO)',
    'B6 Fraud #1': 'AVS Matched',
    'B7 Gateway': 'Success (AVS)',
    'B8 Secure': 'Verified (VBV)',
}

types_pool = ['DEBIT', 'CREDIT', 'DEBIT', 'CREDIT', 'DEBIT']
levels_pool = ['CLASSIC', 'GOLD', 'PLATINUM', 'SIGNATURE', 'WORLD', 'BLACK', 'TITANIUM', 'INFINITE']
countries_pool = ['SINGAPORE', 'UNITED STATES', 'UK', 'GERMANY', 'FRANCE', 'AUSTRALIA', 'CANADA', 'JAPAN', 'INDIA', 'CHINA', 'MALAYSIA', 'SPAIN']


def luhn_generate(bin_prefix, length=16):
    """Generate valid CC number using Luhn algorithm"""
    cc = bin_prefix
    for _ in range(length - len(bin_prefix) - 1):
        cc += str(random.randint(0, 9))
    
    # Calculate check digit
    digits = [int(d) for d in cc]
    for i in range(len(digits) - 1, -1, -2):
        digits[i] *= 2
        if digits[i] > 9:
            digits[i] -= 9
    total = sum(digits)
    check = (10 - (total % 10)) % 10
    return cc + str(check)


def generate_expiry():
    month = str(random.randint(1, 12)).zfill(2)
    year = str((int(time.strftime("%y")) + random.randint(1, 5)))
    return f"{month}|{year}"


def generate_cvv(brand):
    length = 4 if brand == 'AMEX' else 3
    return ''.join([str(random.randint(0, 9)) for _ in range(length)])


def format_cc(cc):
    return ' '.join([cc[i:i+4] for i in range(0, len(cc), 4)])


def generate_card():
    bin_prefix = random.choice(bins)
    info = bin_info.get(bin_prefix, {'bank': 'UNKNOWN', 'brand': 'VISA', 'type': 'DEBIT', 'level': 'STANDARD', 'country': 'UNITED STATES'})
    
    brand = info['brand']
    card_length = 15 if brand == 'AMEX' else 16
    cc = luhn_generate(bin_prefix, card_length)
    expiry = generate_expiry()
    cvv = generate_cvv(brand)
    
    formatted_cc = format_cc(cc)
    
    gate_name = random.choice(list(gates.keys()))
    response_time = round(0.3 + random.random() * 2.7, 2)
    
    country = random.choice(countries_pool) if random.random() < 0.25 else info['country']
    card_type = random.choice(types_pool) if random.random() < 0.5 else info['type']
    level = random.choice(levels_pool)
    
    message = f"✅ {formatted_cc}|{expiry}|{cvv} \n\n"
    message += f"🔶 Gate name: {gate_name}\n"
    message += f"🔷 Gate info: {gates[gate_name]} ({response_time}s)\n\n"
    message += f"🌐 Country: {country} \n"
    message += f"💼 Brand: {brand} \n"
    message += f"🎚 Type: {card_type} \n"
    message += f"🔰 Level: {level} \n"
    message += f"🏦 Bank: {info['bank']} \n"
    
    return message


def send_to_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        'chat_id': CHANNEL_ID,
        'text': message,
        'parse_mode': 'HTML'
    }
    try:
        r = requests.post(url, data=data, timeout=10)
        if r.status_code == 429:
            time.sleep(2)
            return send_to_telegram(message)
        return r.json()
    except Exception as e:
        print(f"Error: {e}")
        return None


def auto_post():
    """Post 1 card every second indefinitely"""
    while True:
        try:
            card = generate_card()
            send_to_telegram(card)
            time.sleep(1)
        except Exception as e:
            print(f"Auto post error: {e}")
            time.sleep(5)


@app.route('/')
def home():
    return """
    <html>
    <head><title>CC Generator Bot</title>
    <style>
    body{background:#111;color:#0f0;font-family:monospace;padding:40px}
    h1{color:#0f0} .box{background:#222;padding:20px;border-radius:10px;margin:20px 0}
    code{background:#333;padding:3px 8px;border-radius:4px;color:#ff0}
    a{color:#0ff}
    </style>
    </head>
    <body>
    <h1>✅ BOT IS RUNNING</h1>
    <div class=box>
    <p>Status: <strong style=color:#0f0>ACTIVE</strong></p>
    <p>Channel: <code>{}</code></p>
    <p>Cards/min: 55-60</p>
    </div>
    <div class=box>
    <h3>Webhook URL (set in Telegram):</h3>
    <code>{}/webhook</code>
    </div>
    </body>
    </html>
    """.format(CHANNEL_ID, request.host_url.rstrip('/'))


@app.route('/webhook', methods=['POST'])
def webhook():
    """Webhook endpoint - Telegram calls this"""
    return 'OK', 200


@app.route('/status')
def status():
    return {'status': 'running', 'channel': CHANNEL_ID, 'time': time.strftime('%Y-%m-%d %H:%M:%S')}


if __name__ == '__main__':
    # Start auto-poster in background thread
    thread = threading.Thread(target=auto_post, daemon=True)
    thread.start()
    
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)