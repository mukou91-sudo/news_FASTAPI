from passlib.context import CryptContext

# 创建密码上下文
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

# 密码加密
def get_hashed_password(password):
    return pwd_context.hash(password)

# 验证密码是否正确,第一个参数输入的密码，第二个参数存储的密码
def verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)
