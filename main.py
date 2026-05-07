import pandas as pd
import schedule
import time
import logging
import os
import smtplib

from email.message import EmailMessage
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

DRY_RUN = True

# Configure logging
logging.basicConfig(
    filename="logs/send.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Load CSV files
contacts_df = pd.read_csv("data/contacts.csv")
reminders_df = pd.read_csv("data/reminders.csv")

# Load email template
with open("templates/reminder_template.txt", "r") as file:
    template = file.read()


def send_email(to_email, subject, body):

    if DRY_RUN:
        print(f"[DRY RUN] Email would be sent to {to_email}")
        logging.info(f"[DRY RUN] Email simulated for {to_email}")
        return "SIMULATED"

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = to_email
        msg.set_content(body)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(msg)

        logging.info(f"SUCCESS: Email sent to {to_email}")
        return "SUCCESS"

    except Exception as e:
        logging.error(f"FAILED: {to_email} - {str(e)}")
        return "FAILED"


def process_reminders():

    report_data = []

    for _, reminder in reminders_df.iterrows():

        contact = contacts_df[
            contacts_df["email"] == reminder["email"]
        ]

        if contact.empty:
            continue

        name = contact.iloc[0]["name"]
        email = contact.iloc[0]["email"]

        personalized_message = template.format(
            name=name,
            reminder=reminder["reminder_text"],
            date=reminder["date"]
        )

        status = send_email(
            email,
            "Reminder Notification",
            personalized_message
        )

        report_data.append({
            "name": name,
            "email": email,
            "status": status,
            "timestamp": datetime.now()
        })

    report_df = pd.DataFrame(report_data)

    report_df.to_csv(
        "outputs/email_report.csv",
        index=False
    )

    print("Report generated successfully.")


# Schedule every 1 minute
schedule.every(1).minutes.do(process_reminders)

print("Email Automation System Started...")

while True:
    schedule.run_pending()
    time.sleep(1)