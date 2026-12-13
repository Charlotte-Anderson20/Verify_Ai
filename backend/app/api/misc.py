from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.security import current_user,reviewer
from app.models.tables import User,Verification,Claim,ReviewAudit
from app.schemas.api import ReviewIn
router=APIRouter(prefix='/api',tags=['analytics and review'])
@router.get('/analytics')
def analytics(user:User=Depends(current_user),db:Session=Depends(get_db)):
    reports=db.query(Verification).filter_by(owner_id=user.id).all(); ids=[v.id for v in reports]
    claims=db.query(Claim).filter(Claim.verification_id.in_(ids)).all() if ids else []
    counts={k:sum(1 for c in claims if (c.reviewer_verdict or c.verdict)==k) for k in ['supported','partially_supported','unsupported','contradicted']}
    return {'total_reports':len(reports),'total_claims':len(claims),'saved_reports':sum(v.is_saved for v in reports),'verdicts':counts,'average_confidence':round(sum(c.confidence for c in claims)/len(claims),3) if claims else 0}
@router.get('/reviews/queue')
def queue(user:User=Depends(reviewer),db:Session=Depends(get_db)):
    claims=db.query(Claim).join(Verification).filter(Claim.reviewer_verdict.is_(None)).order_by(Verification.created_at.desc()).limit(100).all()
    return [{'id':str(c.id),'claim_text':c.claim_text,'verdict':c.verdict,'confidence':c.confidence,'verification_id':str(c.verification_id)} for c in claims]
@router.patch('/reviews/claims/{claim_id}')
def review(claim_id:str,data:ReviewIn,user:User=Depends(reviewer),db:Session=Depends(get_db)):
    c=db.get(Claim,claim_id)
    if not c:raise HTTPException(404,'Claim not found')
    db.add(ReviewAudit(claim_id=c.id,reviewer_id=user.id,old_verdict=c.reviewer_verdict or c.verdict,new_verdict=data.verdict,note=data.note))
    c.reviewer_verdict=data.verdict;c.reviewer_note=data.note;db.commit()
    return {'id':str(c.id),'verdict':c.reviewer_verdict}
