"""Initial migration - Create users table with username

Revision ID: 001
Revises: 
Create Date: 2025-11-22

"""
from alembic import op
import sqlalchemy as sa
from werkzeug.security import generate_password_hash


revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_username"), "users", ["username"], unique=True)
    
    # Seed default admin user
    admin_password_hash = generate_password_hash("123456")
    op.execute(
        sa.insert(sa.table("users", 
            sa.column("username"), 
            sa.column("password_hash")
        )).values(username="admin", password_hash=admin_password_hash)
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_users_username"), table_name="users")
    op.drop_table("users")
