import os
import hashlib


def generate_salt() -> str:
    """
    16바이트 랜덤값을 hex 문자열(32자리)로 리턴.
    UserAuth.password_salt (CHAR(32))에 저장.
    """
    return os.urandom(16).hex()


def hash_password(raw_password: str, salt: str) -> str:
    """
    salt + 비밀번호를 이용해 sha256 해시를 생성.
    (과제 수준 데모용)
    """
    data = (salt + raw_password).encode("utf-8")
    return hashlib.sha256(data).hexdigest()

def verify_password(raw_password: str, salt: str, password_hash: str) -> bool:
    """
    입력받은 비밀번호(raw_password)에 같은 salt를 적용해서 해시를 만든 뒤,
    저장된 password_hash와 같은지 비교.
    """
    return hash_password(raw_password, salt) == password_hash