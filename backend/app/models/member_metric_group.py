from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from app.database import Base


class MemberMetricGroup(Base):
    __tablename__ = "member_metric_groups"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("family_members.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)
    category_ids = Column(Text, default="[]")
    metric_ids = Column(Text, default="[]")
    display_order = Column(Integer, default=0)
    is_other = Column(Boolean, default=False)
    section = Column(String(20), default="metrics")
