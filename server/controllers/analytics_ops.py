from models import (
    Seeker, Firm, Opportunity, OpportunityPhase, Request,
    Confirmation, ReviewMark, db, RequestStage
)
from cache import fetch_cached as cache_get, store_cached as cache_set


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


class MetricCollector:

    def overview(self):
        cached = cache_get('stats:admin')
        if cached is not None:
            return cached

        ts = _total(Seeker)
        tbs = Seeker.query.filter_by(is_blocked=True).count()
        tf = _total(Firm)
        tbf = Firm.query.filter_by(is_blocked=True).count()
        cf = Firm.query.filter_by(review_flag=ReviewMark.CLEARED).count()
        tp = _total(Opportunity)
        open_slots = _sum_if(Opportunity.slot_limit)
        dp = Opportunity.query.filter_by(phase=OpportunityPhase.DECLINED).count()
        ta = _total(Request)
        ra = Request.query.filter_by(stage=RequestStage.REFUSED).count()
        ia = Request.query.filter_by(stage=RequestStage.REGISTERED).count()
        tpl = _total(Confirmation)
        avg_sal = db.session.query(
            db.func.avg(Confirmation.compensation)
        ).scalar()
        top_sal = Confirmation.query.order_by(
            Confirmation.compensation.desc()
        ).first()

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

    def per_posting(self, oid):
        posting = Opportunity.query.get(oid)
        if posting is None:
            _missing('Posting', oid)

        total = Request.query.filter_by(opportunity_id=oid).count()
        accepted = Request.query.filter_by(
            opportunity_id=oid, stage=RequestStage.OFFER_ACCEPTED
        ).count()
        hired = Confirmation.query.filter_by(opportunity_id=oid).count()

        return {
            'total_applications': total,
            'accepted_applications': accepted,
            'total_placements': hired
        }

    def per_sponsor(self, sponsor_id):
        key = f'stats:sponsor:{sponsor_id}'
        cached = cache_get(key)
        if cached is not None:
            return cached

        org = Firm.query.get(sponsor_id)
        if org is None:
            _missing('Firm', sponsor_id)

        total_postings = Opportunity.query.filter_by(firm_id=sponsor_id).count()
        total_apps = _count_join(
            Request, Opportunity,
            Request.opportunity_id == Opportunity.id,
            Opportunity.firm_id == sponsor_id
        )
        shortlisted = _count_join(
            Request, Opportunity,
            Request.opportunity_id == Opportunity.id,
            db.and_(
                Opportunity.firm_id == sponsor_id,
                Request.stage == RequestStage.SHORTLISTED
            )
        )
        placements = Confirmation.query.filter_by(
            sponsor_id=sponsor_id
        ).count()

        result = {
            'total_jobs': total_postings,
            'total_applications': total_apps,
            'shortlisted_count': shortlisted,
            'placements_count': placements
        }
        cache_set(key, result, 900)
        return result
