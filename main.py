import os
from flask import Flask, jsonify, render_template_string
import stripe

app = Flask(__name__)

STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "sk_test_dummy")
RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "rzp_test_dummy")
stripe.api_key = STRIPE_SECRET_KEY

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><title>Payment Hub</title></head>
<body style="background:#0f172a; color:white; text-align:center; padding-top:20vh;">
    <h2>Secure Checkout</h2>
    <p>Everything is working fine!</p>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
