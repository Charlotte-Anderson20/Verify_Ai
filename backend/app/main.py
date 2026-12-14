from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import auth,sources,verifications,misc
app=FastAPI(title=settings.app_name,version='1.0.0')
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        x.strip()
        for x in settings.cors_origins.split(",")
        if x.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router);app.include_router(sources.router);app.include_router(verifications.router);app.include_router(misc.router)
@app.get('/health')
def health():return {'status':'ok','service':'verifyai-api'}
