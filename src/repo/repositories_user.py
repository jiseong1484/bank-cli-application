from db import get_connection


def create_user(person_id: int, status: str = "ACTIVE", admin_in_charge: int | None = None):
    """
    User 테이블에 사용자 한 명을 만든다.
    - 기본 status: ACTIVE
    - admin_in_charge: 처음에는 None (담당 관리자 없음)
    """
    sql = """
    INSERT INTO User (person_id, status, admin_in_charge)
    VALUES (%s, %s, %s)
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (person_id, status, admin_in_charge))
        conn.commit()
    finally:
        conn.close()