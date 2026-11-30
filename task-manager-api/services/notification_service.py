import smtplib
import logging
import os
from utils.time import utcnow

logger = logging.getLogger(__name__)

class NotificationService:
    def __init__(self):
        self.notifications = []
        self.email_host = os.getenv('SMTP_HOST')
        self.email_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_user = os.getenv('SMTP_USER')
        self.email_password = os.getenv('SMTP_PASSWORD')

    def send_email(self, to, subject, body):
        try:

            if not all((self.email_host, self.email_user, self.email_password)):
                logger.info('SMTP não configurado; notificação ignorada')
                return False
            server = smtplib.SMTP(self.email_host, self.email_port, timeout=10)
            server.starttls()
            server.login(self.email_user, self.email_password)
            message = f"Subject: {subject}\n\n{body}"
            server.sendmail(self.email_user, to, message)
            server.quit()
            logger.info('Notificação enviada')
            return True
        except Exception as e:
            logger.warning('Falha ao enviar notificação: %s', type(e).__name__)
            return False

    def notify_task_assigned(self, user, task):
        subject = f"Nova task atribuída: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' foi atribuída a você.\n\nPrioridade: {task.priority}\nStatus: {task.status}"
        self.send_email(user.email, subject, body)
        self.notifications.append({
            'type': 'task_assigned',
            'user_id': user.id,
            'task_id': task.id,
            'timestamp': utcnow()
        })

    def notify_task_overdue(self, user, task):
        subject = f"Task atrasada: {task.title}"
        body = f"Olá {user.name},\n\nA task '{task.title}' está atrasada!\n\nData limite: {task.due_date}"
        self.send_email(user.email, subject, body)

    def get_notifications(self, user_id):
        result = []
        for n in self.notifications:
            if n['user_id'] == user_id:
                result.append(n)
        return result
