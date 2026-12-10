"""Add an optional delivery estimate to platform prices."""

from alembic import op
import sqlalchemy as sa

revision = "b42ec619c811"
down_revision = "aa6be2ee4883"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("product_prices", sa.Column("delivery_minutes", sa.Integer()))


def downgrade():
    op.drop_column("product_prices", "delivery_minutes")
