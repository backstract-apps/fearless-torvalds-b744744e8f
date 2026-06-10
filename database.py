

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-effa9d4dfb02406b9479a2ff22e4d684-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEwODA5NDMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWViMGIyLTYxMDEtNzAwOS1hMmE0LTgzNzhmMzNkMGY3NiJdfSwicnciOnsibnMiOlsiMDE5ZWIwYjItNjEwMS03MDA5LWEyYTQtODM3OGYzM2QwZjc2Il19fSwicmlkIjoiNTJiMDE0ZmMtMzVjYy00Mzg2LTllMDctNjY1NWVkODJlNTI4In0.IBrA1M8o_FNLyN--HFT3HdyCiSa6Jm5DTFOuiEprQHz1ZsYob-yXn1ulxLHnSpTvf_ZuA3G6GxhvL0IISR2tCg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

