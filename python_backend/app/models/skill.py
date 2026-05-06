import enum
from sqlalchemy import BigInteger, String, Enum, TIMESTAMP, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class SkillCategory(str, enum.Enum):
    LANGUAGE = "LANGUAGE"
    FRAMEWORK = "FRAMEWORK"
    TOOL = "TOOL"
    CONCEPT = "CONCEPT"
    OTHER = "OTHER"


class Skill(Base):
    __tablename__ = "skill"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    category: Mapped[SkillCategory] = mapped_column(Enum(SkillCategory), nullable=False, default=SkillCategory.OTHER)
    created_at: Mapped[str] = mapped_column(TIMESTAMP, nullable=False, server_default=text("CURRENT_TIMESTAMP"))
