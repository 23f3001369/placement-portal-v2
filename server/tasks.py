from mail import mail
from models import Application, AppStatus, Company, ReviewStatus, User, UserRole, Job, JobStatus
from flask_mail import Message
from celery import shared_task
from datetime import datetime, timedelta
from controllers.doc_ops import DocService
import csv
import io

doc_svc = DocService()


@shared_task(ignore_result=False, name='task_remind_interviews')
def interview_reminder():
    entries = Application.query.filter_by(stage=AppStatus.INTERVIEW_SET).all()
    sent = 0

    for app in entries:
        if not app.interview_at:
            continue
        diff = app.interview_at - datetime.now()
        if diff < timedelta(0) or diff > timedelta(days=1):
            continue

        msg = Message(
            subject=f'Interview: {app.student.user.name} for {app.job.role_label}',
            recipients=[app.student.user.email],
            body=(
                f'Hi {app.student.user.name},\n\n'
                f'Reminder: interview in <24 hours.\n'
                f'Role: {app.job.role_label}\n'
                f'Company: {app.job.company.user.name}\n'
                f'Date: {app.interview_at.strftime("%d %b %Y")}\n'
                f'Time: {app.interview_at.strftime("%I:%M %p")}\n'
                f'Venue: {app.meeting_venue}\n\n'
                f'Good luck!\nCareer Committee'
            )
        )
        mail.send(msg)
        sent += 1

    return {'message': f'{sent} reminders sent'}


@shared_task(ignore_result=False, name='task_deadline_reminder')
def deadline_reminder():
    now = datetime.now()
    soon = now + timedelta(days=1)
    drives = Job.query.filter(
        Job.phase == JobStatus.ACTIVE,
        Job.deadline >= now,
        Job.deadline <= soon
    ).all()
    if not drives:
        return {'message': 'No deadlines approaching'}

    sent = 0
    for student in User.query.filter_by(category=UserRole.STUDENT).all():
        profile = student.student_profile
        if profile is None or profile.is_blocked:
            continue
        applied_ids = {r.job_id for r in profile.applications}
        upcoming = [d for d in drives if d.id not in applied_ids]
        if not upcoming:
            continue

        lines = [f'Hi {student.name},\n',
                 f'Reminder: the following drives have deadlines within 24 hours:\n']
        for d in upcoming:
            lines.append(
                f'- {d.role_label} at {d.company.user.name} '
                f'(Deadline: {d.deadline.strftime("%d %b %Y %I:%M %p")})'
            )
        lines.append('\nApply now on the Placement Portal!\nCareer Committee')

        msg = Message(
            subject='Placement deadline reminder',
            recipients=[student.email],
            body='\n'.join(lines)
        )
        mail.send(msg)
        sent += 1

    return {'message': f'{sent} deadline reminders sent'}


@shared_task(ignore_result=False, name='task_monthly_placement_report')
def monthly_placement_report(company_id=None, admin_only=False):
    now = datetime.utcnow()
    month = now.month
    year = now.year
    label = now.strftime('%B %Y')

    if admin_only:
        path = doc_svc.admin_report(month, year)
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
        company = Company.query.get(company_id)
        if not company:
            raise LookupError('Company not found')
        path = doc_svc.company_report(company, month, year)
        msg = Message(
            subject=f'Report: {label}',
            recipients=[company.user.email],
            body=f'Monthly report for {label} attached.\n\nCareer Committee'
        )
        with open(path, 'rb') as f:
            msg.attach(f'report_{label}.pdf', 'application/pdf', f.read())
        mail.send(msg)
    else:
        for company in Company.query.filter_by(review_flag=ReviewStatus.CLEARED).all():
            path = doc_svc.company_report(company, month, year)
            msg = Message(
                subject=f'Report: {label}',
                recipients=[company.user.email],
                body=f'Monthly report for {label} attached.\n\nCareer Committee'
            )
            with open(path, 'rb') as f:
                msg.attach(f'report_{label}.pdf', 'application/pdf', f.read())
            mail.send(msg)

        path = doc_svc.admin_report(month, year)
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
    person = User.query.get(user_id)
    if not person:
        raise LookupError('Account not found')

    buf = io.StringIO()
    writer = csv.writer(buf)

    if role == UserRole.STUDENT.value:
        profile = person.student_profile
        writer.writerow(['Student ID', 'Company', 'Role', 'Apply Date', 'Stage', 'Interview Date', 'Joining Date', 'Salary', 'Remarks'])
        for app in profile.applications:
            writer.writerow([
                profile.id,
                app.job.company.user.name,
                app.job.role_label,
                app.registered_on.strftime('%d %b %Y'),
                app.stage.value,
                app.interview_at.strftime('%d %b %Y %H:%M') if app.interview_at else '',
                app.start_date.strftime('%d %b %Y') if app.stage == AppStatus.OFFER_ACCEPTED and app.start_date else '',
                app.compensation if app.stage == AppStatus.OFFER_ACCEPTED else '',
                app.remarks or ''
            ])
        filename = f'student_apps_{profile.id}.csv'
        subject = 'Application History Export'

    elif role == UserRole.COMPANY.value:
        org = person.company_profile
        writer.writerow(['App ID', 'Candidate', 'Role', 'Date', 'Stage', 'Salary', 'Start'])
        for posting in org.jobs:
            for app in posting.applications:
                writer.writerow([
                    app.id,
                    app.student.user.name,
                    posting.role_label,
                    app.registered_on.strftime('%d %b %Y'),
                    app.stage.value,
                    app.compensation or '',
                    app.start_date.strftime('%d %b %Y') if app.start_date else ''
                ])
        filename = f'company_apps_{org.id}.csv'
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
