import random
from repo.repositories_account import (
    create_account,
    list_accounts_by_owner,
    
    get_account_by_id,
    
    delete_account,
)
from repo.repositories_auth import (
    create_account_auth,
    get_account_auth,
)
from utils.auth_utils import generate_salt, hash_password, verify_password
from repo.repositories_transaction import list_transactions_by_account
from utils.account_select import choose_account


def _generate_account_number() -> int:
    """
    10자리 랜덤 계좌번호 생성.
    과제용 간단 버전이라 충돌 체크는 생략 (UNIQUE 제약이 막아줌).
    """
    return random.randint(10**9, 10**10 - 1)  # 1000000000 ~ 9999999999


def _print_account_list(accounts):
    """
    계좌 목록을 사람이 보기 좋게 출력.
    """
    if not accounts:
        print("\n(보유한 계좌가 없습니다.)\n")
        return

    print("\n[내 계좌 목록]")
    print("ID | 계좌번호   | 종류     | 잔액       | 상태     | 개설일")
    print("----------------------------------------------------------------------")
    for acc in accounts:
        print(
            f"{acc['account_id']:>2} | "
            f"{acc['account_number']:>10} | "
            f"{acc['type']:<8} | "
            f"{acc['balance']:>10} | "
            f"{acc['status']:<8} | "
            f"{acc['created_at']}"
        )
    print()


def _menu_list_my_accounts(current_user: dict):
    """
    내 계좌 목록 조회 메뉴.
    """
    owner_id = current_user["person_id"]
    accounts = list_accounts_by_owner(owner_id)
    _print_account_list(accounts)


def _menu_create_account(current_user: dict):
    """
    새 계좌 개설 메뉴.
    - 계좌 종류 선택 (CHECKING / SAVINGS)
    - 랜덤 10자리 계좌번호 생성
    """
    print("\n[새 계좌 개설]")
    print("1. 입출금 계좌 (CHECKING)")
    print("2. 저축 계좌 (SAVINGS)")
    choice = input("계좌 종류 선택: ").strip()

    if choice == "1":
        account_type = "CHECKING"
    elif choice == "2":
        account_type = "SAVINGS"
    else:
        print("잘못된 선택입니다.\n")
        return
    while True:
        pw = input("계좌 비밀번호 (4자리 숫자): ").strip()
        pw2 = input("계좌 비밀번호 확인: ").strip()
        if pw != pw2:
            print("비밀번호가 일치하지 않습니다.\n")
            continue
        if len(pw) != 4:
            print("비밀번호는 4자리여야 합니다.\n")
            continue
        break

    salt = generate_salt()
    pw_hash = hash_password(pw, salt)

    account_number = _generate_account_number()
    owner_id = current_user["person_id"]

    account_id = create_account(owner_id, account_number, account_type)
    create_account_auth(account_id, salt, pw_hash)
    print("\n계좌가 성공적으로 개설되었습니다!")
    print(f"계좌 ID: {account_id}")
    print(f"계좌 번호: {account_number}")
    print(f"계좌 종류: {account_type}\n")
    
def show_transaction_history(current_user: dict):
    """
    내 계좌 중 하나를 선택하고, 해당 계좌의 최근 거래 내역을 보여준다.
    """
    print("\n[거래 내역 조회]")

    acc = choose_account(current_user)
    if acc is None:
        return

    tx_list = list_transactions_by_account(acc["account_id"], limit=30)

    print(f"\n계좌 번호: {acc['account_number']}")
    print("최근 거래 내역:")
    print("----------------------------------------------------------------------------------")
    print("일시                | 타입         | 금액        | 상대      | 상태   | 메모")
    print("----------------------------------------------------------------------------------")
    if not tx_list:
        print("(거래 내역 없음)")
        return

    for tx in tx_list:
        # amount 부호에 따라 표시 형식 정리
        amt = tx["amount"]
        amt_str = f"{amt}원"  # +100, -500 이런 식으로 표시

        t_type = tx["type"]
        counterparty = tx["counterparty"] or "-"
        desc = tx["description"] or "-"
        status = tx["status"]
        created = tx["created_at"]

        print(f"{created} | {t_type:>11} | {amt_str:>10} | {counterparty:<8} | {status:<6} | {desc}")
    print()
    
def _menu_delete_account(current_user: dict):
    """
    계좌 삭제 (DELETE FROM Account)
    - 비밀번호(PIN) 검증
    - 계좌와 계좌 관련 종속 데이터는 CASCADE로 자동 삭제됨
    """
    print("\n[계좌 삭제]")

    owner_id = current_user["person_id"]
    accounts = list_accounts_by_owner(owner_id)

    if not accounts:
        print("삭제할 계좌가 없습니다.\n")
        return

    _print_account_list(accounts)

    # 삭제할 계좌 선택
    selected = input("삭제할 계좌 ID 입력 (취소: 엔터): ").strip()
    if not selected:
        print("취소되었습니다.\n")
        return
    if not selected.isdigit():
        print("잘못된 입력입니다.\n")
        return

    account_id = int(selected)

    acc = get_account_by_id(account_id)
    if acc["owner"] != owner_id:
        print("본인의 계좌가 아닙니다.\n")
        return
    if not acc:
        print("해당 계좌가 존재하지 않습니다.\n")
        return

    if acc["status"] != "OPEN":
        print("OPEN 상태인 계좌만 삭제할 수 있습니다.\n")
        return

    # PIN 검증
    auth = get_account_auth(account_id)
    if not auth:
        print("[오류] 계좌 비밀번호 정보가 없습니다.\n")
        return

    pw = input("계좌 비밀번호 입력: ").strip()
    if not verify_password(pw, auth["pw_salt"], auth["pw_hash"]):
        print("비밀번호가 올바르지 않습니다.\n")
        return

    confirm = input("정말 이 계좌를 삭제하시겠습니까? (Y/n): ").strip().lower()
    if confirm not in ("y", "yes", ""):
        print("삭제가 취소되었습니다.\n")
        return

    # DELETE 실행
    delete_account(account_id)

    print("\n계좌가 삭제되었습니다!")
    print("해당 계좌 및 연관된 카드/거래내역도 함께 삭제되었습니다.\n")

def account_menu(current_user: dict):
    """
    [2. 계좌 관리] 서브 메뉴.
    """
    while True:
        print("\n========== 계좌 관리 ==========")
        print("1. 내 계좌 목록 보기")
        print("2. 새 계좌 개설")
        print("3. 거래내역 조회")
        print("4. 계좌 삭제")
        print("0. 뒤로가기")
        choice = input("선택: ").strip()

        if choice == "1":
            _menu_list_my_accounts(current_user)
        elif choice == "2":
            _menu_create_account(current_user)
        elif choice == "3":
            show_transaction_history(current_user)
        elif choice == "4":
            _menu_delete_account(current_user)
        elif choice == "0":
            print()
            return
        else:
            print("잘못된 입력입니다. 다시 선택하세요.\n")