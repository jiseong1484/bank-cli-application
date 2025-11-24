from db import get_connection
from utils.auth_utils import generate_salt, hash_password


def create_user_auth(person_id: int, raw_password: str):
    """
    회원가입 시 UserAuth 레코드 생성.
    - 새로운 salt 생성
    - hash_password(salt + raw_password) 계산
    """
    salt = generate_salt()
    pw_hash = hash_password(raw_password, salt)

    sql = """
    INSERT INTO UserAuth (person_id, password_salt, password_hash)
    VALUES (%s, %s, %s)
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (person_id, salt, pw_hash))
        conn.commit()
    finally:
        conn.close()


def verify_login(email: str, raw_password: str):
    """
    이메일 + 패스워드로 로그인 검증.
    - 성공 시: { person_id, name, email, role } dict 리턴
    - 실패 시: None 리턴
    """
    sql = """
    SELECT p.person_id,
           p.name,
           p.email,
           u.status AS user_status,
           ua.password_salt,
           ua.password_hash
    FROM Person p
    JOIN UserAuth ua ON p.person_id = ua.person_id
    JOIN User u ON p.person_id = u.person_id
    WHERE p.email = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (email,))
            row = cur.fetchone()
            if not row:
                print("로그인 실패: 이메일 또는 비밀번호가 잘못되었습니다.")
                return None

            salt = row["password_salt"]
            stored_hash = row["password_hash"]
            candidate_hash = hash_password(raw_password, salt)

            if candidate_hash != stored_hash:
                print("로그인 실패: 이메일 또는 비밀번호가 잘못되었습니다.")
                return None
            if row["user_status"] != "ACTIVE":
                print(f"현재 계정 상태가 {row['user_status']}이므로 로그인할 수 없습니다.")
                return None

            # 로그인 성공 → last_login 갱신
            update_sql = """
            UPDATE UserAuth
            SET last_login = NOW()
            WHERE person_id = %s
            """
            cur.execute(update_sql, (row["person_id"],))
        conn.commit()

        return {
            "person_id": row["person_id"],
            "name": row["name"],
            "email": row["email"],
        }
    finally:
        conn.close()
        
def create_account_auth(account_id: int, pw_salt: str, pw_hash: str) -> None:
    sql = """
    INSERT INTO AccountAuth (account_id, pw_salt, pw_hash)
    VALUES (%s, %s, %s)
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (account_id, pw_salt, pw_hash))
        conn.commit()
    finally:
        conn.close()


def get_account_auth(account_id: int):
    sql = """
    SELECT account_id, pw_salt, pw_hash
    FROM AccountAuth
    WHERE account_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (account_id,))
            return cur.fetchone()
    finally:
        conn.close()