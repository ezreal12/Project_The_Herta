import sqlite3
from datetime import datetime

# SQLite 데이터베이스 초기화 함수
import os

def init_db():
    # db_file 디렉토리가 없을 경우 새로 생성
    os.makedirs("db_file", exist_ok=True)
    
    conn = sqlite3.connect("db_file/news_db.sqlite")  # 프로젝트 루트 경로에 저장
    cursor = conn.cursor()

    # 테이블 생성
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS news_db (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE NOT NULL,
            content TEXT NOT NULL,
            write_date DATE NOT NULL,
            url TEXT DEFAULT NULL,
            created_review_date DATE DEFAULT NULL,
            total_rating FLOAT DEFAULT NULL,
            keyword TEXT DEFAULT NULL
        )
    ''')

    conn.commit()
    return conn, cursor



# 데이터 삽입 함수
def insert_data(cursor, title, content, write_date, url=""):
    try:
        cursor.execute('''
            INSERT INTO news_db (title, content, write_date, url)
            VALUES (?, ?, ?, ?)
        ''', (title, content, write_date, url))
    except sqlite3.IntegrityError as e:
        print(f"데이터 삽입 중 오류 발생 (중복 데이터): {e}")

# 커밋 및 종료 함수
def close_db(conn):
    conn.commit()
    conn.close()

def view_database():
    db_path = "news_db.sqlite"  # SQLite 데이터베이스 파일 경로
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM news_db")
        rows = cursor.fetchall()

        if rows:
            print("ID | Title | Content | Write Date | Created Review Date")
            print("-" * 80)
            for row in rows:
                print(f"{row[0]} | {row[1]} | {row[2][:50]}... | {row[3]} | {row[4]}")
        else:
            print("데이터베이스가 비어 있습니다.")

    except sqlite3.OperationalError as e:
        print(f"오류 발생: {e}")

    finally:
        conn.close()

def get_unreviewed_news():
    db_path = "db_file/news_db.sqlite"  # SQLite 데이터베이스 파일 경로
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM news_db WHERE created_review_date IS NULL")
        rows = cursor.fetchall()

        if rows:
            return rows
        else:
            print("리뷰되지 않은 데이터가 없습니다.")
            return []

    except sqlite3.OperationalError as e:
        print(f"오류 발생: {e}")
        return []

    finally:
        conn.close()
        
        
if __name__ == "__main__":
    view_database()
