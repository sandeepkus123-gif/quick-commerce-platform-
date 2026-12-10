
from app.db.session import SessionLocal
from app.models.category import Category


def seed_categories():
    db = SessionLocal()

    categories = [
        ("Dairy", "Milk, butter, cheese and dairy products"),
        ("Grocery", "Daily grocery essentials"),
        ("Atta and Grains", "Flour, rice and grains"),
        ("Oil and Ghee", "Cooking oils and ghee"),
        ("Snacks", "Snacks and instant food"),
    ]

    try:
        for name, description in categories:
            existing = (
                db.query(Category)
                .filter(Category.name == name)
                .first()
            )

            if not existing:
                db.add(
                    Category(
                        name=name,
                        description=description,
                    )
                )

        db.commit()
        print("Categories seeded successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_categories()
