from apscheduler.schedulers.background import BackgroundScheduler

from app.core.database import SessionLocal

from app.email.listener import process_unread_emails
from app.email.service import load_gmail_service
from app.agents.email.service import run_email_agent

scheduler = BackgroundScheduler()



def start_email_worker():

    def job():

        db = SessionLocal()

        try:

            gmail_service = load_gmail_service(
                db
            )


            if gmail_service:

                run_email_agent(
                    db
                )


        finally:

            db.close()


    scheduler.add_job(
        job,
        "interval",
        minutes=1,
        id="email_listener",
        replace_existing=True
    )


    scheduler.start()