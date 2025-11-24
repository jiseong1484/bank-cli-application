from services.auth_service import signup, login
from services.profile_service import show_my_profile
from services.account_service import account_menu
from services.card_service import card_menu
from services.transaction_service import cash_menu
from services.admin_service import admin_main_menu


def app_main_menu(current_user: dict) -> None:
    """
    로그인된 사용자용 메인 메뉴.
    - current_user: { person_id, name, email, role }
    """
    while True:
        print("===================================")
        print(f"   🏦 Bank CLI Main - {current_user['name']} 님")
        print("===================================")
        print("1. 내 프로필 보기")
        print("2. 계좌 관리")
        print("3. 입금 / 출금 / 송금")
        print("4. 카드 관리")
        print("9. 로그아웃")
        print("0. 프로그램 종료")

        choice = input("메뉴 선택: ").strip()

        if choice == "1":
            show_my_profile(current_user)
        elif choice == "2":
            account_menu(current_user)
        elif choice == "3":
            cash_menu(current_user)
        elif choice == "4":
            card_menu(current_user)
        elif choice == "9":
            print("\n로그아웃합니다.\n")
            return  # auth_menu로 복귀
        elif choice == "0":
            print("프로그램을 종료합니다.")
            exit(0)
        else:
            print("잘못된 입력입니다. 다시 선택하세요.\n")


def auth_menu() -> dict:
    """
    로그인 / 회원가입 / 종료를 처리하는 초기 메뉴.
    로그인에 성공하면 current_user(dict)를 리턴한다.
    """
    while True:
        print("=========== 로그인/회원가입 ===========")
        print("1. 로그인")
        print("2. 회원가입")
        print("0. 종료")
        choice = input("선택: ").strip()

        if choice == "1":
            user = login()
            if user:
                return user
        elif choice == "2":
            signup()
            # 회원가입 후에는 다시 로그인/회원가입 메뉴로 돌아감
        elif choice == "0":
            print("프로그램을 종료합니다.")
            exit(0)
        else:
            print("잘못된 입력입니다.\n")


def main() -> None:
    """
    프로그램 엔트리 포인트.
    - auth_menu에서 로그인 성공 시 current_user를 받고
    - app_main_menu로 넘겨서 기능을 사용하게 한다.
    - 로그아웃 시 다시 auth_menu로 돌아온다.
    """
    while True:
        current_user = auth_menu()   # 로그인 성공할 때까지 여기서 대기

        if current_user.get("is_admin", False):
            admin_main_menu(current_user)   # 관리자 전용 메뉴
        else:
            app_main_menu(current_user)    # 일반 사용자 메뉴


if __name__ == "__main__":
    main()