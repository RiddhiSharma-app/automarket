"""listing status, views, extra indexes

Revision ID: c5f8a3b7e214
Revises: 2d9e6c1f8a05
Create Date: 2022-01-11 11:08:44.209183

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "c5f8a3b7e214"
down_revision = "2d9e6c1f8a05"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "listings",
        sa.Column("status", sa.String(length=20), server_default="active", nullable=False),
    )
    op.add_column(
        "listings",
        sa.Column("views", sa.Integer(), server_default="0", nullable=False),
    )
    op.create_index(op.f("ix_listings_price"), "listings", ["price"], unique=False)
    op.create_index(op.f("ix_listings_year"), "listings", ["year"], unique=False)


def downgrade():
    op.drop_index(op.f("ix_listings_year"), table_name="listings")
    op.drop_index(op.f("ix_listings_price"), table_name="listings")
    op.drop_column("listings", "views")
    op.drop_column("listings", "status")
