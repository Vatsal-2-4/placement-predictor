"""Adopt the original schema and add assessment submission receipts."""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute('CREATE TABLE IF NOT EXISTS users (\n\tid SERIAL NOT NULL, \n\temail VARCHAR(255) NOT NULL, \n\tname VARCHAR(120) NOT NULL, \n\tpassword_hash VARCHAR(255) NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE NOT NULL, \n\tPRIMARY KEY (id)\n)')
    op.execute('CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users (email)')
    op.execute('ALTER TABLE users ENABLE ROW LEVEL SECURITY')
    op.execute('CREATE TABLE IF NOT EXISTS assessment_attempts (\n\tid SERIAL NOT NULL, \n\tuser_id INTEGER NOT NULL, \n\tkind VARCHAR(30) NOT NULL, \n\tscore INTEGER NOT NULL, \n\ttotal INTEGER NOT NULL, \n\ttopic_scores JSONB NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE\n)')
    op.execute('CREATE INDEX IF NOT EXISTS ix_assessment_attempts_kind ON assessment_attempts (kind)')
    op.execute('CREATE INDEX IF NOT EXISTS ix_assessment_attempts_user_id ON assessment_attempts (user_id)')
    op.execute('ALTER TABLE assessment_attempts ENABLE ROW LEVEL SECURITY')
    op.execute('CREATE TABLE IF NOT EXISTS assessment_receipts (\n\tuser_id INTEGER NOT NULL, \n\tsubmission_id VARCHAR(36) NOT NULL, \n\tresult JSONB NOT NULL, \n\tPRIMARY KEY (user_id, submission_id), \n\tFOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE\n)')
    op.execute('ALTER TABLE assessment_receipts ENABLE ROW LEVEL SECURITY')
    op.execute('CREATE TABLE IF NOT EXISTS plan_actions (\n\tid SERIAL NOT NULL, \n\tuser_id INTEGER NOT NULL, \n\ttext VARCHAR(300) NOT NULL, \n\tcompleted BOOLEAN NOT NULL, \n\tcreated_at TIMESTAMP WITH TIME ZONE NOT NULL, \n\tPRIMARY KEY (id), \n\tFOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE\n)')
    op.execute('CREATE INDEX IF NOT EXISTS ix_plan_actions_user_id ON plan_actions (user_id)')
    op.execute('ALTER TABLE plan_actions ENABLE ROW LEVEL SECURITY')
    op.execute('CREATE TABLE IF NOT EXISTS student_profiles (\n\tuser_id INTEGER NOT NULL, \n\tprofile JSONB NOT NULL, \n\tupdated_at TIMESTAMP WITH TIME ZONE NOT NULL, \n\tPRIMARY KEY (user_id), \n\tFOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE\n)')
    op.execute('ALTER TABLE student_profiles ENABLE ROW LEVEL SECURITY')


def downgrade():
    raise RuntimeError("The baseline may contain pre-existing data and cannot be dropped.")
