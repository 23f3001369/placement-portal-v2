import os
from fpdf import FPDF
from datetime import datetime, date
import calendar
from models import Application, Hire, Company, ReviewStatus, Job, JobStatus

PDF_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    'static', 'pdfs'
)
RPT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    'static', 'reports'
)

PDF_STORAGE = PDF_DIR


# not currently used but keeping for potential future plain-text exports
def _sanitize(text):
    return text.replace('\n', ' ').strip()


def _heading(pdf, text, size=20, style='B'):
    pdf.set_font('Helvetica', style, size)
    pdf.cell(0, 12, text, new_x='LMARGIN', new_y='NEXT', align='C')
    pdf.ln(4)


def _body_text(pdf, row):
    pdf.set_font('Helvetica', '', 11)
    pdf.cell(0, 8, row, new_x='LMARGIN', new_y='NEXT')


def _bold_line(pdf, row):
    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(0, 8, row, new_x='LMARGIN', new_y='NEXT')


class DocService:

    def build_offer(self, req):
        os.makedirs(PDF_DIR, exist_ok=True)
        pdf = FPDF()
        pdf.add_page()

        company_name = req.job.company.user.name
        student_name = req.student.user.name
        role = req.job.role_label
        salary = req.compensation
        start = req.start_date.strftime('%d %b %Y') if req.start_date else 'TBD'

        _heading(pdf, company_name, 20)
        _heading(pdf, "OFFER LETTER", 14)
        _body_text(pdf, f'Date: {datetime.now().strftime("%d %b %Y")}')
        _body_text(pdf, f'Ref: APP-{req.id:04d}')
        pdf.ln(4)
        _body_text(pdf, f'Dear {student_name},')
        pdf.ln(2)

        pdf.set_font('Helvetica', '', 11)
        pdf.multi_cell(0, 8,
            f'We are delighted to offer you the {role} position at {company_name}. '
            f'Annual CTC: Rs. {salary:,}. '
            f'Expected start: {start}.'
        )
        pdf.ln(4)
        _body_text(pdf, 'We look forward to welcoming you.')
        pdf.ln(8)
        _body_text(pdf, 'Best Regards,')
        _body_text(pdf, f'{company_name} HR')

        fname = f'offer_app_{req.id}.pdf'
        pdf.output(os.path.join(PDF_DIR, fname))
        return fname

    def build_contract(self, record):
        os.makedirs(PDF_DIR, exist_ok=True)
        pdf = FPDF()
        pdf.add_page()

        company_name = record.company.user.name
        student_name = record.student.user.name
        role = record.role_label
        salary = record.compensation
        start = record.start_date.strftime('%d %b %Y') if record.start_date else 'TBD'

        _heading(pdf, 'CAREER PORTAL', 20)
        _heading(pdf, 'EMPLOYMENT CONFIRMATION', 14)
        _body_text(pdf, f'Date: {datetime.now().strftime("%d %b %Y")}')
        _body_text(pdf, f'Record: HIRE-{record.id:04d}')
        pdf.ln(4)
        _body_text(
            pdf,
            f'This confirms that {student_name} has been hired by {company_name}.'
        )
        pdf.ln(2)
        _bold_line(pdf, 'Details:')
        _body_text(pdf, f'Role: {role}')
        _body_text(pdf, f'Employer: {company_name}')
        _body_text(pdf, f'Salary: Rs. {salary:,}/year')
        _body_text(pdf, f'Start: {start}')
        pdf.ln(8)
        _body_text(pdf, 'Congratulations!')
        pdf.ln(4)
        _body_text(pdf, 'Placement Cell')

        fname = f'hire_contract_{record.id}.pdf'
        pdf.output(os.path.join(PDF_DIR, fname))
        return fname

    def company_report(self, company, month, year):
        os.makedirs(RPT_DIR, exist_ok=True)

        start = date(year, month, 1)
        end = date(year, month, calendar.monthrange(year, month)[1])
        label = date(year, month, 1).strftime('%B %Y')
        company_name = company.user.name

        # collect all applications and hirings within the month
        apps_month = [
            a for v in company.jobs
            for a in v.applications
            if start <= a.registered_on.date() <= end
        ]
        hires_month = [
            p for p in company.hires
            if start <= p.confirmed_on.date() <= end
        ]

        # group applications by current stage for breakdown
        tally = {}
        for a in apps_month:
            stage_label = a.stage.value
            tally[stage_label] = tally.get(stage_label, 0) + 1

        avg_sal = (
            sum(p.compensation for p in hires_month) / len(hires_month)
            if hires_month else 0
        )

        pdf = FPDF()
        pdf.add_page()

        _heading(pdf, company_name, 18)
        _heading(pdf, f'Hiring Report - {label}', 13)
        _body_text(pdf, f'Generated: {datetime.now().strftime("%d %b %Y")}')
        pdf.ln(4)

        _bold_line(pdf, 'Applications')
        _body_text(pdf, f'Total: {len(apps_month)}')
        for k, v in tally.items():
            _body_text(
                pdf,
                f'  {k.replace("_", " ").title()}: {v}'
            )
        pdf.ln(4)

        _bold_line(pdf, 'Hirings')
        _body_text(pdf, f'Total: {len(hires_month)}')
        _body_text(pdf, f'Avg Salary: Rs. {avg_sal:,.0f}')
        if hires_month:
            pdf.ln(2)
            _bold_line(pdf, 'Hired:')
            for p in hires_month:
                _body_text(
                    pdf,
                    f'- {p.student.user.name} | {p.role_label} | '
                    f'Rs. {p.compensation:,} | '
                    f'Joining: {p.start_date.strftime("%d %b %Y")}'
                )

        fname = f'company_report_{company.id}_{month}_{year}.pdf'
        pdf.output(os.path.join(RPT_DIR, fname))
        return os.path.join(RPT_DIR, fname)


    def admin_report(self, month, year):
        os.makedirs(RPT_DIR, exist_ok=True)

        start = date(year, month, 1)
        end = date(year, month, calendar.monthrange(year, month)[1])
        label = date(year, month, 1).strftime('%B %Y')

        apps = Application.query.filter(
            Application.registered_on >= start,
            Application.registered_on <= end
        ).all()
        hires = Hire.query.filter(
            Hire.confirmed_on >= start,
            Hire.confirmed_on <= end
        ).all()
        # drives posted this month that are past pending review
        # (i.e. approved/rejected/frozen — any final state)
        drives = Job.query.filter(
            Job.posted >= start,
            Job.posted <= end,
            Job.phase != JobStatus.PENDING_REVIEW
        ).all()

        avg_sal = (
            sum(p.compensation for p in hires) / len(hires) if hires else 0
        )
        active_companies = Company.query.filter_by(
            review_flag=ReviewStatus.CLEARED
        ).all()

        pdf = FPDF()
        pdf.add_page()

        _heading(pdf, "CAREER PORTAL", 18)
        _heading(pdf, f'Monthly Report: {label}', 13)
        _body_text(pdf, f'Generated: {datetime.now().strftime("%d %b %Y")}')
        pdf.ln(4)

        _bold_line(pdf, 'Overall')
        _body_text(pdf, f'Drives Conducted: {len(drives)}')
        _body_text(pdf, f'Applications: {len(apps)}')
        _body_text(pdf, f'Hirings: {len(hires)}')
        _body_text(pdf, f'Avg Salary: Rs. {avg_sal:,.0f}')
        _body_text(pdf, f'Active Companies: {len(active_companies)}')
        pdf.ln(4)

        _bold_line(pdf, 'Company Breakdown')
        for company_entity in active_companies:
            f_apps = [a for a in apps if a.job.company_id == company_entity.id]
            f_hires = [p for p in hires if p.company_id == company_entity.id]
            f_avg = (
                sum(p.compensation for p in f_hires) / len(f_hires)
                if f_hires else 0
            )
            pdf.ln(2)
            _bold_line(pdf, company_entity.user.name)
            _body_text(
                pdf,
                f'Apps: {len(f_apps)} | Hires: {len(f_hires)} | '
                f'Avg Salary: Rs. {f_avg:.2f}'
            )

        fname = f'admin_report_{month}_{year}.pdf'
        pdf.output(os.path.join(RPT_DIR, fname))
        return os.path.join(RPT_DIR, fname)
