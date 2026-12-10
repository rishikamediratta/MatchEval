from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .dataset import candidates,jobs,labels
from .models import RunRequest
from .engine import eligibility,recommend,metrics,grounding,compare_metrics
from .store import save,list_runs,get_run
import json
app=FastAPI(title='MatchEval API',version='0.1.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:3000'],allow_methods=['*'],allow_headers=['*'])
@app.get('/health')
def health(): return {'status':'healthy','mode':'offline','dataset_version':'synthetic-v1'}
@app.get('/api/candidates')
def api_candidates(): return candidates()
@app.get('/api/jobs')
def api_jobs(): return jobs()
@app.get('/api/strategies')
def strategies(): return [{'id':'baseline','name':'Baseline keyword matching'},{'id':'constraint-aware','name':'Constraint-aware matching'}]
@app.post('/api/evaluations/run')
def run(req:RunRequest):
 cs=[c for c in candidates() if not req.candidate_id or c.id==req.candidate_id]
 if req.candidate_id and not cs: raise HTTPException(404,'Candidate not found')
 recs=[]; findings=[]; ground=[]
 for c in cs:
  batch=recommend(c,jobs(),req.strategy,req.top_k,req.model_version,req.prompt_version); recs+=batch
  for r in batch:
   j=next(x for x in jobs() if x.id==r.job_id); findings.append(eligibility(c,j)); ground += grounding(c,j,r.explanation)
 benchmark=labels(); m=metrics(recs,findings,benchmark)
 eligible_relevant=[x for x in benchmark if x.candidate_id in {c.id for c in cs} and x.eligibility.value=='PASS' and x.relevance>=2]
 returned={(r.candidate_id,r.job_id) for r in recs}
 m['false_rejection_rate']=round(sum((x.candidate_id,x.job_id) not in returned for x in eligible_relevant)/len(eligible_relevant),3) if eligible_relevant else None
 m['grounding_claims']=len(ground)
 payload={'config':req.model_dump(),'recommendations':[x.model_dump() for x in recs],'findings':[x.model_dump() for x in findings],'grounding':ground,'metrics':m}
 rid,created=save(req.strategy,payload); return {'id':rid,'created_at':created,'status':'completed','metrics':m}
@app.get('/api/evaluations')
def evaluations():
 return [{'id':r['id'],'strategy':r['strategy'],'created_at':r['created_at'],'status':r['status'],'metrics':json.loads(r['payload'])['metrics']} for r in list_runs()]
@app.get('/api/evaluations/{run_id}')
def evaluation(run_id:str):
 r=get_run(run_id)
 if not r: raise HTTPException(404,'Run not found')
 return {'id':r['id'],'strategy':r['strategy'],'created_at':r['created_at'],'status':r['status'],**json.loads(r['payload'])}
@app.get('/api/evaluations/{run_id}/status')
def status(run_id:str):
 r=get_run(run_id)
 if not r: raise HTTPException(404,'Run not found')
 return {'id':run_id,'status':r['status']}
@app.get('/api/evaluations/{run_id}/failures')
def failures(run_id:str):
 data=evaluation(run_id); return [f for f in data['findings'] if f['verdict']!='PASS']
@app.post('/api/evaluations/compare')
def compare(body:dict):
 a=evaluation(body.get('baseline_run_id')); b=evaluation(body.get('candidate_run_id')); verdict,reasons=compare_metrics(a['metrics'],b['metrics']); return {'verdict':verdict,'reasons':reasons,'baseline':a['metrics'],'candidate':b['metrics']}
@app.get('/api/evaluations/{run_id}/export')
def export(run_id:str): return JSONResponse(evaluation(run_id),headers={'Content-Disposition':f'attachment; filename={run_id}.json'})
