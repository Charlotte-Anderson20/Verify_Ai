import ipaddress,socket
from urllib.parse import urlparse
import httpx,fitz
from fastapi import APIRouter,Depends,UploadFile,File,HTTPException
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.security import current_user
from app.core.config import settings
from app.models.tables import User,Source
from app.schemas.api import URLSourceIn
from app.services.rag import index_source
router=APIRouter(prefix='/api/sources',tags=['sources'])
def save_source(db,user,title,content,kind,filename=None,url=None,mime=None):
    if len(content.strip())<20: raise HTTPException(422,'Source contains too little readable text')
    source=Source(owner_id=user.id,title=title[:255],content=content[:2_000_000],source_type=kind,filename=filename,source_url=url,mime_type=mime)
    db.add(source); db.commit(); db.refresh(source)
    try:index_source(db,source)
    except Exception as exc:
        db.delete(source); db.commit(); raise HTTPException(502,f'Could not index source. Check Gemini configuration and pgvector: {str(exc)[:180]}')
    return {'id':str(source.id),'title':source.title,'source_type':source.source_type,'chunks_indexed':True}
@router.post('/upload')
async def upload(file:UploadFile=File(...),user:User=Depends(current_user),db:Session=Depends(get_db)):
    name=(file.filename or '').lower(); raw=await file.read(settings.max_upload_mb*1024*1024+1)
    if len(raw)>settings.max_upload_mb*1024*1024: raise HTTPException(413,'File exceeds upload size limit')
    if name.endswith('.pdf'):
        try: content='\n'.join(p.get_text() for p in fitz.open(stream=raw,filetype='pdf'))
        except Exception: raise HTTPException(422,'Invalid PDF file')
    elif name.endswith(('.txt','.md')):
        try: content=raw.decode('utf-8')
        except UnicodeDecodeError: raise HTTPException(422,'Text file must be UTF-8 encoded')
    else: raise HTTPException(415,'Only PDF, TXT, and Markdown files are accepted')
    return save_source(db,user,file.filename or 'Uploaded source',content,'upload',file.filename,file.content_type)
@router.post('/url')
async def from_url(data:URLSourceIn,user:User=Depends(current_user),db:Session=Depends(get_db)):
    url=str(data.url); parsed=urlparse(url)
    if parsed.scheme!='https': raise HTTPException(422,'Only HTTPS source URLs are accepted')
    try:
        addresses=socket.getaddrinfo(parsed.hostname,443)
        if any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses): raise HTTPException(422,'Private or local network URLs are not allowed')
        async with httpx.AsyncClient(follow_redirects=False,timeout=12) as client: resp=await client.get(url,headers={'User-Agent':'VerifyAI/1.0'})
        resp.raise_for_status()
        if len(resp.content)>2_000_000: raise HTTPException(413,'Webpage is too large to index')
        if 'text/html' not in resp.headers.get('content-type',''): raise HTTPException(415,'URL must return an HTML page')
        from bs4 import BeautifulSoup
        content=BeautifulSoup(resp.text[:2_000_000],'html.parser').get_text(' ',strip=True)
    except HTTPException: raise
    except Exception as exc: raise HTTPException(422,f'Could not fetch source URL: {str(exc)[:120]}')
    return save_source(db,user,parsed.netloc+parsed.path,content,'url',url=url,mime='text/html')
@router.get('')
def list_sources(user:User=Depends(current_user),db:Session=Depends(get_db)):
    return [{'id':str(s.id),'title':s.title,'source_type':s.source_type,'source_url':s.source_url,'created_at':s.created_at.isoformat()} for s in db.query(Source).filter_by(owner_id=user.id).order_by(Source.created_at.desc()).all()]
