from db import get_connection


def create_person(name, phone=None, email=None, address=None, birth_date=None):
    """
    Person 한 명 추가하고, 생성된 person_id를 리턴.
    """
    sql = """
    INSERT INTO Person (name, phone, email, address, birth_date)
    VALUES (%s, %s, %s, %s, %s)
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (name, phone, email, address, birth_date))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_person_by_email(email: str):
    """
    이메일로 Person 한 명 조회 (로그인 시 사용).
    """
    sql = """
    SELECT person_id, name, phone, email, address, birth_date, created_at
    FROM Person
    WHERE email = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (email,))
            row = cur.fetchone()
        return row
    finally:
        conn.close()


def get_person_by_id(person_id: int):
    """
    person_id 로 Person 한 명 조회.
    """
    sql = """
    SELECT person_id, name, phone, email, address, birth_date, created_at
    FROM Person
    WHERE person_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (person_id,))
            row = cur.fetchone()
        return row
    finally:
        conn.close()