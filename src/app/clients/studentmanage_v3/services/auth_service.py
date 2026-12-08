# src/app/clients/studentmanage_v3/services/auth_service.py
# ADDED: 认证业务逻辑层

from __future__ import annotations

from sqlalchemy.orm import Session
from typing import Any

from ..models_db import StudentUser
from ..security import hash_password, verify_password, create_access_token, create_refresh_token
from ..models import Token

class AuthService:
    """认证服务"""

    def __init__(self, db: Session):
        self.db = db

    def authenticate_user(self, username: str, password: str) -> StudentUser | None:
        user = self.db.query(StudentUser).filter(StudentUser.st_username == username).first()
        if not user:
            return None
        if not verify_password(password, user.st_password):
            return None
        if not user.is_active:
            return None
        return user
    def register_user(self, username: str, password: str, role: str = "viewer") -> StudentUser:
        """注册新用户"""
        existing = self.db.query(StudentUser).filter(StudentUser.st_username == username).first()
        if existing:
            raise ValueError("用户名已存在")
        count = self.db.query(StudentUser).count()
        if count == 0:
            role = "admin"  # 第一个用户自动成为 admin
        user = StudentUser(
            st_username=username,
            st_password=hash_password(password),
            role=role,
            is_active=1,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def create_tokens(self, user: StudentUser) -> Token:
        """为用户生成访问令牌 + 刷新令牌"""
        from datetime import timedelta
        access_token = create_access_token(
            data={"sub": user.st_username, "role": user.role},
            expires_delta=timedelta(minutes=int(__import__("os").environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))),
        )
        refresh_token = create_refresh_token(data={"sub": user.st_username})
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=int(__import__("os").environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "30")) * 60,
        )

    def refresh_access_token(self, refresh_token: str) -> str | None:
        """使用刷新令牌换取新的访问令牌"""
        from jose import JWTError, jwt
        from ..security import SECRET_KEY, ALGORITHM
        try:
            payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
            if payload.get("type") != "refresh":
                return None
            username = payload.get("sub")
            if not username:
                return None
            user = self.db.query(StudentUser).filter(StudentUser.st_username == username).first()
            if not user or not user.is_active:
                return None
            from datetime import timedelta
            return create_access_token(
                data={"sub": user.st_username, "role": user.role},
                expires_delta=timedelta(minutes=int(__import__("os").environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))),
            )
        except JWTError:
            return None