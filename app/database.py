from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from app.config import DATABASE_URL
import time
from sqlalchemy import event

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
# @event.listens_for(engine, "before_cursor_execute")
# def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
#     conn.info.setdefault("query_start_time", []).append(time.perf_counter())
<<<<<<< HEAD

# @event.listens_for(engine, "after_cursor_execute")
# def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
#     total = time.perf_counter() - conn.info["query_start_time"].pop()
#     print(f"[SQL {total*1000:.2f} ms] {statement[:100]}")
=======
#
# @event.listens_for(engine, "after_cursor_execute")
# def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
#     total = time.perf_counter() - conn.info["query_start_time"].pop()
#     print(f"[SQL {total*1000:.2f} ms] {statement[:100]}")
>>>>>>> fc52b70 (ДЗ 2)
