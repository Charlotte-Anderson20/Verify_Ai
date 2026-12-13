import uuid,csv,io
from fastapi import APIRouter,Depends,HTTPException,Response
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.core.db import get_db
from app.core.security import current_user
from app.models.tables import User,Verification,Claim,Evidence,Comment,SourceChunk,Source
from app.schemas.api import VerifyIn,EditReportIn,CommentIn
from app.services.ai import extract_claims,assess,AIUnavailable
from app.services.rag import retrieve
router=APIRouter(prefix='/api',tags=['verification'])
def detail(db,v):
    claims=db.query(Claim).filter_by(verification_id=v.id).all(); result=[]
    for c in claims:
        ev=db.query(Evidence).filter_by(claim_id=c.id).all()
        result.append({'id':str(c.id),'claim_text':c.claim_text,'verdict':c.reviewer_verdict or c.verdict,'original_verdict':c.verdict,'confidence':c.confidence,'explanation':c.reviewer_note or c.explanation,'evidence':[{'quote':e.quote,'source_title':e.source_title,'source_url':e.source_url,'relevance':e.relevance} for e in ev]})
    comments=db.query(Comment).filter_by(verification_id=v.id).order_by(Comment.created_at.asc()).all()
    return {'id':str(v.id),'title':v.title,'answer_text':v.answer_text,'status':v.status,'is_saved':v.is_saved,'created_at':v.created_at.isoformat(),'claims':result,'comments':[{'id':str(c.id),'body':c.body,'user_id':str(c.user_id),'created_at':c.created_at.isoformat()} for c in comments]}
@router.post('/verifications')
def create(data:VerifyIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    v=Verification(owner_id=user.id,title=data.title.strip(),answer_text=data.answer_text,status='processing'); db.add(v); db.commit(); db.refresh(v)
    try:
        claims=extract_claims(data.answer_text)
        if not claims: raise HTTPException(422,'No independently verifiable factual claims were found')
        for claim_text in claims:
            retrieved=retrieve(db,user.id,claim_text,5)
            assessment=assess(claim_text,retrieved)
            c=Claim(verification_id=v.id,claim_text=claim_text,verdict=assessment['verdict'],confidence=assessment['confidence'],explanation=assessment['explanation']); db.add(c); db.flush()
            for idx in assessment['evidence_indices']:
                item=retrieved[idx-1]
                db.add(Evidence(claim_id=c.id,chunk_id=item['id'],quote=item['content'][:1600],source_title=item['title'],source_url=item['source_url'],relevance=float(item['score'] or 0)))
        v.status='completed'; db.commit()
    except AIUnavailable as exc:
        db.rollback(); v=db.get(Verification,v.id); v.status='failed'; db.commit(); raise HTTPException(503,str(exc))
    except HTTPException:
        db.rollback(); v=db.get(Verification,v.id); v.status='failed'; db.commit(); raise
    except Exception as exc:
        db.rollback(); v=db.get(Verification,v.id); v.status='failed'; db.commit(); raise HTTPException(502,f'Verification failed: {str(exc)[:180]}')
    return detail(db,v)
@router.get('/verifications')
def list_reports(q:str|None=None,status:str|None=None,saved:bool|None=None,user:User=Depends(current_user),db:Session=Depends(get_db)):
    query=db.query(Verification).filter_by(owner_id=user.id)
    if q: query=query.filter(or_(Verification.title.ilike(f'%{q[:100]}%'),Verification.answer_text.ilike(f'%{q[:100]}%')))
    if status: query=query.filter_by(status=status)
    if saved is not None: query=query.filter_by(is_saved=saved)
    return [{'id':str(v.id),'title':v.title,'status':v.status,'is_saved':v.is_saved,'created_at':v.created_at.isoformat(),'claim_count':db.query(Claim).filter_by(verification_id=v.id).count()} for v in query.order_by(Verification.created_at.desc()).limit(200).all()]
@router.get('/verifications/{report_id}')
def get_report(report_id:uuid.UUID,user:User=Depends(current_user),db:Session=Depends(get_db)):
    v=db.query(Verification).filter_by(id=report_id,owner_id=user.id).first()
    if not v: raise HTTPException(404,'Report not found')
    return detail(db,v)
@router.patch('/verifications/{report_id}')
def edit_report(report_id:uuid.UUID,data:EditReportIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    v=db.query(Verification).filter_by(id=report_id,owner_id=user.id).first()
    if not v: raise HTTPException(404,'Report not found')
    if data.title is not None:v.title=data.title.strip()
    if data.is_saved is not None:v.is_saved=data.is_saved
    db.commit(); return detail(db,v)
@router.delete('/verifications/{report_id}')
def delete_report(report_id:uuid.UUID,user:User=Depends(current_user),db:Session=Depends(get_db)):
    v=db.query(Verification).filter_by(id=report_id,owner_id=user.id).first()
    if not v: raise HTTPException(404,'Report not found')
    db.delete(v); db.commit(); return {'deleted':True}
@router.post('/verifications/{report_id}/comments')
def add_comment(report_id:uuid.UUID,data:CommentIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    v=db.query(Verification).filter_by(id=report_id,owner_id=user.id).first()
    if not v: raise HTTPException(404,'Report not found')
    c=Comment(verification_id=v.id,user_id=user.id,body=data.body.strip());db.add(c);db.commit();return {'id':str(c.id),'body':c.body}
@router.post('/verifications/compare')
def compare(ids:list[uuid.UUID],user:User=Depends(current_user),db:Session=Depends(get_db)):
    if not 2<=len(ids)<=5: raise HTTPException(422,'Compare between 2 and 5 reports')
    reports=db.query(Verification).filter(Verification.id.in_(ids),Verification.owner_id==user.id).all()
    return [detail(db,v) for v in reports]
@router.get('/exports/{report_id}.csv')
def export_csv(report_id:uuid.UUID,user:User=Depends(current_user),db:Session=Depends(get_db)):
    v=db.query(Verification).filter_by(id=report_id,owner_id=user.id).first()
    if not v: raise HTTPException(404,'Report not found')
    buf=io.StringIO(); w=csv.writer(buf);w.writerow(['Claim','Verdict','Confidence','Explanation','Evidence','Source'])
    for c in db.query(Claim).filter_by(verification_id=v.id).all():
        for e in db.query(Evidence).filter_by(claim_id=c.id).all():w.writerow([c.claim_text,c.reviewer_verdict or c.verdict,c.confidence,c.reviewer_note or c.explanation,e.quote,e.source_url or e.source_title])
        if not db.query(Evidence).filter_by(claim_id=c.id).first():w.writerow([c.claim_text,c.verdict,c.confidence,c.explanation,'',''])
    return Response(buf.getvalue(),media_type='text/csv',headers={'Content-Disposition':f'attachment; filename="verifyai-{v.id}.csv"'})
