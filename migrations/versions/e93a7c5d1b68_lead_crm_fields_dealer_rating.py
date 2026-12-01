"""lead status + crm ref, dealer rating, image listing index

Revision ID: e93a7c5d1b68
Revises: 61e2d4b9f0a7
Create Date: 2022-10-04 17:52:38.016447

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "e93a7c5d1b68"
down_revision = "61e2d4b9f0a7"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "leads", sa.Column("status", sa.String(length=20), server_default="new", nullable=True)
    )
    op.add_column("leads", sa.Column("crm_ref", sa.String(length=64), nullable=True))
    op.add_column("dealers", sa.Column("rating", sa.Numeric(precision=2, scale=1), nullable=True))
    op.create_index(
        op.f("ix_listing_images_listing_id"), "listing_images", ["listing_id"], unique=False
    )


def downgrade():
    op.drop_index(op.f("ix_listing_images_listing_id"), table_name="listing_images")
    op.drop_column("dealers", "rating")
    op.drop_column("leads", "crm_ref")
    op.drop_column("leads", "status")
