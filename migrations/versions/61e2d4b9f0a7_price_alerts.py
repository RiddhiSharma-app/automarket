"""price alerts

Revision ID: 61e2d4b9f0a7
Revises: c5f8a3b7e214
Create Date: 2022-05-23 15:37:19.552806

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "61e2d4b9f0a7"
down_revision = "c5f8a3b7e214"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "price_alerts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("listing_id", sa.Integer(), nullable=False),
        sa.Column("target_price", sa.Integer(), nullable=True),
        sa.Column("last_seen_price", sa.Integer(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
        sa.Column("last_notified_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["listing_id"], ["listings.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("price_alerts")
