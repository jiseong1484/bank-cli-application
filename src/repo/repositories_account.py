from db import get_connection


def create_account(owner_id: int, account_number: int, account_type: str) -> int:
    """
    새 계좌 생성 후 account_id 리턴.
    account_type 예: 'CHECKING', 'SAVINGS'
    """
    sql = """
    INSERT INTO Account (owner, account_number, type)
    VALUES (%s, %s, %s)
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (owner_id, account_number, account_type))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_accounts_by_owner(owner_id: int):
    """
    특정 사용자(owner_id)의 계좌 목록 조회.
    """
    sql = """
    SELECT
        account_id,
        account_number,
        type,
        balance,
        status,
        created_at,
        closed_at
    FROM Account
    WHERE owner = %s
    ORDER BY account_id
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (owner_id,))
            rows = cur.fetchall()
        return rows
    finally:
        conn.close()
        
def get_account_by_id(account_id: int):
    """
    account_id 로 단일 계좌 정보를 조회한다.
    """
    sql = """
    SELECT
        account_id,
        owner,
        account_number,
        type,
        balance,
        status,
        created_at,
        closed_at
    FROM Account
    WHERE account_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (account_id,))
            row = cur.fetchone()
        return row
    finally:
        conn.close()
        
def update_account_balance(account_id: int, new_balance: int) -> None:
    """
    지정한 계좌의 잔액을 new_balance 로 업데이트한다.
    """
    sql = """
    UPDATE Account
    SET balance = %s
    WHERE account_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (new_balance, account_id))
        conn.commit()
    finally:
        conn.close()
        
def get_account_by_number(account_number: int):
    """
    계좌번호로 단일 계좌 조회.
    """
    sql = """
    SELECT
        account_id,
        owner,
        account_number,
        type,
        balance,
        status,
        created_at,
        closed_at
    FROM Account
    WHERE account_number = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (account_number,))
            return cur.fetchone()
    finally:
        conn.close()
        



def update_account_status(account_id: int, new_status: str):
    """
    계좌 상태를 변경한다.
    new_status 는 'OPEN', 'CLOSED', 'FROZEN' 중 하나여야 한다.
    """
    sql = """
    UPDATE Account
    SET status = %s
    WHERE account_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (new_status, account_id))
        conn.commit()
    finally:
        conn.close()
        
def delete_account(account_id: int):
    sql = "DELETE FROM Account WHERE account_id = %s"
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (account_id,))
        conn.commit()
    finally:
        conn.close()