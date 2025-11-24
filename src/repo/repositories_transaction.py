# src/repo/repositories_transaction.py
from db import get_connection


def insert_transaction(
    account_id: int,
    t_type: str,
    amount: int,
    counterparty: str | None = None,
    description: str | None = None,
    card_id: int | None = None,
    status: str = "COMPLETED",
    currency: str = "KRW",
) -> int:
    """
    Transaction 테이블에 한 건 추가.
    amount는 계좌 입장에서의 금액:
      - 입금: +금액
      - 출금: -금액
      - 송금: 보내는 계좌는 -금액, 받는 계좌는 +금액
    """
    sql = """
    INSERT INTO `Transaction`
        (account_id, type, amount, counterparty, description, card_id, status, currency)
    VALUES
        (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                sql,
                (account_id, t_type, amount, counterparty, description, card_id, status, currency),
            )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_transactions_by_account(account_id: int, limit: int = 20):
    """
    특정 계좌의 거래 내역을 최근 순으로 조회.
    """
    sql = """
    SELECT
        transaction_id,
        type,
        amount,
        counterparty,
        description,
        currency,
        status,
        created_at
    FROM `Transaction`
    WHERE account_id = %s
    ORDER BY created_at DESC, transaction_id DESC
    LIMIT %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (account_id, limit))
            return cur.fetchall()
    finally:
        conn.close()