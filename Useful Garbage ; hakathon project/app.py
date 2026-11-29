from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from pathlib import Path
import urllib.request
import json
import os
from datetime import datetime, timezone

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'development-only-change-before-publishing')
DB = Path(__file__).with_name('users.db')

# These prices are SAMPLE figures only, NOT verified current market scrap prices.
# Replace with verified local buyer quotes before quoting a customer.
SAMPLE_PRICES_UGX = {
    'aluminium': 2500,
    'copper': 12000,
    'steel': 500,
    'plastic': 300,
    'paper': 200,
}
CURRENCIES = ['UGX', 'USD', 'EUR', 'GBP', 'KES', 'TZS', 'RWF']


def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )''')


init_db()


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/mission')
def mission():
    return render_template('mission.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if not 3 <= len(name) <= 30 or len(password) < 8:
            flash('Use a username of 3–30 characters and a password of at least 8 characters.')
        else:
            try:
                with sqlite3.connect(DB) as conn:
                    conn.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)',
                                 (name, generate_password_hash(password)))
                flash('Account created. Please sign in.')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:
                flash('That username is already taken.')
    return render_template('auth.html', title='Create an account', action='signup')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        name = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        with sqlite3.connect(DB) as conn:
            conn.row_factory = sqlite3.Row
            user = conn.execute('SELECT * FROM users WHERE username = ?', (name,)).fetchone()
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('sell'))
        flash('Incorrect username or password.')
    return render_template('auth.html', title='Sign in', action='login')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


@app.route('/sell')
def sell():
    if 'user_id' not in session:
        flash('Sign in to use the selling calculator.')
        return redirect(url_for('login'))
    return render_template('sell.html', prices=SAMPLE_PRICES_UGX, currencies=CURRENCIES)


def exchange_rate(target):
    if target == 'UGX':
        return 1.0, 'UGX base', 'not needed'
    # The open endpoint offers periodically updated exchange rates, not real-time bank quotes.
    url = 'https://open.er-api.com/v6/latest/UGX'
    req = urllib.request.Request(url, headers={'User-Agent': 'UsefulGarbageDemo/1.0'})
    with urllib.request.urlopen(req, timeout=8) as response:
        data = json.load(response)
    rate = data.get('rates', {}).get(target)
    if data.get('result') != 'success' or not isinstance(rate, (float, int)) or rate <= 0:
        raise ValueError('No exchange rate available')
    updated = data.get('time_last_update_utc', 'not available')
    return float(rate), 'ExchangeRate-API', updated


@app.route('/api/estimate', methods=['POST'])
def estimate():
    if 'user_id' not in session:
        return jsonify(error='Please sign in first.'), 401
    data = request.get_json(silent=True) or {}
    material = data.get('material', '')
    currency = data.get('currency', '')
    try:
        weight = float(data.get('weight', ''))
    except (TypeError, ValueError):
        return jsonify(error='Enter a valid weight in kilograms.'), 400
    if material not in SAMPLE_PRICES_UGX or currency not in CURRENCIES or not 0 < weight <= 100000:
        return jsonify(error='Select a valid material, currency and positive weight.'), 400
    subtotal = round(weight * SAMPLE_PRICES_UGX[material], 2)
    try:
        fx, provider, updated = exchange_rate(currency)
    except (ValueError, OSError, TimeoutError):
        return jsonify(error='Exchange rate unavailable. Try UGX or try again later.'), 503
    return jsonify(
        weight=weight,
        material=material,
        sample_price_ugx_per_kg=SAMPLE_PRICES_UGX[material],
        ugx_estimate=subtotal,
        converted_estimate=round(subtotal * fx, 2),
        currency=currency,
        exchange_rate=fx,
        exchange_provider=provider,
        exchange_updated=updated,
        warning='DEMO estimate only: scrap prices are sample numbers, not verified buyer offers. No payout or collection is confirmed.'
    )


if __name__ == '__main__':
    app.run(debug=True)
