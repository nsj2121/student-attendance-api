from typing import List, Dict
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# ==========================================
# 1. 데이터베이스(SQLite) 설정 구역
# ==========================================
SQLALCHEMY_DATABASE_URL = "sqlite:///./students.db" # 현재 폴더에 students.db 파일 생성

# 파이썬과 SQLite를 연결해주는 엔진 생성
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ==========================================
# 2. DB 테이블 모델 정의 (진짜 데이터베이스 구조)
# ==========================================
class DBStudent(Base):
    __tablename__ = "students" # 데이터베이스 안의 표(테이블) 이름

    # 컬럼(열) 설정
    id = Column(Integer, primary_key=True, index=True, autoincrement=True) # 고유번호 (자동증가)
    student_id = Column(String, index=True) # 학번
    student_name = Column(String)           # 이름
    date = Column(String)                   # 날짜
    attendance_status = Column(String)      # 출결상태
    scores = Column(JSON)                   # 과목별 점수 (딕셔너리는 JSON 형태로 저장)

# 위에서 정의한 테이블을 students.db 파일 안에 생성해라!
Base.metadata.create_all(bind=engine)

# ==========================================
# 3. FastAPI 및 Pydantic 설정
# ==========================================
app = FastAPI()

# 클라이언트가 입력/출력할 데이터 규격
class StudentRecord(BaseModel):
    student_id: str
    student_name: str
    date: str
    attendance_status: str
    scores: Dict[str, int] = {}

    # DB 모델을 Pydantic 모델로 부드럽게 변환하기 위한 설정
    class Config:
        from_attributes = True 

# DB에 접속해서 작업할 수 있게 해주는 함수 (작업 끝나면 안전하게 닫음)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==========================================
# 4. API 엔드포인트 (라우터)
# ==========================================
@app.get("/")
def read_root():
    return {"message": "SQLite 데이터베이스가 연동된 출결 시스템입니다!"}

# [POST] 데이터 DB에 추가하기
@app.post("/records", response_model=StudentRecord)
def create_record(record: StudentRecord, db: Session = Depends(get_db)):
    # 1. Pydantic으로 받은 데이터를 DB 모델 형태로 변환
    db_record = DBStudent(
        student_id=record.student_id,
        student_name=record.student_name,
        date=record.date,
        attendance_status=record.attendance_status,
        scores=record.scores
    )
    # 2. DB에 추가하고 저장(commit)
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

# [GET] 전체 데이터 DB에서 불러오기
@app.get("/records", response_model=List[StudentRecord])
def get_all_records(db: Session = Depends(get_db)):
    # DB의 DBStudent 테이블에 있는 모든 데이터를 가져와라
    records = db.query(DBStudent).all()
    return records



















# import tools
# from tabulate import tabulate
# tools.add_student('12261247', '나승재')
# tools.add_grade('12261247', '파이썬', 95)
# tools.add_attendance('12261247', 'O')

# tools.add_student('12261223', '윤종현')
# tools.add_grade('12261223', '파이썬', 88)
# tools.add_attendance('12261223', 'X')

# tools.add_student('12261234', '김파이썬')
# tools.add_grade('12261234', '파이썬', 100)
# tools.add_attendance('12261234', 'O')

# tools.add_student('12264321', '김백엔드')
# tools.add_grade('12264321', '파이썬', 75)
# tools.add_attendance('12264321', 'O')

# print("[등록된 학생 명단]: 나승재, 윤종현, 김파이썬, 김백엔드")
# user_input = input("검색할 학생의 이름을 띄어쓰기로 입력하세요 (예: 나승재 윤종현): ")

# target_names = user_input.split() 

# data = tools.get_selected_students(target_names)

# print("\n" + "="*40)
# if data: 
#     headers = ["학번", "이름", "파이썬 성적", "출결 기록"]
#     print(tabulate(data, headers=headers, tablefmt="grid"))
# else: 
#     print("❌ 일치하는 학생이 없습니다. 이름을 다시 확인해주세요.")
# print("="*40 + "\n")