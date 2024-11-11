"""sms_delivery_status_update

Revision ID: ac9e67ec4b16
Revises: cd8c284441f3
Create Date: 2024-08-09 08:10:54.659066

"""
from alembic import op

# revision identifiers, used by Alembic.
revision = "ac9e67ec4b16"
down_revision = "cd8c284441f3"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TYPE sms_delivery_status ADD VALUE 'part_sent_to_provider';")


def downgrade() -> None:
    pass
