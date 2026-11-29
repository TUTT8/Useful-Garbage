USEFUL GARBAGE - RAPHAEL'S FLASK WEBSITE

1. Install Python 3.14 and open this folder in VS Code.
2. In VS Code: Terminal > New Terminal
3. Install Flask:
       py -3.14 -m pip install flask
4. Run:
       py -3.14 app.py
5. Open http://127.0.0.1:5000 in your browser.

FEATURES
- Green home page with Explore Our Mission linking to a separate mission page.
- Get Started signup and sign-in, with salted password hashes stored in local SQLite.
- Sell Rubbish page with material + kilograms + currency estimate.
- Latest available FX rates requested from https://open.er-api.com/v6/latest/UGX .
  This provider updates periodically; not truly live trading rates.
- Optional browser location permission only after a click, with rounded coordinates
  shown in the browser. Coordinates are not transmitted by this code.

IMPORTANT
- Material prices in app.py are deliberately SAMPLE / placeholder prices, not
  actual current market prices or offers.
- The site DOES NOT arrange pickups, connect waste collectors or pay money.
- Ask a parent/trusted adult before sharing location or arranging pickup.
- This is a learning/development demo, NOT a production deployment.
- Before deploying publicly, provide HTTPS, CSRF protection, authentication hardening,
  rate limits, password recovery, secure secret key, appropriate terms/privacy notice,
  verified collection partners, verified material pricing, and payment integration.
- The location feature normally requires HTTPS or localhost.
