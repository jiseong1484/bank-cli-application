from repo.repositories_person import get_person_by_id


def show_my_profile(current_user: dict) -> None:
    """
    현재 로그인한 사용자의 Person 정보를 출력한다.
    current_user 예시: { "person_id": 1, "name": "김지성", "email": "...", "role": "USER" }
    """
    person = get_person_by_id(current_user["person_id"])
    if not person:
        print("[오류]프로필 정보를 찾을 수 없습니다.\n")
        return

    print("\n[내 프로필]")
    print(f"ID: {person['person_id']}")
    print(f"이름: {person['name']}")
    print(f"이메일: {person['email']}")
    print(f"전화번호: {person['phone']}")
    print(f"주소: {person['address']}")
    print(f"생년월일: {person['birth_date']}")
    print(f"가입일: {person['created_at']}")