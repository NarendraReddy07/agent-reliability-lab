from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest

from backend.app.database import Base
from backend.app.models import Dataset
from backend.app.auth_models import User
from backend.app.tenancy import install_tenant_events, set_owner, reset_owner


def test_workspace_queries_and_inserts_are_scoped():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Sessions = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    install_tenant_events(Sessions.class_)
    db = Sessions()
    try:
        first = User(email="first@example.test", username="first", password_hash="x", is_verified=True)
        second = User(email="second@example.test", username="second", password_hash="x", is_verified=True)
        db.add_all([first, second]); db.commit()
        first_id, second_id = first.id, second.id

        ctx = set_owner(first_id)
        try:
            db.add(Dataset(name="First workspace", description="private")); db.commit()
        finally:
            reset_owner(ctx)

        ctx = set_owner(second_id)
        try:
            db.add(Dataset(name="Second workspace", description="private")); db.commit()
            assert [row.name for row in db.query(Dataset).all()] == ["Second workspace"]
            assert db.query(Dataset).filter(Dataset.name == "First workspace").first() is None
        finally:
            reset_owner(ctx)

        ctx = set_owner(first_id)
        try:
            assert [row.name for row in db.query(Dataset).all()] == ["First workspace"]
            with pytest.raises(PermissionError):
                db.add(Dataset(name="Spoofed owner", description="blocked", owner_id=second_id))
                db.flush()
            db.rollback()
        finally:
            reset_owner(ctx)
    finally:
        db.close(); Base.metadata.drop_all(engine); engine.dispose()
