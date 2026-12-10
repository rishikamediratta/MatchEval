from app.dataset import candidates,jobs,labels
from app.engine import eligibility, grounding, recommend, metrics, compare_metrics
from app.models import Verdict

def test_degree_and_country_and_compensation_are_hard_constraints():
    c=candidates()[0]
    assert eligibility(c,jobs()[0]).verdict == Verdict.FAIL # BCA / India vs B.Tech / US
    assert eligibility(c,jobs()[2]).verdict == Verdict.FAIL # unpaid
    assert eligibility(c,jobs()[3]).verdict == Verdict.FAIL # full-time availability

def test_missing_data_is_unknown():
    assert eligibility(candidates()[0],jobs()[-1]).verdict == Verdict.UNKNOWN

def test_constraint_strategy_filters_failed_jobs():
    c=candidates()[0]; out=recommend(c,jobs(),'constraint-aware',10)
    assert all(eligibility(c,next(j for j in jobs() if j.id==r.job_id)).verdict != Verdict.FAIL for r in out)

def test_fixture_hallucination_is_detected():
    c=candidates()[0]; j=jobs()[4]; explanation='Their Kubernetes expertise is ideal.'
    assert grounding(c,j,explanation)[0]['verdict'] == 'UNSUPPORTED'

def test_metrics_and_regression_thresholds():
    c=candidates()[0]; recs=recommend(c,jobs(),'baseline',3); findings=[eligibility(c,next(j for j in jobs() if j.id==r.job_id)) for r in recs]
    actual=metrics(recs,findings,labels()); assert 'precision_at_k' in actual
    verdict,reasons=compare_metrics({'eligibility_violation_rate':0,'precision_at_k':1,'unsupported_claim_rate':0},{'eligibility_violation_rate':.1,'precision_at_k':.8,'unsupported_claim_rate':.1})
    assert verdict == 'FAIL' and reasons
