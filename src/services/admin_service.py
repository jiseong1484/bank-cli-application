from repo.repositories_admin import (
    list_users_with_scope,
    update_user_admin_in_charge,
    update_user_status,
    create_admin,
    get_admin_by_person_id,
    update_admin_level,
)
from repo.repositories_person import get_person_by_email
from repo.repositories_account import list_accounts_by_owner, update_account_status
from repo.repositories_card import list_cards_by_person, update_card_status


def _is_super_admin(current_user: dict) -> bool:
    """
    admin_level >= 2 인 경우를 슈퍼 관리자(super admin)로 본다.
    """
    level = current_user.get("admin_level")
    return bool(level is not None and level >= 2)


def admin_main_menu(current_user: dict):
    """
    관리자 전용 메인 메뉴.
    로그인 후 current_user['is_admin'] 가 True일 때 main.py 에서 호출된다.
    """
    print(f"\n[관리자 모드] {current_user.get('name')} 님 (level={current_user.get('admin_level')})")

    while True:
        print("\n========== 관리자 메인 메뉴 ==========")
        print("1. 회원 목록 조회(전체 목록 보여주기)")
        print("2. 회원 담당 관리자 설정")
        print("3. 회원 상태 변경")
        print("4. 회원 계좌 관리")
        print("5. 회원 카드 관리")
        print("9. 관리자 등록(슈퍼 관리자 전용)")
        print("0. 로그아웃")
        choice = input("선택: ").strip()

        if choice == "1":
            admin_list_all_users_menu(current_user)
        elif choice == "2":
            admin_assign_responsible_menu(current_user)
        elif choice == "3":
            admin_change_user_status_menu(current_user)
        elif choice == "4":
            admin_manage_accounts_menu(current_user)
        elif choice == "5":
            admin_manage_cards_menu(current_user)
        elif choice == "9":
            if _is_super_admin(current_user):
                admin_register_admin_menu(current_user)
            else:
                print("해당 기능은 슈퍼 관리자만 사용할 수 있습니다.\n")
        elif choice == "0":
            print("관리자 모드에서 로그아웃합니다.\n")
            return
        else:
            print("잘못된 입력입니다.\n")


def _print_user_list(rows):
    """
    관리자 화면에서 회원 목록을 보기 좋게 출력하는 헬퍼 함수.
    """
    if not rows:
        print("표시할 회원이 없습니다.")
        return

    print("\n[회원 목록]")
    print("person_id | 이름 / 이메일 | User 상태 | 담당 관리자")
    print("-" * 70)
    for r in rows:
        pid = r["person_id"]
        name = r["name"]
        email = r["email"]
        user_status = r["user_status"]
        admin_name = r["admin_name"] or "-"
        print(f"{pid:9d} | {name} | {email} | {user_status:9s} | {admin_name}")
    print()


def admin_list_all_users_menu(current_user: dict):
    """
    1. 회원 목록 조회(전체 목록 보여주기)
    """

    rows = list_users_with_scope(current_user["person_id"], is_super_admin=True)
    _print_user_list(rows)

    input("엔터를 누르면 뒤로 갑니다.")


def admin_assign_responsible_menu(current_user: dict):
    """
    2. 회원 담당 관리자 설정
    - 회원의 담당 관리자를 설정하거나 해제한다.
    """
    is_super = _is_super_admin(current_user)
    admin_pid = current_user["person_id"]

    rows = list_users_with_scope(admin_pid, is_super)
    _print_user_list(rows)

    while True:
        sel = input("관할 설정/해제할 회원의 person_id 입력 (엔터: 뒤로가기): ").strip()
        if not sel:
            return
        try:
            target_pid = int(sel)
        except ValueError:
            print("person_id 는 숫자로 입력해주세요.\n")
            continue

        print("\n1. 이 회원을 내 관할로 설정")
        print("2. 이 회원의 관할을 해제 (admin_in_charge = NULL)")
        print("0. 취소")
        sub = input("선택: ").strip()

        if sub == "1":
            update_user_admin_in_charge(target_pid, admin_pid)
            print("해당 회원을 당신의 관할로 설정했습니다.\n")
            return
        elif sub == "2":
            update_user_admin_in_charge(target_pid, None)
            print("해당 회원의 관할을 해제했습니다.\n")
            return
        elif sub == "0":
            return
        else:
            print("잘못된 입력입니다.\n")


def admin_change_user_status_menu(current_user: dict):
    """
    3. 회원 상태 변경
    - 일반 admin: 자신의 관할 내 회원만
    - super admin: 전체 회원
    """
    admin_pid = current_user["person_id"]

    rows = list_users_with_scope(admin_pid, is_super_admin=True)
    _print_user_list(rows)

    sel = input("상태를 변경할 회원의 person_id 입력 (엔터: 뒤로가기): ").strip()
    if not sel:
        return

    try:
        target_pid = int(sel)
    except ValueError:
        print("person_id 는 숫자로 입력해주세요.\n")
        return
    allowed_ids = {r["person_id"] for r in rows}
    if target_pid not in allowed_ids:
        print("현재 회원은 회원 관리 범위에 포함되지 않아 상태를 변경할 수 없습니다.\n")
        return 

    print("\n변경할 상태를 선택하세요:")
    print("1. ACTIVE")
    print("2. INACTIVE")
    print("3. SUSPENDED")
    sub = input("선택: ").strip()

    mapping = {"1": "ACTIVE", "2": "INACTIVE", "3": "SUSPENDED"}
    if sub not in mapping:
        print("잘못된 입력입니다.\n")
        return

    new_status = mapping[sub]
    update_user_status(target_pid, new_status)
    print(f"회원(person_id={target_pid})의 상태를 {new_status} 로 변경했습니다.\n")


def admin_manage_accounts_menu(current_user: dict):
    """
    4. 회원 계좌 관리
    - 회원의 계좌 목록을 조회하고, 계좌 상태(OPEN/CLOSED/FROZEN)를 변경한다.
    """
    is_super = _is_super_admin(current_user)
    admin_pid = current_user["person_id"]
    
    rows = list_users_with_scope(admin_pid, is_super)
    _print_user_list(rows)
    
    sel = input("계좌를 관리할 회원의 person_id 입력 (엔터: 뒤로가기): ").strip()
    if not sel:
        return

    try:
        target_pid = int(sel)
    except ValueError:
        print("person_id 는 숫자로 입력해주세요.\n")
        return
    
    allowed_ids = {r["person_id"] for r in rows}
    if target_pid not in allowed_ids:
        print("해당 회원은 현재 관리 범위에 포함되지 않아 계좌를 관리할 수 없습니다\n")
        return

    accounts = list_accounts_by_owner(target_pid)
    if not accounts:
        print("해당 회원의 계좌가 없습니다.\n")
        return

    print(f"\n[회원 {target_pid}의 계좌 목록]")
    print("account_id | 계좌번호       | 잔액        | 상태")
    print("-" * 60)
    for acc in accounts:
        print(
            f"{acc['account_id']:10d} | "
            f"{str(acc['account_number']):12s} | "
            f"{int(acc['balance'] or 0):10d} | "
            f"{acc['status']}"
        )

    acc_sel = input("\n상태를 변경할 account_id 입력 (엔터: 뒤로가기): ").strip()
    if not acc_sel:
        return
    try:
        acc_id = int(acc_sel)
    except ValueError:
        print("account_id 는 숫자로 입력해주세요.\n")
        return

    print("\n변경할 계좌 상태를 선택하세요:")
    print("1. OPEN")
    print("2. CLOSED")
    print("3. FROZEN")
    sub = input("선택: ").strip()

    mapping = {"1": "OPEN", "2": "CLOSED", "3": "FROZEN"}
    if sub not in mapping:
        print("잘못된 입력입니다.\n")
        return

    new_status = mapping[sub]
    update_account_status(acc_id, new_status)
    print(f"계좌(account_id={acc_id})의 상태를 {new_status} 로 변경했습니다.\n")


def admin_manage_cards_menu(current_user: dict):
    """
    5. 회원 카드 관리
    - 회원의 카드 목록을 조회하고, 카드 상태(ACTIVE/INACTIVE/LOST/CANCELED)를 변경한다.
    """
    is_super = _is_super_admin(current_user)
    admin_pid = current_user["person_id"]

    rows = list_users_with_scope(admin_pid, is_super)
    _print_user_list(rows)
    
    sel = input("카드를 관리할 회원의 person_id 입력 (엔터: 뒤로가기): ").strip()
    if not sel:
        return

    try:
        target_pid = int(sel)
    except ValueError:
        print("person_id 는 숫자로 입력해주세요.\n")
        return
    
    is_super = _is_super_admin(current_user)
    admin_pid = current_user["person_id"]

    rows = list_users_with_scope(admin_pid, is_super)
    _print_user_list(rows)

    cards = list_cards_by_person(target_pid)
    if not cards:
        print("해당 회원의 카드가 없습니다.\n")
        return

    print(f"\n[회원 {target_pid}의 카드 목록]")
    print("card_id | 카드번호             | 카드 종류 | 상태")
    print("-" * 60)
    for card in cards:
        raw_num = card["card_number"]
        if raw_num and len(raw_num) == 16:
            pretty = f"{raw_num[0:4]}-{raw_num[4:8]}-{raw_num[8:12]}-{raw_num[12:16]}"
        else:
            pretty = str(raw_num)
        print(
            f"{card['card_id']:7d} | "
            f"{pretty:20s} | "
            f"{card['type']:8s} | "
            f"{card['status']}"
        )

    card_sel = input("\n상태를 변경할 card_id 입력 (엔터: 뒤로가기): ").strip()
    if not card_sel:
        return
    try:
        card_id = int(card_sel)
    except ValueError:
        print("card_id 는 숫자로 입력해주세요.\n")
        return

    print("\n변경할 카드 상태를 선택하세요:")
    print("1. ACTIVE")
    print("2. INACTIVE")
    print("3. LOST")
    print("4. CANCELED")
    sub = input("선택: ").strip()

    mapping = {
        "1": "ACTIVE",
        "2": "INACTIVE",
        "3": "LOST",
        "4": "CANCELED",
    }
    if sub not in mapping:
        print("잘못된 입력입니다.\n")
        return

    new_status = mapping[sub]
    update_card_status(card_id, new_status)
    print(f"카드(card_id={card_id})의 상태를 {new_status} 로 변경했습니다.\n")


def admin_register_admin_menu(current_user: dict):
    """
    9. 관리자 등록(슈퍼 관리자 전용)
    - 입력받은 이메일을 가진 사용자를 admin_level=1 로 설정한다.
    - 이미 Admin 이면, level=1 / status='ACTIVE' 로 갱신한다.
    """
    if not _is_super_admin(current_user):
        print("해당 기능은 슈퍼 관리자만 사용할 수 있습니다.\n")
        return

    print("\n[관리자 등록]")
    email = input("관리자로 등록할 회원의 이메일: ").strip()
    if not email:
        print("이메일을 입력해주세요.\n")
        return

    person = get_person_by_email(email)
    if not person:
        print("해당 이메일을 가진 회원이 존재하지 않습니다.\n")
        return

    target_pid = person["person_id"]
    admin_row = get_admin_by_person_id(target_pid)

    if not admin_row:
        # 새 관리자 생성 (level=1)
        create_admin(target_pid, admin_level=1)
        print(f"{person['name']} ({person['email']}) 님을 관리자(level=1)로 등록했습니다.\n")
    else:
        # 이미 Admin row가 있으면 level=1, status='ACTIVE' 로 재설정
        update_admin_level(target_pid, new_level=1)
        print(f"{person['name']} ({person['email']}) 님의 관리자 정보를 level=1, ACTIVE로 갱신했습니다.\n")