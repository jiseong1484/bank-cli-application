from repo.repositories_account import (
    list_accounts_by_owner,
    get_account_by_id,
)

def print_account_list(accounts):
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


def choose_account(current_user: dict):
    owner_id = current_user["person_id"]
    accounts = list_accounts_by_owner(owner_id)

    if not accounts:
        print("\n(보유 계좌 없음)\n")
        return None

    print_account_list(accounts)

    while True:
        raw = input("사용할 계좌 ID 입력 (엔터=취소): ").strip()
        if raw == "":
            return None
        if not raw.isdigit():
            print("숫자를 입력하세요.")
            continue

        acc = get_account_by_id(int(raw))
        if acc and acc["owner"] == owner_id:
            return acc
        print("잘못된 계좌입니다.")