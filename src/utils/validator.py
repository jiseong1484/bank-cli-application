def read_amount(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        if not raw.isdigit():
            print("금액은 숫자만 입력해 주세요.")
            continue
        amount = int(raw)
        if amount <= 0:
            print("금액은 0보다 커야 합니다.")
            continue
        return amount