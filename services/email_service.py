"""
Email notification service for SunArch Group.

Currently abstracted — logs to console.
To activate SMTP sending, set the EMAIL_* environment variables
and uncomment the smtplib block below.

Can be extended to integrate with:
  - SendGrid / Mailgun (via API)
  - SMTP (Gmail, Outlook, etc.)
  - WhatsApp Business API
  - CRM webhooks
"""

import os
import logging

logger = logging.getLogger(__name__)

RECIPIENT_EMAIL = os.getenv('NOTIFICATION_EMAIL', 'info@sunarchgroup.com')
SENDER_EMAIL    = os.getenv('SMTP_FROM_EMAIL', 'noreply@sunarchgroup.com')
SMTP_HOST       = os.getenv('SMTP_HOST', '')
SMTP_PORT       = int(os.getenv('SMTP_PORT', 587))
SMTP_USER       = os.getenv('SMTP_USER', '')
SMTP_PASS       = os.getenv('SMTP_PASS', '')


def _build_contact_email(submission: dict) -> tuple[str, str]:
    subject = f"[SunArch] New Contact: {submission['subject']}"
    body = f"""New contact form submission — SunArch Group

Name:    {submission['name']}
Email:   {submission['email']}
Phone:   {submission.get('phone', 'Not provided')}
Subject: {submission['subject']}

Message:
{submission['message']}

---
Submitted: {submission['submitted_at']}
Submission ID: {submission['id']}
"""
    return subject, body


def _build_appointment_email(appointment: dict) -> tuple[str, str]:
    subject = f"[SunArch] Appointment Request: {appointment['full_name']} — {appointment['project_type']}"
    body = f"""New appointment booking request — SunArch Group

Name:             {appointment['full_name']}
Email:            {appointment['email']}
Phone:            {appointment['phone']}
Company:          {appointment.get('company', 'Not provided')}

Project Type:     {appointment['project_type']}
Project Location: {appointment['project_location']}
Budget Range:     {appointment.get('budget_range', 'Not provided')}

Preferred Date:   {appointment['preferred_date']}
Preferred Time:   {appointment['preferred_time']}

Additional Notes:
{appointment.get('message', 'None')}

---
Submitted: {appointment['submitted_at']}
Appointment ID: {appointment['id']}
"""
    return subject, body


def _send_email(subject: str, body: str) -> bool:
    """
    Attempt to send an email via SMTP.
    Falls back to console log if SMTP is not configured.
    """
    if SMTP_HOST and SMTP_USER and SMTP_PASS:
        try:
            import smtplib
            from email.mime.text import MIMEText
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = SENDER_EMAIL
            msg['To'] = RECIPIENT_EMAIL

            with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
                server.ehlo()
                server.starttls()
                server.login(SMTP_USER, SMTP_PASS)
                server.sendmail(SENDER_EMAIL, [RECIPIENT_EMAIL], msg.as_string())

            logger.info('Email sent: %s', subject)
            return True
        except Exception as exc:
            logger.error('Failed to send email: %s — %s', subject, exc)
            return False
    else:
        # Development / unconfigured — log to console
        logger.info('EMAIL (mock): %s\n%s', subject, body)
        print(f'\n📧 NOTIFICATION EMAIL (SMTP not configured):\nSubject: {subject}\n{body}\n')
        return True


def send_contact_notification(submission: dict) -> None:
    subject, body = _build_contact_email(submission)
    _send_email(subject, body)


def send_appointment_notification(appointment: dict) -> None:
    subject, body = _build_appointment_email(appointment)
    _send_email(subject, body)
