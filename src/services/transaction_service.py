from repo.repositories_account import (
    update_account_balance,
    get_account_by_number,
)
from repo.repositories_auth import get_account_auth
from repo.repositories_transaction import insert_transaction
from utils.validator import read_amount
from utils.account_select import choose_account
from utils.auth_utils import verify_password


def _menu_deposit(current_user: dict):
    """
    입금 메뉴: 선택한 계좌에 금액을 더한다.
    """
    print("\n[입금]")
    acc = choose_account(current_user)
    if acc is None:
        return
    elif acc["status"] != "OPEN":
        print("이 계좌는 거래가 가능한 상태가 아닙니다.")
        return
    amount = read_amount("입금할 금액(원): ")
    new_balance = acc["balance"] + amount 

    update_account_balance(acc["account_id"], new_balance)
    insert_transaction(
        account_id=acc["account_id"],
        t_type="DEPOSIT",
        amount=amount,             
        counterparty="ATM",
        description=None,
        card_id=None,
        status="COMPLETED",
    )

    print(f"\n입금 완료!")
    print(f"계좌 번호: {acc['account_number']}")
    print(f"입금 금액: {amount}원")
    print(f"변경된 잔액: {new_balance}원\n")


def _menu_withdraw(current_user: dict):
    """
    출금 메뉴: 선택한 계좌에서 금액을 뺀다.
    """
    print("\n[출금]")
    acc = choose_account(current_user)
    if acc is None:
        return
    elif acc["status"] != "OPEN":
        print("이 계좌는 거래가 가능한 상태가 아닙니다.")
        return

    amount = read_amount("출금할 금액(원): ")

    if acc["balance"] < amount:
        print("\n잔액이 부족합니다.")
        print(f"현재 잔액: {acc['balance']}원, 요청 금액: {amount}원\n")
        return
    
    auth = get_account_auth(acc["account_id"])
    if not auth:
        print("[오류]계좌 비밀번호 설정 X.\n")
        return

    pw = input("계좌 비밀번호를 입력하세요: ").strip()
    if not verify_password(pw, auth["pw_salt"], auth["pw_hash"]):
        print("비밀번호가 올바르지 않습니다.\n")
        return

    new_balance = acc["balance"] - amount
    update_account_balance(acc["account_id"], new_balance)
    
    insert_transaction(
        account_id=acc["account_id"],
        t_type="WITHDRAW",
        amount=amount,
        counterparty="ATM",
        description=None,
        card_id=None,
        status="COMPLETED",
    )

    print(f"\n출금 완료!")
    print(f"계좌 번호: {acc['account_number']}")
    print(f"출금 금액: {amount}원")
    print(f"변경된 잔액: {new_balance}원\n")
    
def _menu_transfer(current_user: dict):
    """
    송금 메뉴: 내 계좌 → 다른 계좌번호로 송금
    """
    print("\n[송금]")

    from_acc = choose_account(current_user)
    if from_acc is None:
        return
    elif from_acc["status"] != "OPEN":
        print("이 계좌는 거래가 가능한 상태가 아닙니다.")
        return

    amount = read_amount("송금할 금액(원): ")

    if from_acc["balance"] < amount:
        print("\n잔액이 부족합니다.")
        print(f"현재 잔액: {from_acc['balance']}원, 요청 금액: {amount}원\n")
        return

    raw = input("받는 계좌번호(숫자 10자리): ").strip()
    if not raw.isdigit():
        print("계좌번호는 숫자만 입력할 수 있습니다.\n")
        return

    to_number = int(raw)
    to_acc = get_account_by_number(to_number)

    if not to_acc:
        print("해당 계좌번호를 찾을 수 없습니다.\n")
        return

    # 자기 자신에게 송금 방지
    if to_acc["account_id"] == from_acc["account_id"]:
        print("동일한 계좌로는 송금할 수 없습니다.\n")
        return
    memo = input("메모 (선택): ")
    
    auth = get_account_auth(from_acc["account_id"])
    if not auth:
        print("[오류]계좌 비밀번호 설정 X.\n")
        return

    pw = input("계좌 비밀번호를 입력하세요: ").strip()
    if not verify_password(pw, auth["pw_salt"], auth["pw_hash"]):
        print("비밀번호가 올바르지 않습니다.\n")
        return

    new_balance_from = from_acc["balance"] - amount
    new_balance_to = to_acc["balance"] + amount

    update_account_balance(from_acc["account_id"], new_balance_from)
    update_account_balance(to_acc["account_id"], new_balance_to)
    
    insert_transaction(
        account_id=from_acc["account_id"],
        t_type="TRANSFER_OUT",
        amount=amount,
        counterparty=str(to_acc["account_number"]),
        description= memo,
        card_id=None,
        status="COMPLETED",
    )

    insert_transaction(
        account_id=to_acc["account_id"],
        t_type="TRANSFER_IN",
        amount=amount,
        counterparty=str(from_acc["account_number"]),
        description=memo,
        card_id=None,
        status="COMPLETED",
    )

    print("\n송금 완료!")
    print(f"보낸 계좌: {from_acc['account_number']}  (-{amount}원)")
    print(f"받는 계좌: {to_acc['account_number']}  (+{amount}원)")
    print(f"출금 후 잔액: {new_balance_from}원\n")


def cash_menu(current_user: dict):
    """
    [입금 / 출금 / 송금] 서브 메뉴.
    """
    while True:
        print("\n========== 입금 / 출금 / 송금 ==========")
        print("1. 입금")
        print("2. 출금")
        print("3. 송금")
        print("0. 뒤로가기")
        choice = input("선택: ").strip()

        if choice == "1":
            _menu_deposit(current_user)
        elif choice == "2":
            _menu_withdraw(current_user)
        elif choice == "3":
            _menu_transfer(current_user)
        elif choice == "0":
            print()
            return
        else:
            print("잘못된 입력입니다. 다시 선택하세요.\n")
            
