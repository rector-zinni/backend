import os
from flask_cors import CORS
from flask import Flask, request, jsonify

from dotenv import load_dotenv
import smtplib
from email.message import EmailMessage
load_dotenv()  # Load SMTP configuration from .env



app = Flask(__name__)
CORS(app)



@app.route('/')
def health():
    return jsonify({"status": "ok"})

@app.post('/send-email')
def send_email():
    """Receive JSON payload from front‑end and send email via SMTP.
    Expected JSON fields: from, to, subject, html.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
    # Ensure 'to' is a list as required by the Resend SDK
    if isinstance(data.get("to"), str):
        data["to"] = [data["to"]]
    try:
        # Build email message
        msg = EmailMessage()
        msg["Subject"] = data.get("subject", "")
        msg["From"] = data.get("from")
        msg["To"] = ", ".join(data["to"])
        msg.set_content(data.get("html", ""), subtype="html")
        # Send via SMTP
        smtp_server = 'smtp.gmail.com'
        smtp_port = 587
        smtp_user = 'lauramikemiller@gmail.com'
        smtp_pass = 'oexosfoomguniyls'
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            if smtp_user and smtp_pass:
                server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        return jsonify({"status": "sent"}), 200
    except Exception as e:
        app.logger.error(f"Resend send failed: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Get port from environment variable or default to 5000 for local development
    port = int(os.getenv("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
