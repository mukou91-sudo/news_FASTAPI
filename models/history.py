from datetime import datetime


from sqlalchemy import Integer, Index, DateTime, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, foreign
from sqlalchemy.testing.schema import mapped_column

from models.news import News
from models.users import User


class Base(DeclarativeBase):
    pass
class History(Base):
    __tablename__ = "history"

    # 创建索引
    __table_args__ = (
        Index('fk_history_user_idx', 'user_id'),
        Index('fk_history_news_idx', 'news_id'),
        Index('idx_view_time', 'view_time'),
    )
    id:Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="浏览历史ID")
    user_id:Mapped[int] = mapped_column(Integer,ForeignKey(User.id),comment="浏览历史用户Id")
    news_id:Mapped[int] = mapped_column(Integer,ForeignKey(News.id),nullable =False,comment = "浏览历史新闻Id")
    view_time :Mapped[datetime] = mapped_column(DateTime,default=datetime.now,comment="浏览时间")

    def __repr__(self):
        return f"<History(id={self.id}, user_id={self.user_id}, news_id={self.news_id}, view_time={self.view_time})>"