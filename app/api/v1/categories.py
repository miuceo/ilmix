from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.schemas.category import CategoryCreate, CategoryResponse
from app.crud import category as crud_category
from app.core.dependencies import require_roles
from app.models.user import User, UserRole

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=List[CategoryResponse])
async def list_categories(
    db: AsyncSession = Depends(get_db)
):
    """List all categories."""
    return await crud_category.get_categories(db)


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_in: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_admin: User = Depends(require_roles([UserRole.ADMIN]))
):
    """Create a new category (Admin only)."""
    # Check if name exists
    categories = await crud_category.get_categories(db)
    if any(c.name.lower() == category_in.name.lower() for c in categories):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A category with this name already exists."
        )
    return await crud_category.create_category(db, category_in)
