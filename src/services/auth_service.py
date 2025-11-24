from repo.repositories_person import (
    create_person,
    get_person_by_email,
)
from repo.repositories_auth import (
    create_user_auth,
    verify_login,
)
from repo.repositories_admin import get_admin_by_person_id
from repo.repositories_user import create_user

def signup():
    print("\n[회원가입]")

    name = input("이름: ").strip()
    phone = input("전화번호(없으면 엔터): ").strip() or None
    email = input("이메일(로그인 ID로 사용): ").strip()

    # 이메일 중복 체크
    existing = get_person_by_email(email)
    if existing:
        print("이미 해당 이메일로 가입된 사용자가 있습니다.\n")
        return

    address = input("주소(없으면 엔터): ").strip() or None
    birth_date = input("생년월일 (YYYY-MM-DD): ").strip() or None

    # 비밀번호 입력
    while True:
        password = input("비밀번호: ").strip()
        password_confirm = input("비밀번호 확인: ").strip()
        if password != password_confirm:
            print("비밀번호가 일치하지 않습니다.\n")
        else:
            break

    # Person 생성
    person_id = create_person(
        name=name,
        phone=phone,
        email=email,
        address=address,
        birth_date=birth_date,
    )

    # UserAuth 생성
    create_user_auth(person_id, password)
    create_user(person_id)

    print("\n회원가입이 완료되었습니다!\n")


def login():
    print("\n[로그인]")

    email = input("이메일: ").strip()
    password = input("비밀번호: ").strip()

    auth_row = verify_login(email, password)
    if not auth_row:
        return None
    person = get_person_by_email(email)
    if not person:
        print("[오류] Person 정보를 찾을 수 없습니다\n")
        return None
    admin_row = get_admin_by_person_id(person["person_id"])
    is_admin = False
    admin_level = None
    
    if admin_row and admin_row["status"] == "ACTIVE":
        is_admin = True
        admin_level = admin_row["admin_level"]
    current_user = {
        "person_id": person["person_id"],
        "name": person["name"],
        "email": person["email"],
        "is_admin": is_admin,
        "admin_level": admin_level,
    }
    print(f"\n로그인 성공! {current_user['name']} 님 환영합니다.\n")
    return current_user