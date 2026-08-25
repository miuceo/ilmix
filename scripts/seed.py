import asyncio
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.base import Base
from app.db.session import AsyncSessionLocal, engine
from app.models.user import User, UserRole
from app.models.category import Category
from app.models.course import Course
from app.models.lesson import Lesson
from app.core.security import get_password_hash


async def seed_data():
    print("Starting database seeding...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        # 1. Seed Users
        users_data = [
            {
                "full_name": "Admin User",
                "email": "admin@ilmix.com",
                "role": UserRole.ADMIN,
                "password": "Password123!",
            },
            {
                "full_name": "Sarah Connor (Instructor)",
                "email": "sarah@ilmix.com",
                "role": UserRole.INSTRUCTOR,
                "password": "Password123!",
            },
            {
                "full_name": "John Doe (Student)",
                "email": "student@ilmix.com",
                "role": UserRole.STUDENT,
                "password": "Password123!",
            },
        ]

        user_map = {}
        for u in users_data:
            stmt = select(User).where(User.email == u["email"])
            existing = (await session.execute(stmt)).scalar_one_or_none()
            if not existing:
                user = User(
                    full_name=u["full_name"],
                    email=u["email"],
                    hashed_password=get_password_hash(u["password"]),
                    role=u["role"],
                )
                session.add(user)
                await session.flush()
                user_map[u["email"]] = user
                print(f"Created user: {u['email']} ({u['role'].value})")
            else:
                user_map[u["email"]] = existing
                print(f"User already exists: {u['email']}")

        # 2. Seed Categories
        categories_data = [
            {"name": "Web Development", "slug": "web-development"},
            {"name": "Data Science & AI", "slug": "data-science-ai"},
            {"name": "Design & UI/UX", "slug": "design-ui-ux"},
        ]

        cat_map = {}
        for c in categories_data:
            stmt = select(Category).where(Category.slug == c["slug"])
            existing = (await session.execute(stmt)).scalar_one_or_none()
            if not existing:
                cat = Category(name=c["name"], slug=c["slug"])
                session.add(cat)
                await session.flush()
                cat_map[c["slug"]] = cat
                print(f"Created category: {c['name']}")
            else:
                cat_map[c["slug"]] = existing
                print(f"Category already exists: {c['name']}")

        # 3. Seed Courses & Lessons
        instructor = user_map["sarah@ilmix.com"]
        web_dev_cat = cat_map["web-development"]

        course_slug = "fastapi-production-mastery"
        stmt = select(Course).where(Course.slug == course_slug)
        existing_course = (await session.execute(stmt)).scalar_one_or_none()

        if not existing_course:
            course = Course(
                title="FastAPI Production Mastery",
                slug=course_slug,
                description="Master modern Python backends with FastAPI, SQLAlchemy 2.0, JWT auth, and Docker deployment.",
                price=Decimal("49.99"),
                thumbnail_url="https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5",
                category_id=web_dev_cat.id,
                instructor_id=instructor.id,
                is_published=True,
            )
            session.add(course)
            await session.flush()
            print(f"Created course: {course.title}")

            lessons_data = [
                {
                    "title": "Welcome & Course Overview",
                    "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "order_index": 1,
                    "duration_seconds": 320,
                    "is_preview": True,
                },
                {
                    "title": "FastAPI Core Fundamentals",
                    "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
                    "order_index": 2,
                    "duration_seconds": 950,
                    "is_preview": True,
                },
                {
                    "title": "Async SQLAlchemy 2.0 Deep Dive",
                    "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ElephantsDream.mp4",
                    "order_index": 3,
                    "duration_seconds": 1420,
                    "is_preview": False,
                },
                {
                    "title": "Production Deployment to Render with Docker",
                    "video_url": "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4",
                    "order_index": 4,
                    "duration_seconds": 1100,
                    "is_preview": False,
                },
            ]

            for l in lessons_data:
                lesson = Lesson(
                    course_id=course.id,
                    title=l["title"],
                    video_url=l["video_url"],
                    order_index=l["order_index"],
                    duration_seconds=l["duration_seconds"],
                    is_preview=l["is_preview"],
                )
                session.add(lesson)
                print(f"  Added lesson: {l['title']} (preview={l['is_preview']})")

        await session.commit()
        print("Database seeded successfully!")


if __name__ == "__main__":
    asyncio.run(seed_data())
