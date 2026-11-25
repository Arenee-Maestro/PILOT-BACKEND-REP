"""Add role to user

Revision ID: 1897f4801db5
Revises: 880ab5b5e35d
Create Date: 2026-11-20 13:14:55.652830

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1897f4801db5'
down_revision = '880ab5b5e35d'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('role', sa.String(), nullable=True))

    op.execute("UPDATE users SET role = 'user' WHERE role is NULL")

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column('role', nullable=False)

def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('role')

    # ### end Alembic commands ###
