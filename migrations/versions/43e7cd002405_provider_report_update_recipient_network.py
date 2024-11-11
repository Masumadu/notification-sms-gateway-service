"""provider_report_update_recipient_network

Revision ID: 43e7cd002405
Revises: 682954260fc5
Create Date: 2024-10-24 15:41:37.921073

"""
from alembic import op

# revision identifiers, used by Alembic.
revision = "43e7cd002405"
down_revision = "682954260fc5"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        """
        UPDATE provider_reports SET recipient_network = CASE
        WHEN LEFT(recipient, 6) IN (
        '+23324', '+23325', '+23329', '+23353', '+23354', '+23355', '+23359'
        ) THEN 'mtn'
        WHEN LEFT(recipient, 6) IN ('+23320', '+23350') THEN 'vodafone'
        WHEN LEFT(recipient, 6) IN (
        '+23326', '+23327', '+23356', '+23357'
        ) THEN 'airtel_tigo' ELSE recipient_network END;
        """
    )


def downgrade() -> None:
    pass
