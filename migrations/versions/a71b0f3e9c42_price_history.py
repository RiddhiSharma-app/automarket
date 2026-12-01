"""price history table

Revision ID: a71b0f3e9c42
Revises: 8c4e1d2a5b33
Create Date: 2021-07-02 09:41:27.330019

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "a71b0f3e9c42"
down_revision = "8c4e1d2a5b33"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "price_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("listing_id", sa.Integer(), nullable=False),
        sa.Column("price", sa.Integer(), nullable=False),
        sa.Column("changed_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["listing_id"], ["listings.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade():
    op.drop_table("price_history")
