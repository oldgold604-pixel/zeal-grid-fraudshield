import os
from flask import Flask, jsonify, render_template_string, request
import stripe

app = Flask(__name__)

# Keys environment variables se uthayenge (Render par set karni hongi)
STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "sk_test_dummy")
RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "rzp_test_dummy")
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "dummy_secret")

stripe.api_key = STRIPE_SECRET_KEY

# Clean aur compact HTML template taaki koi triple-quote syntax error na aaye
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Secure Payments Hub</title>
    <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
    <script src="https://js.stripe.com/v3/"></script>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #0f172a; color: #f8fafc; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: #1e293b; padding: 2rem; border-radius: 12px; box-shadow: 0 10px 25px rgba(0,0,0,0.3); width: 350px; text-align: center; }
        h2 { margin-bottom: 1.5rem; color: #38bdf8; }
        button { background: #6366f1; color: white; border: none; padding: 12px 20px; font-size: 16px; border-radius: 6px; cursor: pointer; width: 100%; margin-top: 10px; transition: background 0.2s; }
        button:hover { background: #4f46e5; }
        .razorpay-btn { background: #3399cc; }
        .razorpay-btn:hover { background: #287a9f; }
    </style>
</head>
<body>
    <div class="card">
        <h2>Checkout Portal</h2>
        <p>Choose your payment method</p>
        <button class="razorpay-btn" onclick="payWithRazorpay()">Pay with Razorpay</button>
        <button onclick="payWithStripe()">Pay with Stripe</button>
    </div>

    <script>
        function payWithRazorpay() {
            fetch('/create-razorpay-order', { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                var options = {
                    "key": "{{ razorpay_key }}",
                    "amount": data.amount,
                    "currency": "INR",
                    "name": "Shahbaz App",
                    "description": "Test Transaction",
                    "order_id": data.order_id,
                    "handler": function (response){
                        alert("Payment Successful! Payment ID: " + response.razorpay_payment_id);
                    },
                    "theme": { "color": "#3399cc" }
                };
                var rzp = new Razorpay(options);
                rzp.open();
            }).catch(err => alert("Error: " + err));
        }

        function payWithStripe() {
            fetch('/create-stripe-session', { method: 'POST' })
            .then(res => res.json())
            .then(data => {
                var stripe = Stripe('{{ stripe_pub_key }}');
                return stripe.redirectToCheckout({ sessionId: data.id });
            })
            .catch(err => alert("Error: " + err));
        }
    </script>
</body>
</html>
"""


@app.route("/")
index():  # type: ignore
    return render_template_string(
        HTML_TEMPLATE,
        razorpay_key=RAZORPAY_KEY_ID,
        stripe_pub_key="pk_test_dummy_pub",
    )


@app.route("/create-razorpay-order", methods=["POST"])
create_razorpay_order():  # type: ignore
    # Dummy amount in paise (₹500.00)
    return jsonify({"order_id": "order_dummy_12345", "amount": 50000})


@app.route("/create-stripe-session", methods=["POST"])
create_stripe_session():  # type: ignore
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {"name": "Test Product"},
                        "unit_amount": 2000,
                    },
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url="https://example.com/success",
            cancel_url="https://example.com/cancel",
        )
        return jsonify({"id": session.id})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
