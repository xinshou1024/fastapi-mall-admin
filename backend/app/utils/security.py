import bcrypt


def hash_password(password: str) -> str:
    """对明文密码做 bcrypt 哈希"""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed: str) -> bool:
    """校验明文密码和哈希值是否匹配"""
    return bcrypt.checkpw(plain_password.encode(), hashed.encode())
