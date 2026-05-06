from __future__ import annotations

import enum
from typing import List
from sqlalchemy import BigInteger, String, Text, SmallInteger, JSON, TIMESTAMP, Boolean, Enum, Table, Column, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

project_skill = Table(
    "project_skill",
    Base.metadata,
    Column("project_id", BigInteger, ForeignKey("project.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", BigInteger, ForeignKey("skill.id", ondelete="CASCADE"), primary_key=True),
)


class ProjectStatus(str, enum.Enum):
    RECRUITING = "RECRUITING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    ARCHIVED = "ARCHIVED"


class ProjectVisibility(str, enum.Enum):
    PUBLIC = "PUBLIC"
    UNLISTED = "UNLISTED"


class Project(Base):
    __tablename__ = "project"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    max_team_size: Mapped[int] = mapped_column(SmallInteger, nullable=False, server_default=text("5"))
    github_url: Mapped[str | None] = mapped_column(String(500))
    status: Mapped[ProjectStatus] = mapped_column(Enum(ProjectStatus), nullable=False, default=ProjectStatus.RECRUITING)
    visibility: Mapped[ProjectVisibility] = mapped_column(Enum(ProjectVisibility), nullable=False, default=ProjectVisibility.PUBLIC)
    custom_skills: Mapped[list | None] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    updated_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=False, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_id], lazy="selectin")
    skills: Mapped[List["Skill"]] = relationship("Skill", secondary=project_skill, lazy="selectin")
    tasks: Mapped[list["ProjectTask"]] = relationship("ProjectTask", back_populates="project", cascade="all, delete-orphan", lazy="selectin")
    members: Mapped[list["ProjectMember"]] = relationship("ProjectMember", back_populates="project", cascade="all, delete-orphan", lazy="selectin")


class ProjectTask(Base):
    __tablename__ = "project_task"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("project.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    is_filled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=False, server_default=text("CURRENT_TIMESTAMP"))

    project: Mapped["Project"] = relationship("Project", back_populates="tasks")


class ProjectMember(Base):
    __tablename__ = "project_member"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("project.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("app_user.id", ondelete="CASCADE"), nullable=False)
    role: Mapped[str | None] = mapped_column(String(100), server_default=text("'Member'"))
    joined_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=False, server_default=text("CURRENT_TIMESTAMP"))

    project: Mapped["Project"] = relationship("Project", back_populates="members")
    user: Mapped["User"] = relationship("User", lazy="selectin")
