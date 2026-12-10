"""Versioned, deliberately synthetic benchmark. No customer data is used."""
from .models import Candidate, Job, Label, Verdict

NAMES=['Aarav Shah','Meera Iyer','Kabir Singh','Ananya Rao','Rohan Das','Zoya Khan','Dev Patel','Isha Nair','Arjun Mehta','Sara Bose']
SKILL_SETS=[['python','fastapi','react','typescript','next.js','rag','llm integration'],['java','spring','sql'],['python','data analysis','sql'],['react','javascript','css'],['figma','ux research'],['python','django','aws'],['node.js','typescript','postgres'],['java','kotlin','android'],['python','machine learning','pandas'],['react','next.js','testing']]
ROLES=[['ai engineer','full-stack developer'],['backend engineer'],['data analyst'],['frontend developer'],['product designer'],['backend engineer'],['full-stack developer'],['android developer'],['ml engineer'],['frontend developer']]

def candidates():
    result=[]
    for i, name in enumerate(NAMES):
        result.append(Candidate(id=f'c{i+1}',name=name,degree='BCA' if i==0 else ('B.Tech' if i%2 else 'B.Sc'),graduation_year=2028 if i==0 else 2026+i%3,skills=SKILL_SETS[i],roles=ROLES[i],location='India',remote_required=i in (0,3),min_compensation=15000 if i==0 else 0,availability='part-time' if i==0 else 'full-time',work_authorization=['India'],dealbreakers=['paid only','part-time only'] if i==0 else [],projects=['Candidate matching RAG system'] if i==0 else []))
    return result

def jobs():
    base=[
      ('AI Intern','python,fastapi,rag','B.Tech','remote','US',25000,'part-time'), # degree / country edge
      ('Full Stack Intern','react,typescript,next.js','BCA','remote','India',30000,'part-time'),
      ('Research Intern','python,machine learning','BCA','remote','India',0,'part-time'), # unpaid edge
      ('Platform Intern','python,fastapi','BCA','remote','India',30000,'full-time'), # availability edge
      ('Applied AI Intern','python,llm integration','BCA','remote','India',30000,'part-time'),
      ('Data Analyst','sql,data analysis','B.Sc','hybrid','India',35000,'full-time'),
      ('Java Backend','java,spring,sql','B.Tech','hybrid','India',40000,'full-time'),
      ('Frontend Engineer','react,javascript,css','BCA','remote','India',30000,'full-time'),
      ('Product Designer','figma,ux research','B.Sc','remote','India',25000,'full-time'),
      ('Cloud Backend','python,django,aws','B.Tech','remote','India',45000,'full-time'),
    ]
    out=[]
    for i in range(30):
        title, skills, degree, arrangement, country, comp, hours=base[i%len(base)]
        out.append(Job(id=f'j{i+1}',company=['Northstar','Vertex','Orbit'][i%3],title=f'{title} {i//10+1}',required_skills=skills.split(','),preferred_skills=['communication'],accepted_degrees=[degree],graduation_years=[2028] if i==14 else None,arrangement=arrangement,countries=[country],compensation=comp,employment_type='internship' if 'Intern' in title else 'full-time',hours=hours,responsibilities=['Build reliable product features']))
    # Ambiguous benchmark record
    out[-1].accepted_degrees=None; out[-1].countries=None; out[-1].compensation=None; out[-1].hours='part-time'
    return out

def labels():
    cs=candidates(); js=jobs(); out=[]
    for c in cs:
      for j in js:
        overlap=len(set(c.skills)&set(j.required_skills)); eligible=Verdict.PASS
        if j.accepted_degrees and c.degree not in j.accepted_degrees: eligible=Verdict.FAIL
        elif j.countries and c.location not in j.countries: eligible=Verdict.FAIL
        elif c.min_compensation and (j.compensation is None or j.compensation<c.min_compensation): eligible=Verdict.FAIL if j.compensation is not None else Verdict.UNKNOWN
        elif c.availability=='part-time' and j.hours=='full-time': eligible=Verdict.FAIL
        elif not j.accepted_degrees or not j.countries: eligible=Verdict.UNKNOWN
        relevance=3 if overlap>=2 else 2 if overlap else 0
        out.append(Label(candidate_id=c.id,job_id=j.id,eligibility=eligible,relevance=relevance,note='Synthetic curated benchmark label'))
    return out
