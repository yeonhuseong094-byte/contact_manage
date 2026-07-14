# security.py
import secrets
from pwdlib import PasswordHash

# PRD 명세서에 맞춘 Argon2 암호화 해싱 객체 생성
pwd_context = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def generate_session_id() -> str:
    # 64자 무작위 보안 세션 토큰 생성
    return secrets.token_hex(32)