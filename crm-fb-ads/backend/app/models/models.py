import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db import Base
from app.core.enums import UserRole, AgencyType, AccountStatus, ProxyStatus, ProxyType, NotificationType, CommentType


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.MEDIA_BUYER, nullable=False)
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    assigned_accounts = relationship("FacebookAccount", back_populates="assigned_user")
    comments = relationship("Comment", back_populates="author")
    notifications = relationship("Notification", back_populates="recipient")


class Agency(Base):
    __tablename__ = "agencies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    type = Column(SQLEnum(AgencyType), nullable=False)
    comments = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    accounts = relationship("FacebookAccount", back_populates="agency", foreign_keys="FacebookAccount.agency_id")
    proxies = relationship("Proxy", back_populates="agency")


class FacebookAccount(Base):
    __tablename__ = "facebook_accounts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    fb_email = Column(String(255), nullable=True)
    fb_password = Column(String(255), nullable=True)
    page_url = Column(String(500), nullable=True)
    fp_urls = Column(Text, nullable=True)  # JSON array of FP URLs
    
    ad_account_name = Column(String(255), nullable=True)
    ad_account_id = Column(String(100), nullable=True)
    bm_name = Column(String(255), nullable=True)
    bm_id = Column(String(100), nullable=True)
    pixel_name = Column(String(255), nullable=True)
    pixel_id = Column(String(100), nullable=True)
    
    agency_id = Column(Integer, ForeignKey("agencies.id"), nullable=True)
    adspower_profile_id = Column(Integer, ForeignKey("adspower_profiles.id"), nullable=True, unique=True)
    proxy_id = Column(Integer, ForeignKey("proxies.id"), nullable=True)
    
    status = Column(SQLEnum(AccountStatus), default=AccountStatus.PURCHASE, nullable=False)
    expenses = Column(Float, default=0.0)
    assigned_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    purchase_date = Column(DateTime, nullable=True)
    setup_date = Column(DateTime, nullable=True)
    assigned_date = Column(DateTime, nullable=True)
    archive_date = Column(DateTime, nullable=True)
    
    ban_reason = Column(Text, nullable=True)
    risk_reason = Column(Text, nullable=True)
    archive_reason = Column(Text, nullable=True)
    comments_text = Column(Text, nullable=True)
    
    last_synced_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    agency = relationship("Agency", back_populates="accounts", foreign_keys=[agency_id])
    adspower_profile = relationship("AdsPowerProfile", back_populates="facebook_account")
    proxy = relationship("Proxy", back_populates="facebook_account")
    assigned_user = relationship("User", back_populates="assigned_accounts")
    
    status_history = relationship("AccountStatusHistory", back_populates="account", cascade="all, delete-orphan")
    expenses_history = relationship("Expense", back_populates="account", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="account_object", cascade="all, delete-orphan")


class AccountStatusHistory(Base):
    __tablename__ = "account_status_history"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("facebook_accounts.id"), nullable=False)
    old_status = Column(SQLEnum(AccountStatus), nullable=True)
    new_status = Column(SQLEnum(AccountStatus), nullable=False)
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    comment = Column(Text, nullable=True)
    changed_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    account = relationship("FacebookAccount", back_populates="status_history")
    user = relationship("User")


class AdsPowerProfile(Base):
    __tablename__ = "adspower_profiles"

    id = Column(Integer, primary_key=True, index=True)
    profile_number = Column(String(50), nullable=True)
    profile_name = Column(String(255), nullable=True)
    profile_id = Column(String(100), nullable=True, unique=True)
    remark = Column(Text, nullable=True)
    
    current_proxy_ip = Column(String(100), nullable=True)
    is_available = Column(Boolean, default=True)
    open_url = Column(String(500), nullable=True)
    
    facebook_account_id = Column(Integer, ForeignKey("facebook_accounts.id"), nullable=True, unique=True)
    proxy_id = Column(Integer, ForeignKey("proxies.id"), nullable=True)
    
    last_synced_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    facebook_account = relationship("FacebookAccount", back_populates="adspower_profile")
    proxy = relationship("Proxy", back_populates="adspower_profile")


class Proxy(Base):
    __tablename__ = "proxies"

    id = Column(Integer, primary_key=True, index=True)
    ip_host = Column(String(255), nullable=False)
    port = Column(Integer, nullable=False)
    login = Column(String(100), nullable=True)
    password = Column(String(100), nullable=True)
    proxy_type = Column(SQLEnum(ProxyType), default=ProxyType.HTTPS)
    
    agency_id = Column(Integer, ForeignKey("agencies.id"), nullable=True)
    status = Column(SQLEnum(ProxyStatus), default=ProxyStatus.ACTIVE)
    is_valid = Column(Boolean, default=True)
    last_checked_at = Column(DateTime, nullable=True)
    
    adspower_profile_id = Column(Integer, ForeignKey("adspower_profiles.id"), nullable=True, unique=True)
    facebook_account_id = Column(Integer, ForeignKey("facebook_accounts.id"), nullable=True)
    
    comments_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    agency = relationship("Agency", back_populates="proxies")
    adspower_profile = relationship("AdsPowerProfile", back_populates="proxy")
    facebook_account = relationship("FacebookAccount", back_populates="proxy")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("facebook_accounts.id"), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="USD")
    expense_date = Column(DateTime, default=datetime.datetime.utcnow)
    data_source = Column(String(100), nullable=True)
    comment = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    account = relationship("FacebookAccount", back_populates="expenses_history")
    user = relationship("User")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    object_type = Column(SQLEnum(CommentType), nullable=False)
    object_id = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    author = relationship("User", back_populates="comments")
    account_object = relationship("FacebookAccount", back_populates="comments", foreign_keys=[object_id], primaryjoin="and_(Comment.object_id==FacebookAccount.id, Comment.object_type=='account')")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    notification_type = Column(SQLEnum(NotificationType), nullable=False)
    object_type = Column(String(50), nullable=True)
    object_id = Column(Integer, nullable=True)
    recipient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    channel = Column(String(50), default="app")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    recipient = relationship("User", back_populates="notifications")
