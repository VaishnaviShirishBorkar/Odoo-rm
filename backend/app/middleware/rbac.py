from functools import wraps
from fastapi import HTTPException, status


def require_role(*allowed_roles):
    """Decorator that checks if the current user has one of the allowed roles."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            current_user = kwargs.get("current_user")
            if current_user is None:
                for arg in args:
                    if hasattr(arg, "role"):
                        current_user = arg
                        break

            if current_user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )

            if current_user.role.value not in [r.value if hasattr(r, 'value') else r for r in allowed_roles]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Access denied. Required roles: {[r.value if hasattr(r, 'value') else r for r in allowed_roles]}"
                )

            return await func(*args, **kwargs)
        return wrapper
    return decorator


def check_role(user, *allowed_roles):
    """Simple function to check user role, raises HTTPException if not authorized."""
    role_values = [r.value if hasattr(r, 'value') else r for r in allowed_roles]
    if user.role.value not in role_values:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Required roles: {role_values}"
        )
