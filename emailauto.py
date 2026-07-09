import smtplib
from email.mime.text import MIMEText

def send_email(to, subject, body):
    sender = "your@gmail.com"
    password = "APP_PASSWORD"

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender, password)
    server.sendmail(sender, to, msg.as_string())
    server.quit()