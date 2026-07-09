from mail import mail
from models import Request, RequestStage, Firm, ReviewMark, Identity, IdentityRole
from flask_mail import Message
from celery import shared_task
from datetime import datetime, timedelta
from controllers.doc_ops import ReportFactory
import csv
import io

doc_engine = ReportFactory()


@shared_task(ignore_result=False, name='task_remind_interviews')
def interview_reminder():
    entries = Request.query.filter_by(stage=RequestStage.INTERVIEW_SET).all()
    sent = 0

    for app in entries:
        if not app.interview_at:
            continue
        diff = app.interview_at - datetime.now()
        if diff < timedelta(0) or diff > timedelta(days=1):
            continue

        msg = Message(
            subject=f'Interview: {app.participant.identity.name} for {app.opening.role_label}',
            recipients=[app.participant.identity.email],
            body=(
                f'Hi {app.participant.identity.name},\n\n'
                f'Reminder: interview in <24 hours.\n'
                f'Role: {app.opening.role_label}\n'
                f'Firm: {app.opening.sponsor.identity.name}\n'
                f'Date: {app.interview_at.strftime("%d %b %Y")}\n'
                f'Time: {app.interview_at.strftime("%I:%M %p")}\n'
                f'Venue: {app.meeting_venue}\n\n'
                f'Good luck!\nCareer Committee'
            )
        )
        mail.send(msg)
        sent += 1

    return {'message': f'{sent} reminders sent'}


@shared_task(ignore_result=False, name='task_monthly_placement_report')
def monthly_placement_report(company_id=None, admin_only=False):
    now = datetime.utcnow()
    month = 12 if now.month == 1 else now.month - 1
    year = now.year - 1 if now.month == 1 else now.year
    label = datetime(year, month, 1).strftime('%B %Y')

    if admin_only:
        path = doc_engine.admin_report(month, year)
        msg = Message(
            subject=f'Admin Report: {label}',
            recipients=['admin@mail.com'],
            body=f'Monthly stats for {label} attached.\n\nCareer Committee'
        )
        with open(path, 'rb') as f:
            msg.attach(f'adminReport{label}.pdf', 'application/pdf', f.read())
        mail.send(msg)
        return {'message': f'Admin report: {label}'}

    if company_id:
        org = Firm.query.get(company_id)
        if not org:
            raise LookupError('Firm not found')
        path = doc_engine.sponsor_report(org, month, year)
        msg = Message(
            subject=f'Report: {label}',
            recipients=[org.identity.email],
            body=f'Monthly report for {label} attached.\n\nCareer Committee'
        )
        with open(path, 'rb') as f:
            msg.attach(f'report_{label}.pdf', 'application/pdf', f.read())
        mail.send(msg)
    else:
        for org in Firm.query.filter_by(review_flag=ReviewMark.CLEARED).all():
            path = doc_engine.sponsor_report(org, month, year)
            msg = Message(
                subject=f'Report: {label}',
                recipients=[org.identity.email],
                body=f'Monthly report for {label} attached.\n\nCareer Committee'
            )
            with open(path, 'rb') as f:
                msg.attach(f'report_{label}.pdf', 'application/pdf', f.read())
            mail.send(msg)

        path = doc_engine.admin_report(month, year)
        msg = Message(
            subject=f'Admin Report: {label}',
            recipients=['admin@mail.com'],
            body=f'Monthly report for {label} attached.\n\nCareer Committee'
        )
        with open(path, 'rb') as f:
            msg.attach(f'adminReport{label}.pdf', 'application/pdf', f.read())
        mail.send(msg)

    return {'message': f'Reports generated for {label}'}


@shared_task(ignore_result=False, name='task_export_csv')
def export_csv(user_id, role):
    person = Identity.query.get(user_id)
    if not person:
        raise LookupError('Account not found')

    buf = io.StringIO()
    writer = csv.writer(buf)

    if role == IdentityRole.SEEKER.value:
        profile = person.seeker_ref
        writer.writerow(['App ID', 'Firm', 'Role', 'Date', 'Stage', 'Interview', 'Venue', 'Notes'])
        for app in profile.requests:
            writer.writerow([
                app.id,
                app.opening.sponsor.identity.name,
                app.opening.role_label,
                app.registered_on.strftime('%d %b %Y'),
                app.stage.value,
                app.interview_at.strftime('%d %b %Y %H:%M') if app.interview_at else '',
                app.meeting_venue or '',
                app.remarks or ''
            ])
        filename = f'seeker_apps_{profile.id}.csv'
        subject = 'Application History Export'

    elif role == IdentityRole.SPONSOR.value:
        org = person.sponsor_ref
        writer.writerow(['App ID', 'Candidate', 'Role', 'Date', 'Stage', 'Salary', 'Start'])
        for posting in org.opportunities:
            for app in posting.requests:
                writer.writerow([
                    app.id,
                    app.participant.identity.name,
                    posting.role_label,
                    app.registered_on.strftime('%d %b %Y'),
                    app.stage.value,
                    app.compensation or '',
                    app.start_date.strftime('%d %b %Y') if app.start_date else ''
                ])
        filename = f'sponsor_apps_{org.id}.csv'
        subject = 'Candidate Applications Export'

    else:
        raise PermissionError('Unauthorized')

    msg = Message(
        subject=subject,
        recipients=[person.email],
        body=f'Hi {person.name},\n\nCSV export attached.\n\nCareer Committee'
    )
    msg.attach(filename, 'text/csv', buf.getvalue().encode('utf-8'))
    mail.send(msg)
    return {'message': 'Export sent'}
