import smtplib
import os

from email.mime.text import MIMEText
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Email Configuration
# Read credentials from .env file
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT"))
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

# Email Content
msg = MIMEText("Take some pills for your brain")
msg["Subject"] = "Take a Pill"
msg["From"] = EMAIL_ADDRESS
msg["To"] = "chanmyanyein1@gmail.com"

# Send Email
with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
    server.starttls()
    server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    server.sendmail(EMAIL_ADDRESS, "chanmyanyein1@gmail.com", msg.as_string())

print("Email Sent!")


# def send_email(subject, content, recipient):
#     """
#     Sends an email using Gmail SMTP with credentials from .env.

#     Parameters:
#         subject (str): The subject of the email.
#         content (str): The email message body.
#         recipient (str): The recipient's email address.
#     """
#     msg = MIMEText(content)
#     msg["Subject"] = subject
#     msg["From"] = EMAIL_ADDRESS
#     msg["To"] = recipient

#     try:
#         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
#             server.starttls()  # Secure the connection
#             server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
#             server.sendmail(EMAIL_ADDRESS, recipient, msg.as_string())
#         print("✅ Email Sent Successfully!")
#     except Exception as e:
#         print(f"❌ Error sending email: {e}")



# import asyncio

# def send_email_sync(subject: str, content: str, recipient: str):
#     """
#     Sends an email synchronously using Gmail SMTP with credentials from .env.

#     Parameters:
#         subject (str): The subject of the email.
#         content (str): The email message body.
#         recipient (str): The recipient's email address.
#     """
#     msg = MIMEText(content)
#     msg["Subject"] = subject
#     msg["From"] = EMAIL_ADDRESS
#     msg["To"] = recipient

#     try:
#         with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
#             server.starttls()
#             server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
#             server.sendmail(EMAIL_ADDRESS, recipient, msg.as_string())
#         print("✅ Email Sent Successfully!")
#     except Exception as e:
#         print(f"❌ Error sending email: {e}")

# async def send_email(subject: str, content: str, recipient: str):
#     """
#     Sends an email asynchronously using Gmail SMTP with credentials from .env.

#     Parameters:
#         subject (str): The subject of the email.
#         content (str): The email message body.
#         recipient (str): The recipient's email address.
#     """
#     loop = asyncio.get_event_loop()
#     await loop.run_in_executor(None, send_email_sync, subject, content, recipient)
