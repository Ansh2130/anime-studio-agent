from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.anime import router

app = FastAPI(title="Anime Studio Agent")

# CORS — frontend alag origin (localhost:3000 / render) se aayega.
# Deploy ke baad allow_origins me apna real frontend URL daal dena.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # e.g. ["https://your-frontend.onrender.com", "http://localhost:3000"]
    allow_credentials=False,      # wildcard ke saath credentials allowed nahi, isliye False
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)