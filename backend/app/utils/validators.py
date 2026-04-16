import re
from typing import Optional

def validate_email(email: str) -> bool:
    """Проверка корректности email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> tuple[bool, Optional[str]]:
    """Проверка сложности пароля"""
    if len(password) < 6:
        return False, "Пароль должен содержать минимум 6 символов"
    if not any(c.isupper() for c in password):
        return False, "Пароль должен содержать хотя бы одну заглавную букву"
    if not any(c.isdigit() for c in password):
        return False, "Пароль должен содержать хотя бы одну цифру"
    return True, None

def validate_username(username: str) -> tuple[bool, Optional[str]]:
    """Проверка имени пользователя"""
    if len(username) < 3:
        return False, "Имя пользователя должно содержать минимум 3 символа"
    if len(username) > 50:
        return False, "Имя пользователя не должно превышать 50 символов"
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Имя пользователя может содержать только буквы, цифры и подчёркивания"
    return True, None

def sanitize_input(text: str) -> str:
    """Очистка входных данных"""
    if not text:
        return ""
    # Удаляем потенциально опасные символы
    dangerous_chars = ['<', '>', '&', '"', "'", '/', '\\']
    for char in dangerous_chars:
        text = text.replace(char, '')
    return text.strip()
