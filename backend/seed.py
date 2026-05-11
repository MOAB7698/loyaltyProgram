from database.database import SessionLocal, engine
from models import *
from services.auth_service import get_password_hash
from config.settings import settings

def seed_data():
    db = SessionLocal()
    try:
        # Roles
        admin_role = Role(name="admin")
        manager_role = Role(name="manager")
        db.add(admin_role)
        db.add(manager_role)
        db.commit()

        # Permissions
        perms = [
            Permission(name="read_customers"),
            Permission(name="create_customers"),
            Permission(name="update_customers"),
            Permission(name="delete_customers"),
            Permission(name="read_purchases"),
            Permission(name="create_purchases"),
            Permission(name="read_points"),
            Permission(name="manage_rules"),
            Permission(name="manage_notifications"),
            Permission(name="read_stats"),
        ]
        for p in perms:
            db.add(p)
        db.commit()

        # Role permissions
        admin_perms = db.query(Permission).all()
        for p in admin_perms:
            db.add(RolePermission(role_id=admin_role.id, permission_id=p.id))
        db.commit()

        # Admin user
        hashed = get_password_hash(settings.admin_password)
        admin_user = User(
            email=settings.admin_email,
            hashed_password=hashed,
            role_id=admin_role.id,
            is_active=True
        )
        db.add(admin_user)
        db.commit()

        # Sample rule
        rule = Rule(
            name="Purchase over 100",
            condition={"op": ">", "amount": 100},
            points=10
        )
        db.add(rule)
        db.commit()

    finally:
        db.close()

if __name__ == "__main__":
    seed_data()