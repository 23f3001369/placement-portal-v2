from models import Candidate, Account, db
from cache import cache_get, cache_set, cache_delete
import os


class CandidateService:
    def get_all(self):
        data = cache_get('candidates:list')
        if data:
            return data

        candidates = Candidate.query.with_entities(
            Candidate.id,
            Account.name.label('name'),
            Candidate.gpa,
            Candidate.department,
            Candidate.is_suspended
        ).join(Account).all()

        result = {'candidateData': [{
            'id': c.id,
            'name': c.name,
            'gpa': c.gpa,
            'department': c.department,
            'isSuspended': c.is_suspended
        } for c in candidates]}
        if candidates:
            cache_set('candidates:list', result, 900)
        return result

    def get_by_id(self, id):
        candidate = Candidate.query.get(id)

        if not candidate:
            raise LookupError(f'Candidate with id:{id} not found')

        hiring_data = None
        if candidate.hiring:
            hiring_data = {
                'company_name': candidate.hiring.employer.account.name,
                'job_title': candidate.hiring.job_title,
                'salary': candidate.hiring.salary,
                'joining_date': candidate.hiring.joining_date.isoformat() if candidate.hiring.joining_date else None
            }

        return {
            'id': candidate.id,
            'name': candidate.account.name,
            'email': candidate.account.email,
            'gpa': candidate.gpa,
            'department': candidate.department,
            'grad_year': candidate.grad_year,
            'skills': candidate.skills,
            'resume_file': candidate.resume_file,
            'is_suspended': candidate.is_suspended,
            'hiring': hiring_data
        }

    def toggle_suspension(self, id, is_suspended: bool):
        candidate = Candidate.query.get(id)

        if not candidate:
            raise LookupError(f'Candidate with id:{id} not found')

        candidate.is_suspended = is_suspended
        db.session.commit()
        cache_delete('candidates:list')
        return {'id': candidate.id, 'is_suspended': candidate.is_suspended}

    def update_details(self, id, data, resume_file=None):
        candidate = Candidate.query.get(id)

        if not candidate:
            raise LookupError(f'Candidate with id: {id} not found')
        if candidate.is_suspended:
            raise RuntimeError('Cant update suspended candidate')

        if 'skills' in data:
            candidate.skills = data['skills']
        if 'gpa' in data:
            candidate.gpa = float(data['gpa'])
        if resume_file:
            resume_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'resume')
            os.makedirs(resume_dir, exist_ok=True)
            filename = f'resume_candidate_{id}.pdf'
            resume_file.save(os.path.join(resume_dir, filename))
            candidate.resume_file = filename

        db.session.commit()

        return {'updated_data': data}
