# src/app/clients/studentmanage_v3/dependencies.py
# JWT 依赖项（当前用户、角色校验）

from __future__ import annotations

from typing import Annotated, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import SessionLocal, get_db
from .security import decode_token, get_username_from_token, get_role_from_token
from .models_db import StudentUser

# OAuth2 密码承载令牌方案
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v3/auth/login")

def get_db_session() -> Session:
    """获取数据库会话（供依赖注入使用）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ADDED: 获取当前登录用户（基于 JWT）
async def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)],
        db: Annotated[Session, Depends(get_db_session)],
) -> StudentUser :
    """
    从 JWT 中解析用户名，并从数据库加载完整用户对象。
    失败返回 401。
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效或过期的令牌",
        headers={"WWW-Authenticate": "Bearer"},
    )
    username = get_username_from_token(token)
    if username is None:
        raise credentials_exception

    user = db.query(StudentUser).filter(StudentUser.st_username == username).first()
    if user is None:
        raise credentials_exception
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            etail="用户已被禁用",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # ADDED: 获取当前活跃用户（别名，语义更明确）
    get_current_active_user = get_current_user

    # ADDED: 角色权限工厂
    def require_role(*allowed_roles: str):
        """
        用法：
            @router.delete("/{id}")
            def delete(..., current_user: Annotated[StudentUser, Depends(require_role("admin"))]):
        """
        def role_checker(current_user: Annotated[StudentUser, Depends(get_current_user)]) -> StudentUser:
            if current_user.role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"权限不足，需要角色：{allowed_roles}，当前角色：{current_user.role}",
                )
            return current_user
        return role_checker

    # ADDED: 便捷依赖
    require_admin = require_role("admin")
    require_admin_or_teacher = require_role("admin", "teacher")
    require_viewer_or_above = require_role("admin", "teacher", "viewer") 