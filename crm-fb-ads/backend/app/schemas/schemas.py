from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from app.core.enums import (
    UserRole, AgencyType, AccountStatus, ProxyStatus, 
    ProxyType, NotificationType, CommentType
)


# User schemas
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    role: UserRole = UserRole.MEDIA_BUYER


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    last_login: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None
    role: Optional[str] = None


# Agency schemas
class AgencyBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    type: AgencyType
    comments: Optional[str] = None


class AgencyCreate(AgencyBase):
    pass


class AgencyUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[AgencyType] = None
    comments: Optional[str] = None
    is_active: Optional[bool] = None


class AgencyResponse(AgencyBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Facebook Account schemas
class FacebookAccountBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    fb_email: Optional[EmailStr] = None
    fb_password: Optional[str] = None
    page_url: Optional[str] = None
    fp_urls: Optional[str] = None  # JSON array
    
    ad_account_name: Optional[str] = None
    ad_account_id: Optional[str] = None
    bm_name: Optional[str] = None
    bm_id: Optional[str] = None
    pixel_name: Optional[str] = None
    pixel_id: Optional[str] = None
    
    agency_id: Optional[int] = None
    adspower_profile_id: Optional[int] = None
    proxy_id: Optional[int] = None
    
    status: AccountStatus = AccountStatus.PURCHASE
    expenses: float = 0.0
    assigned_user_id: Optional[int] = None
    
    purchase_date: Optional[datetime] = None
    setup_date: Optional[datetime] = None
    assigned_date: Optional[datetime] = None
    archive_date: Optional[datetime] = None
    
    ban_reason: Optional[str] = None
    risk_reason: Optional[str] = None
    archive_reason: Optional[str] = None
    comments_text: Optional[str] = None


class FacebookAccountCreate(FacebookAccountBase):
    pass


class FacebookAccountUpdate(BaseModel):
    name: Optional[str] = None
    fb_email: Optional[EmailStr] = None
    fb_password: Optional[str] = None
    page_url: Optional[str] = None
    fp_urls: Optional[str] = None
    
    ad_account_name: Optional[str] = None
    ad_account_id: Optional[str] = None
    bm_name: Optional[str] = None
    bm_id: Optional[str] = None
    pixel_name: Optional[str] = None
    pixel_id: Optional[str] = None
    
    agency_id: Optional[int] = None
    adspower_profile_id: Optional[int] = None
    proxy_id: Optional[int] = None
    
    status: Optional[AccountStatus] = None
    expenses: Optional[float] = None
    assigned_user_id: Optional[int] = None
    
    purchase_date: Optional[datetime] = None
    setup_date: Optional[datetime] = None
    assigned_date: Optional[datetime] = None
    archive_date: Optional[datetime] = None
    
    ban_reason: Optional[str] = None
    risk_reason: Optional[str] = None
    archive_reason: Optional[str] = None
    comments_text: Optional[str] = None


class FacebookAccountResponse(FacebookAccountBase):
    id: int
    last_synced_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Status History schema
class AccountStatusHistoryBase(BaseModel):
    account_id: int
    old_status: Optional[AccountStatus] = None
    new_status: AccountStatus
    changed_by: Optional[int] = None
    comment: Optional[str] = None


class AccountStatusHistoryResponse(AccountStatusHistoryBase):
    id: int
    changed_at: datetime

    class Config:
        from_attributes = True


# AdsPower Profile schemas
class AdsPowerProfileBase(BaseModel):
    profile_number: Optional[str] = None
    profile_name: Optional[str] = None
    profile_id: Optional[str] = None
    remark: Optional[str] = None
    
    current_proxy_ip: Optional[str] = None
    is_available: bool = True
    open_url: Optional[str] = None
    
    facebook_account_id: Optional[int] = None
    proxy_id: Optional[int] = None


class AdsPowerProfileCreate(AdsPowerProfileBase):
    pass


class AdsPowerProfileUpdate(BaseModel):
    profile_number: Optional[str] = None
    profile_name: Optional[str] = None
    profile_id: Optional[str] = None
    remark: Optional[str] = None
    
    current_proxy_ip: Optional[str] = None
    is_available: Optional[bool] = None
    open_url: Optional[str] = None
    
    facebook_account_id: Optional[int] = None
    proxy_id: Optional[int] = None


class AdsPowerProfileResponse(AdsPowerProfileBase):
    id: int
    last_synced_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Proxy schemas
class ProxyBase(BaseModel):
    ip_host: str = Field(..., min_length=1, max_length=255)
    port: int = Field(..., gt=0, lt=65536)
    login: Optional[str] = None
    password: Optional[str] = None
    proxy_type: ProxyType = ProxyType.HTTPS
    
    agency_id: Optional[int] = None
    status: ProxyStatus = ProxyStatus.ACTIVE
    is_valid: bool = True
    
    adspower_profile_id: Optional[int] = None
    facebook_account_id: Optional[int] = None
    comments_text: Optional[str] = None


class ProxyCreate(ProxyBase):
    pass


class ProxyUpdate(BaseModel):
    ip_host: Optional[str] = None
    port: Optional[int] = None
    login: Optional[str] = None
    password: Optional[str] = None
    proxy_type: Optional[ProxyType] = None
    
    agency_id: Optional[int] = None
    status: Optional[ProxyStatus] = None
    is_valid: Optional[bool] = None
    last_checked_at: Optional[datetime] = None
    
    adspower_profile_id: Optional[int] = None
    facebook_account_id: Optional[int] = None
    comments_text: Optional[str] = None


class ProxyResponse(ProxyBase):
    id: int
    last_checked_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Expense schemas
class ExpenseBase(BaseModel):
    account_id: int
    amount: float = Field(..., gt=0)
    currency: str = "USD"
    expense_date: Optional[datetime] = None
    data_source: Optional[str] = None
    comment: Optional[str] = None


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseUpdate(BaseModel):
    amount: Optional[float] = None
    currency: Optional[str] = None
    expense_date: Optional[datetime] = None
    data_source: Optional[str] = None
    comment: Optional[str] = None


class ExpenseResponse(ExpenseBase):
    id: int
    created_by: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Comment schemas
class CommentBase(BaseModel):
    object_type: CommentType
    object_id: int
    text: str = Field(..., min_length=1)


class CommentCreate(CommentBase):
    pass


class CommentUpdate(BaseModel):
    text: str = Field(..., min_length=1)


class CommentResponse(CommentBase):
    id: int
    author_id: int
    author_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Notification schemas
class NotificationBase(BaseModel):
    notification_type: NotificationType
    object_type: Optional[str] = None
    object_id: Optional[int] = None
    recipient_id: int
    title: str = Field(..., min_length=1, max_length=255)
    message: str = Field(..., min_length=1)


class NotificationCreate(NotificationBase):
    channel: str = "app"


class NotificationUpdate(BaseModel):
    is_read: Optional[bool] = None


class NotificationResponse(NotificationBase):
    id: int
    is_read: bool
    channel: str
    created_at: datetime

    class Config:
        from_attributes = True


# Dashboard schemas
class DashboardStats(BaseModel):
    total_accounts: int = 0
    accounts_by_status: dict = {}
    accounts_by_agency: dict = {}
    risk_accounts: int = 0
    banned_accounts: int = 0
    invalid_proxies: int = 0
    total_expenses: float = 0.0
