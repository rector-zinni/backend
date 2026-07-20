import os
from flask_cors import CORS
from flask import Flask, request, jsonify
import resend
from dotenv import load_dotenv

load_dotenv()  # Load RESEND_API_KEY from .env

# Configure Resend SDK globally
resend.api_key = os.getenv("RESEND_API_KEY")

app = Flask(__name__)
CORS(app)

# Initialize Resend client with API key from environment
# (no client object needed – Resend uses the global api_key)

@app.route('/')
def health():
    return jsonify({"status": "ok"})

@app.post('/send-email')
def send_email():
    """Receive JSON payload from front‑end and forward it to Resend.
    Expected JSON fields: from, to, subject, html.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
    # Ensure 'to' is a list as required by the Resend SDK
    if isinstance(data.get("to"), str):
        data["to"] = [data["to"]]
    try:
        response = resend.Emails.send(data)
        return jsonify({"status": "sent", "id": response.id}), 200
    except Exception as e:
        app.logger.error(f"Resend send failed: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Get port from environment variable or default to 5000 for local development
    port = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
