from repo.repositories_card import (
    list_cards_by_person,
    create_card,
    get_card_by_id,
)
from repo.repositories_account import update_account_balance
from repo.repositories_auth import get_account_auth
from repo.repositories_transaction import insert_transaction
from repo.repositories_credit import (
    insert_cc_transaction,
    get_unbilled_transactions,
    create_cc_payment,
    attach_transactions_to_payment,
)
from utils.account_select import choose_account
from utils.auth_utils import verify_password
from utils.validator import read_amount


def card_menu(current_user: dict):
    """
    카드 관리 메인 메뉴.
    """
    while True:
        print("\n========== 카드 관리 ==========")
        print("1. 내 카드 목록 보기")
        print("2. 새 카드 발급")
        print("3. 카드 결제")
        print("4. 신용카드 청구서 결제")
        print("0. 뒤로가기")
        choice = input("선택: ").strip()

        if choice == "1":
            list_my_cards(current_user)
        elif choice == "2":
            issue_new_card(current_user)
        elif choice == "3":
            card_payment(current_user)
        elif choice == "4":
            pay_credit_card_bill(current_user)
        elif choice == "0":
            return
        else:
            print("잘못된 입력입니다.\n")


def list_my_cards(current_user: dict):
    person_id = current_user["person_id"]
    cards = list_cards_by_person(person_id)

    print("\n[내 카드 목록]")
    if not cards:
        print("등록된 카드가 없습니다.\n")
        return

    for c in cards:
        print("-------------------------------------")
        print(f"카드 ID       : {c['card_id']}")
        raw_num = c["card_number"]
        pretty_num = f"{raw_num[0:4]}-{raw_num[4:8]}-{raw_num[8:12]}-{raw_num[12:16]}"
        print(f"카드 번호     : {pretty_num}")
        print(f"타입          : {c['type']}")
        print(f"상태          : {c['status']}")
        print(f"연결 계좌번호 : {c['account_number']}")
        print(f"계좌 상태     : {c['account_status']}")
        print(f"발급일        : {c['issue_date']}")
        print(f"만료년월       : {c['expire_year']}-{c['expire_month']:02d}")
    print("-------------------------------------\n")


def issue_new_card(current_user: dict):
    """
    새 카드 발급:
    - 연결할 계좌 선택
    - 카드 타입 선택 (DEBIT/CREDIT)
    - 만료 계산
    - 16자리 카드 번호 생성
    """
    print("\n[새 카드 발급]")

    # 1) 연결할 계좌 선택
    acc = choose_account(current_user)
    if acc is None:
        return

    if acc["status"] != "OPEN":
        print("이 계좌는 카드 발급이 불가능한 상태입니다.\n")
        return

    # 2) 카드 타입 선택
    print("카드 타입 선택:")
    print("1. 체크카드(DEBIT)")
    print("2. 신용카드(CREDIT)")
    c_choice = input("선택: ").strip()

    if c_choice == "1":
        ctype = "DEBIT"
    elif c_choice == "2":
        ctype = "CREDIT"
    else:
        print("잘못된 선택입니다.\n")
        return

    # 3) 만료 연/월
    from datetime import date
    today = date.today()
    expire_year = today.year + 3
    expire_month = today.month

    import random
    card_number = "4" + "".join(str(random.randint(0, 9)) for _ in range(15)) #비자 카드는 4로 시작한다하여 맨 앞자리가 4가 되도록 설정했음

    card_id = create_card(
        owner_person_id=current_user["person_id"],
        using_account_id=acc["account_id"],
        ctype=ctype,
        expire_year=expire_year,
        expire_month=expire_month,
        card_number = card_number
    )

    pretty_num = f"{card_number[0:4]}-{card_number[4:8]}-{card_number[8:12]}-{card_number[12:16]}"
    print("\n새 카드가 발급되었습니다!")
    print(f"카드 ID       : {card_id}")
    print(f"카드 번호      : {pretty_num}")
    print(f"연결 계좌번호   : {acc['account_number']}")
    print(f"타입          : {ctype}")
    print(f"만료년월       : {expire_year}-{expire_month:02d}\n")


def _select_my_card(current_user: dict):
    """
    내 카드 목록에서 하나를 선택해서 반환.
    """
    person_id = current_user["person_id"]
    cards = list_cards_by_person(person_id)

    if not cards:
        print("등록된 카드가 없습니다.\n")
        return None

    print("\n[카드 선택]")
    for c in cards:
        raw_num = c["card_number"]
        pretty_num = f"{raw_num[0:4]}-{raw_num[4:8]}-{raw_num[8:12]}-{raw_num[12:16]}"
        print(
            f"{c['card_id']}: {c['type']} / 카드번호 {pretty_num} / "
            f"계좌 {c['account_number']} / 상태 {c['status']}"
        )

    raw = input("사용할 카드 ID 입력 (취소: 엔터): ").strip()
    if not raw:
        print("취소되었습니다.\n")
        return None

    if not raw.isdigit():
        print("숫자를 입력해 주세요.\n")
        return None

    card_id = int(raw)
    card = get_card_by_id(card_id, person_id)

    if not card:
        print("해당 카드가 없거나, 본인 카드가 아닙니다.\n")
        return None

    if card["status"] != "ACTIVE":
        print("이 카드는 활성 상태가 아닙니다.\n")
        return None

    if card["account_status"] != "OPEN":
        print("연결된 계좌가 거래 불가 상태입니다.\n")
        return None

    return card

def _select_credit_card(current_user: dict):
    """
    신용카드(CREDIT)만 선택하도록 하는 함수.
    """
    person_id = current_user["person_id"]
    cards = list_cards_by_person(person_id)

    # CREDIT 카드만 필터링
    credit_cards = [c for c in cards if c["type"] == "CREDIT"]

    if not credit_cards:
        print("\n신용카드가 없습니다.\n")
        return None

    print("\n[신용카드 선택]")
    for c in credit_cards:
        raw_num = c["card_number"]
        pretty_num = f"{raw_num[0:4]}-{raw_num[4:8]}-{raw_num[8:12]}-{raw_num[12:16]}"
        print(
            f"{c['card_id']}: CREDIT / 카드번호 {pretty_num} / "
            f"계좌 {c['account_number']} / 상태 {c['status']}"
        )

    selected = input("사용할 카드 ID 입력 (취소: 엔터): ").strip()
    if not selected:
        print("취소되었습니다.\n")
        return None

    if not selected.isdigit():
        print("잘못된 입력입니다.\n")
        return None

    selected_id = int(selected)
    for c in credit_cards:
        if c["card_id"] == selected_id:
            # 계좌/카드 상태 체크는 pay_credit_card_bill 쪽에서 공통 처리
            return c

    print("해당 카드가 없습니다.\n")
    return None


def card_payment(current_user: dict):
    """
    카드 결제:
    - 카드 선택
    - 결제 금액 입력
    - 가맹점명 입력
    - 계좌 PIN(계좌 비밀번호) 확인
    - Account 잔액 차감
    - Transaction(PURCHASE) + CreditCardTransaction 기록
    """
    print("\n[카드 결제]")

    card = _select_my_card(current_user)
    if card is None:
        return

    amount = read_amount("결제 금액(원): ")

    # 연결 계좌 정보
    account_id = card["using_account_id"]
    account_number = card["account_number"]
    balance = card["balance"]


    merchant = input("가맹점 이름(선택): ").strip()
    if not merchant:
        merchant = "UNKNOWN"

    description = input("메모(선택): ").strip() or None

    # 계좌 PIN 확인
    auth = get_account_auth(account_id)
    if not auth:
        print("[오류] 이 계좌에는 비밀번호 정보가 없습니다.\n")
        return

    pw = input("계좌 비밀번호(출금/송금에 사용하는 PIN)를 입력하세요: ").strip()
    if not verify_password(pw, auth["pw_salt"], auth["pw_hash"]):
        print("비밀번호가 올바르지 않습니다.\n")
        return

    if card["type"] == "DEBIT":
        _process_debit_payment(card, amount, merchant, description, balance)
    elif card["type"] == "CREDIT":
        _process_credit_payment(card, amount, merchant, description)
    else:
        print("[오류] 지원하지 않는 카드 타입\n")

def _process_debit_payment(card, amount, merchant, description, balance):
    account_id = card["using_account_id"]
    account_number = card["account_number"]

    if balance < amount:
        print("\n잔액이 부족합니다.")
        print(f"현재 잔액: {balance}원, 결제 금액: {amount}원\n")
        return

    new_balance = balance - amount
    update_account_balance(account_id, new_balance)

    insert_transaction(
        account_id=account_id,
        t_type="PURCHASE",
        amount=amount,            
        counterparty=merchant,
        description=description,
        card_id=card["card_id"],
        status="COMPLETED",
    )

    print("\n체크카드 결제가 완료되었습니다.")
    print(f"카드 ID       : {card['card_id']}")
    print(f"연결 계좌번호 : {account_number}")
    print(f"결제 금액     : {amount}원")
    print(f"가맹점        : {merchant}")
    print(f"결제 후 잔액  : {new_balance}원\n")
    
def _process_credit_payment(card, amount, merchant, description):
    # 여기서는 계좌 balance 변경 X
    insert_cc_transaction(
        card_id=card["card_id"],
        amount=amount,          # 개별 사용 건 금액
        description=description,
        merchant=merchant,
        status="CAPTURED",      # 실제 승인된 상태
    )

    print("\n신용카드 결재가 완료되었습니다.")
    print(f"카드 ID   : {card['card_id']}")
    print(f"사용 금액 : {amount}원")
    print(f"가맹점    : {merchant}\n")
    
    
def pay_credit_card_bill(current_user: dict):
    """
    신용카드 청구서 결제:
    - 신용카드 선택
    - 해당 카드의 '미청구 내역'(credit_payment_id IS NULL, status='CAPTURED') 합산
    - 계좌 PIN 확인
    - 계좌 잔액에서 출금
    - CreditCardPayment 한 건 생성 (status='PAID')
    - 해당 CreditCardTransaction 들을 payment_id에 묶기
    - Transaction 테이블에 CREDIT_PAYMENT 한 건 기록
    """
    print("\n[신용카드 청구서 결제]")

    # 1) 카드 선택
    card = _select_credit_card(current_user)
    if card is None:
        return

    if card["type"] != "CREDIT":
        print("신용카드(CREDIT)만 청구서 결제가 가능합니다.\n")
        return

    card_id = card["card_id"]

    card = get_card_by_id(card_id, current_user["person_id"])
    if not card:
        print("[오류] 카드를 다시 조회할 수 없습니다\n")
        return
    # 2) 미청구(CAPTURED + credit_payment_id IS NULL) 거래 조회
    tx_list = get_unbilled_transactions(card_id)
    if not tx_list:
        print("청구할 신용카드 사용 내역이 없습니다.\n")
        return

    # 총액 계산
    total_amount = sum(tx["amount"] for tx in tx_list)

    print("\n다음 신용카드 사용 내역이 청구됩니다:")
    for tx in tx_list:
        print(
            f"- {tx['created_at']} / {tx['merchant']} / {tx['amount']}원"
            + (f" / 메모: {tx['description']}" if tx["description"] else "")
        )
    print(f"\n총 청구 금액: {total_amount}원")

    confirm = input("이 금액을 결제하시겠습니까? (Y/n): ").strip().lower()
    if confirm and confirm not in ("y", "yes"):
        print("청구서 결제가 취소되었습니다.\n")
        return

    # 3) 연결 계좌 및 PIN 확인
    account_id = card["using_account_id"]
    account_number = card["account_number"]
    balance = card["balance"]

    auth = get_account_auth(account_id)
    if not auth:
        print("[오류] 이 계좌에는 비밀번호 정보가 없습니다.\n")
        return

    pw = input("계좌 비밀번호(출금/송금에 사용하는 PIN)를 입력하세요: ").strip()
    if not verify_password(pw, auth["pw_salt"], auth["pw_hash"]):
        print("비밀번호가 올바르지 않습니다.\n")
        return

    if balance < total_amount:
        print("\n잔액이 부족합니다.")
        print(f"현재 잔액: {balance}원, 청구 금액: {total_amount}원\n")
        return

    # 4) 계좌 잔액 차감
    new_balance = balance - total_amount
    update_account_balance(account_id, new_balance)

    # 5) CreditCardPayment 생성 (즉시 결제 개념으로 PAID 상태로 기록)
    from datetime import date, timedelta

    today = date.today()
    due_date = today + timedelta(days=7)
    due_date_str = due_date.strftime("%Y-%m-%d")
    desc = f"신용카드 결제 (카드 ID {card_id})"

    payment_id = create_cc_payment(
        account_id=account_id,
        total_amount=total_amount,
        description=desc,
        due_date=due_date_str,
    )

    # 6) 해당 거래들을 방금 생성된 payment_id에 묶기
    cc_ids = [tx["cc_tx_id"] for tx in tx_list]
    attach_transactions_to_payment(payment_id, cc_ids)

    # 7) Transaction 테이블에 CREDIT_PAYMENT 기록
    insert_transaction(
        account_id=account_id,
        t_type="CREDIT_PAYMENT",
        amount=total_amount,
        counterparty="CREDIT_BILL",
        description=desc,
        card_id=card_id,
        status="COMPLETED",
    )

    print("\n신용카드 청구서 결제가 완료되었습니다.")
    print(f"카드 ID       : {card_id}")
    print(f"출금 계좌번호 : {account_number}")
    print(f"결제 금액     : {total_amount}원")
    print(f"결제 후 잔액  : {new_balance}원\n")