from models import (
    Student, Company, Job, JobStatus, Application,
    Hire, ReviewStatus, db, AppStatus
)
from cache import fetch_cached as cache_get, store_cached as cache_set, drop_cache as cache_delete


def _missing(label, ident):
    raise LookupError(f'{label} #{ident} not found')


def _total(model):
    return model.query.count()


def _sum_if(column):
    return db.session.query(db.func.sum(column)).scalar() or 0



def _count_join(model_a, model_b, join_on, extra_filter=None):
    q = db.session.query(db.func.count(model_a.id)).join(model_b, join_on)
    if extra_filter is not None:
        q = q.filter(extra_filter)
    return q.scalar()


class StatsService:

    def overview(self):
        # admin dashboard stats — cached for 15 minutes since data doesn't
        # change frequently enough to warrant a fresh query every page load
        cached = cache_get('stats:admin')
        if cached is not None:
            return cached

        ts = _total(Student)
        tbs = Student.query.filter_by(is_blocked=True).count()
        tf = _total(Company)
        tbf = Company.query.filter_by(is_blocked=True).count()
        cf = Company.query.filter_by(review_flag=ReviewStatus.CLEARED).count()
        tp = _total(Job)
        open_slots = _sum_if(Job.slot_limit)
        dp = Job.query.filter_by(phase=JobStatus.DECLINED).count()
        ta = _total(Application)
        ra = Application.query.filter_by(stage=AppStatus.REFUSED).count()
        ia = Application.query.filter_by(stage=AppStatus.APPLIED).count()
        tpl = _total(Hire)
        avg_sal = db.session.query(
            db.func.avg(Hire.compensation)
        ).scalar()
        top_sal = Hire.query.order_by(
            Hire.compensation.desc()
        ).first()

        # compute "in process" as total minus refused minus applied
        # this gives a rough sense of how many are actively being processed
        result = {
            'message': 'Admin Dashboard',
            'candidateData': {
                'total': ts,
                'blacklisted': tbs,
                'active': ts - tbs
            },
            'employerData': {
                'total': tf,
                'blacklisted': tbf,
                'active': cf
            },
            'jobData': {
                'total': tp,
                'rejected': dp,
                'open': open_slots,
            },
            'applicationData': {
                'total': ta,
                'applied': ia,
                'in_process': ta - ra - ia
            },
            'placementData': {
                'total': tpl,
                'avg_salary': round(float(avg_sal), 2) if avg_sal else 0,
                'highest_salary': top_sal.compensation if top_sal else 0
            }
        }
        cache_set('stats:admin', result, 900)
        return result

    def per_job(self, oid):
        job = Job.query.get(oid)
        if job is None:
            _missing('Job', oid)

        total = Application.query.filter_by(job_id=oid).count()
        accepted = Application.query.filter_by(
            job_id=oid, stage=AppStatus.OFFER_ACCEPTED
        ).count()
        hired = Hire.query.filter_by(job_id=oid).count()

        return {
            'total_applications': total,
            'accepted_applications': accepted,
            'total_placements': hired
        }


    def per_company(self, company_id):
        key = "stats:company:" + str(company_id)
        cached = cache_get(key)
        if cached is not None:
            return cached

        company = Company.query.get(company_id)
        if company is None:
            _missing('Company', company_id)

        total_jobs = Job.query.filter_by(company_id=company_id).count()
        total_apps = _count_join(
            Application, Job,
            Application.job_id == Job.id,
            Job.company_id == company_id
        )
        shortlisted = _count_join(
            Application, Job,
            Application.job_id == Job.id,
            db.and_(
                Job.company_id == company_id,
                Application.stage == AppStatus.SHORTLISTED
            )
        )
        placements = Hire.query.filter_by(
            company_id=company_id
        ).count()

        result = {
            'total_jobs': total_jobs,
            'total_applications': total_apps,
            'shortlisted_count': shortlisted,
            'placements_count': placements
        }
        cache_set(key, result, 900)
        return result
