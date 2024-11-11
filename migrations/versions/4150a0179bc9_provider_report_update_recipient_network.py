"""provider_report_update_recipient_network

Revision ID: 4150a0179bc9
Revises: 43e7cd002405
Create Date: 2024-10-24 15:47:10.551165

"""
from alembic import op

# revision identifiers, used by Alembic.
revision = "4150a0179bc9"
down_revision = "43e7cd002405"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        UPDATE provider_reports SET recipient_network = CASE
        WHEN LEFT(recipient, 3) IN (
        '024', '025', '029', '053', '054', '055', '059'
        ) THEN 'mtn'
        WHEN LEFT(recipient, 3) IN ('020', '050') THEN 'vodafone'
        WHEN LEFT(recipient, 3) IN (
        '026', '027', '056', '057'
        ) THEN 'airtel_tigo' ELSE recipient_network END;
        """
    )


def downgrade() -> None:
    pass
