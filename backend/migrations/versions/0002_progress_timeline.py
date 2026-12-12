"""Record assessment difficulty and link practice actions to their source."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("assessment_attempts", sa.Column("difficulty", sa.String(30)))
    op.add_column("plan_actions", sa.Column("completed_at", sa.DateTime(timezone=True)))
    op.add_column("plan_actions", sa.Column("topic", sa.String(120)))
    op.add_column("plan_actions", sa.Column("attempt_id", sa.Integer()))
    op.create_foreign_key("fk_plan_actions_attempt", "plan_actions", "assessment_attempts", ["attempt_id"], ["id"], ondelete="SET NULL")


def downgrade():
    op.drop_constraint("fk_plan_actions_attempt", "plan_actions", type_="foreignkey")
    for column in ("attempt_id", "topic", "completed_at"):
        op.drop_column("plan_actions", column)
    op.drop_column("assessment_attempts", "difficulty")
