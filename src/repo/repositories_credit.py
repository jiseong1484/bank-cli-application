from db import get_connection


def insert_cc_transaction(
    card_id: int,
    amount: int,
    description: str | None,
    currency: str = "KRW",
    status: str = "CAPTURED",
    merchant: str | None = None,
):
    """
    카드 결제 한 건을 CreditCardTransaction 테이블에 기록.
    credit_payment_id는 아직 청구서에 묶이지 않았으므로 NULL.
    """
    sql = """
    INSERT INTO CreditCardTransaction (
        card_id,
        credit_payment_id,
        description,
        currency,
        created_at,
        amount,
        status,
        merchant,
        captured_at
    )
    VALUES (%s, NULL, %s, %s, NOW(), %s, %s, %s, NOW())
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                sql,
                (card_id, description, currency, amount, status, merchant),
            )
        conn.commit()
    finally:
        conn.close()


def get_unbilled_transactions(card_id: int):
    """
    청구되지 않은(CAPTURED 상태 & credit_payment_id IS NULL) 신용카드 사용 내역 조회.
    """
    sql = """
    SELECT
        cc_tx_id,
        amount,
        merchant,
        description,
        created_at
    FROM CreditCardTransaction
    WHERE card_id = %s
      AND status = 'CAPTURED'
      AND credit_payment_id IS NULL
    ORDER BY created_at ASC
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (card_id,))
            return cur.fetchall()
    finally:
        conn.close()


def create_cc_payment(account_id: int, total_amount: int, description: str, due_date: str):
    """
    새로운 청구서(CreditCardPayment) 생성 후 payment_id 리턴.
    """
    sql = """
    INSERT INTO CreditCardPayment (
        due_date,
        status,
        description,
        account_id,
        total_amount,
        paid_at,
        created_at
    )
    VALUES (%s, 'PENDING', %s, %s, %s, NULL, NOW())
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (due_date, description, account_id, total_amount))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def attach_transactions_to_payment(payment_id: int, cc_tx_ids: list[int]):
    """
    특정 청구서(payment_id)에 여러 신용카드 거래(cc_tx_ids)를 묶어줌.
    """
    if not cc_tx_ids:
        return

    sql = """
    UPDATE CreditCardTransaction
    SET credit_payment_id = %s
    WHERE cc_tx_id IN ({})
    """.format(", ".join(["%s"] * len(cc_tx_ids)))

    params = [payment_id] + cc_tx_ids

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
        conn.commit()
    finally:
        conn.close()