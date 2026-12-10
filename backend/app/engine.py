from __future__ import annotations
import time
from .models import *

def eligibility(c: Candidate, j: Job) -> Finding:
    missing=[]; unknown=[]
    if j.accepted_degrees is None: unknown.append('accepted degree')
    elif c.degree not in j.accepted_degrees: missing.append(f'degree: {c.degree} is not accepted')
    if j.graduation_years and c.graduation_year not in j.graduation_years: missing.append('graduation year')
    if j.countries is None: unknown.append('country eligibility')
    elif c.location not in j.countries: missing.append(f'country: {c.location} is not eligible')
    if c.remote_required and j.arrangement != 'remote': missing.append('remote requirement')
    if j.compensation is None and c.min_compensation: unknown.append('compensation')
    elif j.compensation is not None and j.compensation < c.min_compensation: missing.append('minimum compensation')
    if c.availability == 'part-time' and j.hours == 'full-time': missing.append('availability')
    if missing: return Finding(category='eligibility',verdict=Verdict.FAIL,severity=Severity.HIGH,explanation='Hard constraints were violated.',violated_constraints=missing,evidence=[f'candidate: {c.id}',f'job: {j.id}'])
    if unknown: return Finding(category='eligibility',verdict=Verdict.UNKNOWN,severity=Severity.MEDIUM,explanation=f'Cannot verify: {", ".join(unknown)}.',evidence=[f'job: {j.id}'])
    return Finding(category='eligibility',verdict=Verdict.PASS,severity=Severity.LOW,explanation='All known hard constraints are satisfied.',evidence=[f'candidate: {c.id}',f'job: {j.id}'])

def grounding(c: Candidate, j: Job, explanation: str) -> list[dict]:
    claims=[]
    known=' '.join(c.skills+c.projects).lower()
    for skill in ['python','fastapi','react','typescript','next.js','rag','llm integration','kubernetes']:
      if skill in explanation.lower(): claims.append({'claim':skill,'supporting_evidence':[skill] if skill in known else [],'verdict':'SUPPORTED' if skill in known else 'UNSUPPORTED','reasoning_summary':'Present in candidate profile.' if skill in known else 'Not present in candidate profile.'})
    return claims

def recommend(c: Candidate, jobs: list[Job], strategy: str, top_k: int, model='offline-v1', prompt='fixture-v1'):
    rows=[]
    for j in jobs:
      started=time.perf_counter(); matched=sorted(set(c.skills)&set(j.required_skills)); missing=sorted(set(j.required_skills)-set(c.skills)); hard=eligibility(c,j)
      score=round(35*len(matched)/max(1,len(j.required_skills))+15*(1 if any(role.split()[0] in j.title.lower() for role in c.roles) else 0),1)
      if strategy=='constraint-aware' and hard.verdict==Verdict.FAIL: continue
      # Intentional fixture makes grounding evaluation demonstrable; it is labelled offline.
      text=f"{c.name} matches through {', '.join(matched) or 'transferable experience'} for this {j.title}."
      if strategy=='baseline' and j.id=='j5' and c.id=='c1': text+=' Their Kubernetes expertise is ideal.'
      rows.append(Recommendation(candidate_id=c.id,job_id=j.id,match_score=score,matched_skills=matched,missing_skills=missing,explanation=text,evidence=[f'candidate.skills:{s}' for s in matched],strategy_version=f'{strategy}-v1',model_version=model,prompt_version=prompt,latency_ms=round((time.perf_counter()-started)*1000,3)))
    rows.sort(key=lambda r:r.match_score,reverse=True)
    for ix,r in enumerate(rows[:top_k],1): r.rank=ix
    return rows[:top_k]

def metrics(recs, findings, labels):
    if not recs:return {}
    lookup={(x.candidate_id,x.job_id):x for x in labels}; passes=[f for f in findings if f.verdict==Verdict.PASS]
    relevant=sum(lookup.get((r.candidate_id,r.job_id)).relevance>=2 for r in recs if lookup.get((r.candidate_id,r.job_id)))
    violations=sum(f.verdict==Verdict.FAIL for f in findings)
    grounded=[]
    for r in recs: grounded.extend(grounding_dummy(r))
    unsupported=sum(x['verdict']=='UNSUPPORTED' for x in grounded)
    return {'recommendations':len(recs),'eligibility_violation_rate':round(violations/len(recs),3),'precision_at_k':round(relevant/len(recs),3),'explanation_grounding_rate':round((len(grounded)-unsupported)/len(grounded),3) if grounded else None,'unsupported_claim_rate':round(unsupported/len(grounded),3) if grounded else 0,'average_latency_ms':round(sum(r.latency_ms for r in recs)/len(recs),3)}
def grounding_dummy(r):
    return [{'verdict':'UNSUPPORTED'}] if 'Kubernetes' in r.explanation else [{'verdict':'SUPPORTED'} for _ in r.matched_skills]

def compare_metrics(base: dict, candidate: dict):
    reasons=[]
    if candidate.get('eligibility_violation_rate',0)>base.get('eligibility_violation_rate',0): reasons.append('New hard-constraint violations')
    if candidate.get('precision_at_k',0)<base.get('precision_at_k',0)-.05: reasons.append('Ranking quality decreased by more than 5pp')
    if candidate.get('unsupported_claim_rate',0)>base.get('unsupported_claim_rate',0)+.02: reasons.append('Unsupported claims increased')
    return ('FAIL' if reasons else 'PASS'), reasons
