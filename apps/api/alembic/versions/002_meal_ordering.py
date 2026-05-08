"""add meal ordering tables: menus, menu_items, orders, order_items, audit_logs

Revision ID: 002
Revises: 001
Create Date: 2026-05-08 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Update users role: migrate data first, then swap constraint
    op.drop_constraint("chk_users_role", "users", type_="check")
    op.execute("UPDATE users SET role = 'employee' WHERE role = 'user'")
    op.execute("ALTER TABLE users ALTER COLUMN role SET DEFAULT 'employee'")
    op.create_check_constraint(
        "chk_users_role",
        "users",
        "role IN ('admin', 'employee', 'kitchen')",
    )

    # Menus table
    op.create_table(
        "menus",
        sa.Column("id", sa.UUID(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("cutoff_time", sa.Time(timezone=True), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default="open"),
        sa.Column("created_by", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.CheckConstraint("status IN ('open', 'locked')", name="chk_menus_status"),
    )
    op.create_index("uq_menus_date", "menus", ["date"], unique=True, postgresql_where=sa.text("deleted_at IS NULL"))
    op.create_index("idx_menus_status_date", "menus", ["status", "date"], postgresql_where=sa.text("status = 'open'"))
    op.execute("""
        CREATE TRIGGER set_menus_updated_at BEFORE UPDATE ON menus
        FOR EACH ROW EXECUTE FUNCTION update_updated_at();
    """)

    # Menu items table
    op.create_table(
        "menu_items",
        sa.Column("id", sa.UUID(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("menu_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("available_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["menu_id"], ["menus.id"], ondelete="CASCADE"),
        sa.CheckConstraint("price > 0", name="chk_menu_items_price"),
        sa.CheckConstraint("available_count >= 0", name="chk_menu_items_available_count"),
    )
    op.create_index("idx_menu_items_menu_id", "menu_items", ["menu_id"], postgresql_where=sa.text("deleted_at IS NULL"))
    op.execute("""
        CREATE TRIGGER set_menu_items_updated_at BEFORE UPDATE ON menu_items
        FOR EACH ROW EXECUTE FUNCTION update_updated_at();
    """)

    # Orders table
    op.create_table(
        "orders",
        sa.Column("id", sa.UUID(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("menu_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("total_amount", sa.Numeric(10, 2), nullable=False, server_default=sa.text("0")),
        sa.Column("status", sa.Text(), nullable=False, server_default="placed"),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["menu_id"], ["menus.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.CheckConstraint("status IN ('placed', 'cancelled')", name="chk_orders_status"),
    )
    op.create_index(
        "uq_orders_menu_user",
        "orders",
        ["menu_id", "user_id"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL AND status = 'placed'"),
    )
    op.create_index("idx_orders_menu_id_status", "orders", ["menu_id", "status"], postgresql_where=sa.text("deleted_at IS NULL"))
    op.create_index("idx_orders_user_id_created", "orders", ["user_id", "created_at"], postgresql_where=sa.text("deleted_at IS NULL"))
    op.execute("""
        CREATE TRIGGER set_orders_updated_at BEFORE UPDATE ON orders
        FOR EACH ROW EXECUTE FUNCTION update_updated_at();
    """)

    # Order items table
    op.create_table(
        "order_items",
        sa.Column("id", sa.UUID(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("order_id", sa.UUID(), nullable=False),
        sa.Column("menu_item_id", sa.UUID(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("unit_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["menu_item_id"], ["menu_items.id"], ondelete="RESTRICT"),
        sa.CheckConstraint("quantity >= 1", name="chk_order_items_quantity"),
    )
    op.create_index("idx_order_items_order_id", "order_items", ["order_id"])
    op.create_index("idx_order_items_menu_item_id", "order_items", ["menu_item_id"])
    op.create_index(
        "uq_order_items_order_menu_item",
        "order_items",
        ["order_id", "menu_item_id"],
        unique=True,
    )

    # Audit logs table
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.UUID(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("entity_type", sa.Text(), nullable=False),
        sa.Column("entity_id", sa.UUID(), nullable=False),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("idx_audit_logs_entity", "audit_logs", ["entity_type", "entity_id"])
    op.create_index("idx_audit_logs_user_id", "audit_logs", ["user_id"])
    op.create_index("idx_audit_logs_created_at", "audit_logs", ["created_at"])


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("order_items")

    op.execute("DROP TRIGGER IF EXISTS set_orders_updated_at ON orders")
    op.drop_table("orders")

    op.execute("DROP TRIGGER IF EXISTS set_menu_items_updated_at ON menu_items")
    op.drop_table("menu_items")

    op.execute("DROP TRIGGER IF EXISTS set_menus_updated_at ON menus")
    op.drop_table("menus")

    # Revert users role constraint
    op.execute("UPDATE users SET role = 'user' WHERE role = 'employee'")
    op.execute("ALTER TABLE users ALTER COLUMN role SET DEFAULT 'user'")
    op.drop_constraint("chk_users_role", "users", type_="check")
    op.create_check_constraint(
        "chk_users_role",
        "users",
        "role IN ('user', 'admin')",
    )
