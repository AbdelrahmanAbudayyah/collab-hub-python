"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-04-28
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "skill",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("category", sa.Enum("LANGUAGE", "FRAMEWORK", "TOOL", "CONCEPT", "OTHER"), nullable=False, server_default="OTHER"),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )

    op.create_table(
        "app_user",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("bio", sa.Text),
        sa.Column("profile_pic_url", sa.String(500)),
        sa.Column("linkedin_url", sa.String(500)),
        sa.Column("github_url", sa.String(500)),
        sa.Column("school_name", sa.String(200)),
        sa.Column("custom_skills", sa.JSON),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")),
    )
    op.create_index("idx_user_email", "app_user", ["email"])

    op.create_table(
        "user_skill",
        sa.Column("user_id", sa.BigInteger, sa.ForeignKey("app_user.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("skill_id", sa.BigInteger, sa.ForeignKey("skill.id", ondelete="CASCADE"), primary_key=True),
    )

    op.create_table(
        "project",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("owner_id", sa.BigInteger, sa.ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("max_team_size", sa.SmallInteger, nullable=False, server_default="5"),
        sa.Column("github_url", sa.String(500)),
        sa.Column("status", sa.Enum("RECRUITING", "IN_PROGRESS", "COMPLETED", "ARCHIVED"), nullable=False, server_default="RECRUITING"),
        sa.Column("visibility", sa.Enum("PUBLIC", "UNLISTED"), nullable=False, server_default="PUBLIC"),
        sa.Column("custom_skills", sa.JSON),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")),
    )
    op.create_index("idx_project_owner", "project", ["owner_id"])
    op.create_index("idx_project_status", "project", ["status"])
    op.create_index("idx_project_created", "project", ["created_at"])
    op.execute("ALTER TABLE project ADD FULLTEXT INDEX idx_project_search (title, description)")

    op.create_table(
        "project_skill",
        sa.Column("project_id", sa.BigInteger, sa.ForeignKey("project.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("skill_id", sa.BigInteger, sa.ForeignKey("skill.id", ondelete="CASCADE"), primary_key=True),
    )

    op.create_table(
        "project_task",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("project_id", sa.BigInteger, sa.ForeignKey("project.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column("is_filled", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("idx_task_project", "project_task", ["project_id"])

    op.create_table(
        "project_member",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("project_id", sa.BigInteger, sa.ForeignKey("project.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.BigInteger, sa.ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(100), server_default="Member"),
        sa.Column("joined_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("project_id", "user_id", name="uk_project_user"),
    )
    op.create_index("idx_member_user", "project_member", ["user_id"])

    op.create_table(
        "join_request",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("project_id", sa.BigInteger, sa.ForeignKey("project.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.BigInteger, sa.ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False),
        sa.Column("message", sa.Text),
        sa.Column("status", sa.Enum("PENDING", "APPROVED", "REJECTED", "CANCELLED"), nullable=False, server_default="PENDING"),
        sa.Column("reviewed_at", sa.TIMESTAMP),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.UniqueConstraint("project_id", "user_id", "status", name="uk_request_project_user"),
    )
    op.create_index("idx_request_project_status", "join_request", ["project_id", "status"])
    op.create_index("idx_request_user", "join_request", ["user_id"])

    op.create_table(
        "project_interest",
        sa.Column("user_id", sa.BigInteger, sa.ForeignKey("app_user.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("project_id", sa.BigInteger, sa.ForeignKey("project.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )

    op.create_table(
        "notification",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("recipient_id", sa.BigInteger, sa.ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False),
        sa.Column("type", sa.Enum(
            "JOIN_REQUEST_RECEIVED", "JOIN_REQUEST_APPROVED", "JOIN_REQUEST_REJECTED",
            "MEMBER_LEFT", "MEMBER_REMOVED", "PROJECT_UPDATED",
        ), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("body", sa.Text),
        sa.Column("reference_id", sa.BigInteger),
        sa.Column("reference_type", sa.String(50)),
        sa.Column("is_read", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("idx_notif_recipient_read", "notification", ["recipient_id", "is_read", "created_at"])

    op.create_table(
        "refresh_token",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.BigInteger, sa.ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False),
        sa.Column("token_hash", sa.String(255), nullable=False, unique=True),
        sa.Column("expires_at", sa.TIMESTAMP, nullable=False),
        sa.Column("revoked", sa.Boolean, nullable=False, server_default="0"),
        sa.Column("created_at", sa.TIMESTAMP, nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
    )
    op.create_index("idx_refresh_user", "refresh_token", ["user_id"])
    op.create_index("idx_refresh_expires", "refresh_token", ["expires_at"])

    # Seed skills
    op.execute("""
        INSERT INTO skill (name, category) VALUES
        ('Python', 'LANGUAGE'), ('JavaScript', 'LANGUAGE'), ('TypeScript', 'LANGUAGE'),
        ('Java', 'LANGUAGE'), ('C++', 'LANGUAGE'), ('Go', 'LANGUAGE'),
        ('Rust', 'LANGUAGE'), ('SQL', 'LANGUAGE'),
        ('React', 'FRAMEWORK'), ('Next.js', 'FRAMEWORK'), ('Vue.js', 'FRAMEWORK'),
        ('Angular', 'FRAMEWORK'), ('FastAPI', 'FRAMEWORK'), ('Django', 'FRAMEWORK'),
        ('Spring Boot', 'FRAMEWORK'), ('Node.js', 'FRAMEWORK'), ('Express', 'FRAMEWORK'),
        ('Flutter', 'FRAMEWORK'), ('React Native', 'FRAMEWORK'),
        ('PostgreSQL', 'TOOL'), ('MySQL', 'TOOL'), ('MongoDB', 'TOOL'),
        ('Redis', 'TOOL'), ('Docker', 'TOOL'), ('Kubernetes', 'TOOL'),
        ('AWS', 'TOOL'), ('Git', 'TOOL'), ('GraphQL', 'TOOL'),
        ('Machine Learning', 'CONCEPT'), ('Deep Learning', 'CONCEPT'),
        ('System Design', 'CONCEPT'), ('DevOps', 'CONCEPT'),
        ('Web Scraping', 'OTHER')
    """)


def downgrade() -> None:
    op.drop_table("refresh_token")
    op.drop_table("notification")
    op.drop_table("project_interest")
    op.drop_table("join_request")
    op.drop_table("project_member")
    op.drop_table("project_task")
    op.drop_table("project_skill")
    op.drop_table("project")
    op.drop_table("user_skill")
    op.drop_table("app_user")
    op.drop_table("skill")
