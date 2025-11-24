from db import get_connection


def list_cards_by_person(person_id: int):
    """
    특정 사용자(person_id)의 카드 목록 조회.
    Card와 Account를 JOIN해서 계좌번호까지 같이 가져온다.
    """
    sql = """
    SELECT
        c.card_id,
        c.card_number,
        c.type,
        c.status,
        c.issue_date,
        c.expire_year,
        c.expire_month,
        c.using_account_id,
        a.account_number,
        a.status AS account_status
    FROM Card c
    JOIN Account a ON c.using_account_id = a.account_id
    WHERE c.owner_person_id = %s
    ORDER BY c.card_id ASC
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (person_id,))
            return cur.fetchall()
    finally:
        conn.close()


def create_card(
    owner_person_id: int,
    using_account_id: int,
    ctype: str,
    expire_year: int,
    expire_month: int,
    card_number: str,
) -> int:
    """
    새 카드 발급.
    card_number는 16자리 숫자 문자열
    """
    sql = """
    INSERT INTO Card (
        using_account_id,
        owner_person_id,
        status,
        expire_year,
        expire_month,
        issue_date,
        closed_at,
        type,
        card_number
    )
    VALUES (%s, %s, 'ACTIVE', %s, %s, CURDATE(), NULL,
            %s, %s)
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                sql,
                (
                    using_account_id,
                    owner_person_id,
                    expire_year,
                    expire_month,
                    ctype,
                    card_number,
                ),
            )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_card_by_id(card_id: int, owner_person_id: int):
    """
    카드 한 장 조회 (본인 소유 카드인지 확인).
    """
    sql = """
    SELECT
        c.card_id,
        c.card_number,
        c.type,
        c.status,
        c.issue_date,
        c.expire_year,
        c.expire_month,
        c.using_account_id,
        a.account_number,
        a.balance,
        a.status AS account_status
    FROM Card c
    JOIN Account a ON c.using_account_id = a.account_id
    WHERE c.card_id = %s
      AND c.owner_person_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (card_id, owner_person_id))
            return cur.fetchone()
    finally:
        conn.close()


def update_card_status(card_id: int, new_status: str):
    """
    카드 상태 변경 (ACTIVE, INACTIVE, LOST, CANCELED).
    """
    sql = """
    UPDATE Card
    SET status = %s
    WHERE card_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (new_status, card_id))
        conn.commit()
    finally:
        conn.close()