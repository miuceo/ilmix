import re
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.category import Category
from app.schemas.category import CategoryCreate


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    text = re.sub(r"^-+|-+$", "", text)
    return text


async def get_categories(db: AsyncSession) -> List[Category]:
    result = await db.execute(select(Category).order_by(Category.name))
    return list(result.scalars().all())


async def get_category_by_id(db: AsyncSession, category_id: int) -> Optional[Category]:
    result = await db.execute(select(Category).where(Category.id == category_id))
    return result.scalar_one_or_none()


async def get_category_by_slug(db: AsyncSession, slug: str) -> Optional[Category]:
    result = await db.execute(select(Category).where(Category.slug == slug))
    return result.scalar_one_or_none()


async def create_category(db: AsyncSession, category_in: CategoryCreate) -> Category:
    slug = category_in.slug or slugify(category_in.name)
    # Check if slug exists, if so append count
    existing = await get_category_by_slug(db, slug)
    if existing:
        digit_match = re.findall(r"(\d+)$", slug)
        next_num = int(digit_match[0]) + 1 if digit_match else 1
        slug = f"{slug}-{next_num}"

    category = Category(
        name=category_in.name.strip(),
        slug=slug,
    )
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category
