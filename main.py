from fastapi import FastAPI, HTTPException, Depends,Form
from typing import Dict
from pydantic import BaseModel
from psycopg2.extras import RealDictCursor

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

app = FastAPI()

import logging

# Configure logging for FastAPI & Uvicorn
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("uvicorn")  # Ensures Uvicorn logs are captured


#DB Init
from db import get_db_connection
# Dependency to get DB connection
def get_db():
    conn = get_db_connection()
    if conn is None:
        raise HTTPException(status_code=500, detail="Database connection failed")
    return conn


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}



@app.get("/check-db")
def check_db():
    conn = get_db_connection()
    if conn:
        logger.info("✅ Database connection successful")
        return {"status": "success", "message": "Database connection successful"}
    else:
        logger.error("❌ Database connection failed")
        raise HTTPException(status_code=500, detail="Database connection failed")
    


def send_email(subject, content, recipient):
    """
    Sends an email using Gmail SMTP with credentials from .env.

    Parameters:
        subject (str): The subject of the email.
        content (str): The email message body.
        recipient (str): The recipient's email address.
    """
    msg = MIMEText(content)
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = recipient

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()  # Secure the connection
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, recipient, msg.as_string())
        print("✅ Email Sent Successfully!")
    except Exception as e:
        print(f"❌ Error sending email: {e}")



class UsernameRequest(BaseModel):
    username: str


@app.post("/send-medication-reminder", response_model=Dict[str, str])
async def send_medication_reminder(
    email: str = Form(...),  # Changed from username to email
    conn = Depends(get_db)
):
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get user details by email (exact match)
        cur.execute("""
            SELECT user_id, email, full_name 
            FROM "User" 
            WHERE email = %s
        """, (email,))  # Changed to exact email match
        
        user = cur.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get active medications and their schedules
        cur.execute("""
            SELECT 
                m.name,
                m.dosage,
                m.form,
                m.instructions,
                s.time_of_day,
                s.frequency,
                s.days_of_week,
                r.reminder_time,
                r.reminder_id
            FROM "Medication" m
            JOIN "Prescription" p ON m.prescription_id = p.prescription_id
            JOIN "Schedule" s ON m.medication_id = s.medication_id
            LEFT JOIN "Reminder" r ON s.schedule_id = r.schedule_id
            WHERE p.user_id = %s
            AND p.end_date >= CURRENT_DATE
            AND s.active = TRUE
            AND (r.status = 'pending' OR r.status IS NULL)
            ORDER BY r.reminder_time, s.time_of_day
        """, (user['user_id'],))
        
        medications = cur.fetchall()
        
        if not medications:
            return {"status": "info", "message": "No pending medication reminders found"}
        
        # Compose email message
        subject = "Your Medication Reminder"
        message = f"Dear {user['full_name']},\n\nHere are your pending medications:\n\n"
        
        reminder_ids = []
        for med in medications:
            message += f"• {med['name']}\n"
            message += f"  Dosage: {med['dosage']} {med['form']}\n"
            message += f"  Time: {med['time_of_day'].strftime('%I:%M %p')}\n"
            if med['frequency']:
                message += f"  Frequency: {med['frequency']}\n"
            if med['instructions']:
                message += f"  Instructions: {med['instructions']}\n"
            message += "\n"
            
            if med['reminder_id']:
                reminder_ids.append(med['reminder_id'])
        
        message += "\nPlease remember to take your medications as prescribed.\n\nBest regards,\nYour Medication Reminder System"
        
        # Send email
        send_email(
            recipient=user['email'],
            subject=subject,
            content=message
        )
         
        # Update reminder status to 'sent'
        if reminder_ids:
            cur.execute("""
                UPDATE "Reminder"
                SET status = 'sent'
                WHERE reminder_id = ANY(%s)
            """, (reminder_ids,))
            conn.commit()
        
        return {
            "status": "success",
            "message": f"Medication reminder sent to {user['email']}"
        }
        
    except Exception as e:
        logger.error(f"Error sending reminder: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to send reminder: {str(e)}")
    finally:
        if 'cur' in locals():
            cur.close()
    
        
   