from db import get_connection


def get_admin_by_person_id(person_id: int):
    """
    주어진 person_id가 Admin 테이블에 존재하는지 조회.
    존재하면 admin_level, status 등을 포함한 한 행(dict)을 반환하고,
    없으면 None을 반환한다.
    """
    sql = """
    SELECT
        person_id,
        admin_level,
        status
    FROM Admin
    WHERE person_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (person_id,))
            return cur.fetchone()
    finally:
        conn.close()


def create_admin(person_id: int, admin_level: int):
    """
    새로운 관리자를 생성한다. (기본 status = 'ACTIVE')
    초기 슈퍼 관리자는 수동으로 넣고,
    애플리케이션에서는 보통 admin_level=1(일반 관리자)을 생성하는 데 사용한다.
    """
    sql = """
    INSERT INTO Admin (person_id, admin_level, status)
    VALUES (%s, %s, 'ACTIVE')
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (person_id, admin_level))
        conn.commit()
    finally:
        conn.close()


def update_admin_level(person_id: int, new_level: int):
    """
    기존 관리자의 레벨을 변경하면서 status를 ACTIVE로 되돌린다.
    (이미 Admin 테이블에 row가 있는 경우용)
    """
    sql = """
    UPDATE Admin
    SET admin_level = %s,
        status      = 'ACTIVE'
    WHERE person_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (new_level, person_id))
        conn.commit()
    finally:
        conn.close()


def list_users_with_scope(admin_person_id: int, is_super_admin: bool):
    """
    관리자(admin_person_id)의 권한 범위 내에서 User 목록을 가져온다.

    - super admin: 전체 User 조회
    - 일반 admin: admin_in_charge 가 자기거나(NULL 또는 자기)인 사용자만 조회
    """
    base_sql = """
    SELECT
        p.person_id,
        p.name,
        p.email,
        u.status          AS user_status,
        u.admin_in_charge,
        a.admin_level     AS admin_level,
        a.status          AS admin_status,
        acp.name          AS admin_name   -- 담당 관리자 이름 (있으면)
    FROM User u
    JOIN Person p
      ON u.person_id = p.person_id
    LEFT JOIN Admin a
      ON a.person_id = p.person_id
    LEFT JOIN Person acp
      ON u.admin_in_charge = acp.person_id
    """
    params = []

    if is_super_admin:
        where_clause = ""
    else:
        where_clause = """
        WHERE u.admin_in_charge IS NULL
           OR u.admin_in_charge = %s
        """
        params.append(admin_person_id)

    order_clause = " ORDER BY p.person_id ASC"

    sql = base_sql + where_clause + order_clause

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def update_user_admin_in_charge(user_person_id: int, admin_person_id: int | None):
    """
    User.admin_in_charge 값을 변경한다.
    admin_person_id 가 None이면 담당 관할자를 해제(NULL).
    """
    sql = """
    UPDATE User
    SET admin_in_charge = %s
    WHERE person_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (admin_person_id, user_person_id))
        conn.commit()
    finally:
        conn.close()


def update_user_status(user_person_id: int, new_status: str):
    """
    User.status 값을 변경한다.
    new_status 는 'ACTIVE', 'INACTIVE', 'SUSPENDED' 중 하나여야 한다.
    """
    sql = """
    UPDATE User
    SET status = %s
    WHERE person_id = %s
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, (new_status, user_person_id))
        conn.commit()
    finally:
        conn.close()
