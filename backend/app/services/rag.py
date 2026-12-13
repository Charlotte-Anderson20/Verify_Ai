import uuid
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.models.tables import Source,SourceChunk
from app.services.ai import embed

def chunks(text_value:str,size:int=1100,overlap:int=160):
    text_value=' '.join(text_value.split())
    if not text_value:return []
    out=[]; start=0
    while start<len(text_value):
        end=min(len(text_value),start+size); out.append(text_value[start:end])
        if end==len(text_value):break
        start=end-overlap
    return out

def index_source(db:Session,source:Source):
    for idx,part in enumerate(chunks(source.content)):
        vector=embed(part)
        db.add(SourceChunk(source_id=source.id,chunk_index=idx,content=part,embedding=vector))
    db.commit()

def retrieve(db:Session,owner_id,query:str,limit:int=5):
    vector=embed(query)
    sql=text('''SELECT sc.id, sc.content, s.title, s.source_url, 1-(sc.embedding <=> CAST(:vector AS vector)) AS score
      FROM source_chunks sc JOIN sources s ON s.id=sc.source_id
      WHERE s.owner_id=:owner_id AND sc.embedding IS NOT NULL
      ORDER BY sc.embedding <=> CAST(:vector AS vector) LIMIT :lim''')
    rows=db.execute(sql,{'vector':'['+','.join(map(str,vector))+']','owner_id':str(owner_id),'lim':limit}).mappings().all()
    return [dict(r) for r in rows]
