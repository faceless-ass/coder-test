from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, List
from jose import JWTError, jwt

from app.core.config import settings
from app.core.security import verify_password, get_password_hash
from app.db import get_db
from app.models import User, FacebookAccount, Agency, Proxy, AdsPowerProfile, Notification, Comment
from app.schemas import (
    Token, UserCreate, UserResponse, UserUpdate,
    AgencyCreate, AgencyUpdate, AgencyResponse,
    FacebookAccountCreate, FacebookAccountUpdate, FacebookAccountResponse,
    ProxyCreate, ProxyUpdate, ProxyResponse,
    AdsPowerProfileCreate, AdsPowerProfileUpdate, AdsPowerProfileResponse,
    CommentCreate, CommentResponse, NotificationResponse,
    DashboardStats,
)
from app.core.enums import UserRole, AccountStatus, NotificationType, CommentType

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="CRM для управления Facebook-аккаунтами через AdsPower",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")


# Helper functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise credentials_exception
    return user


def check_admin_role(user: User):
    if user.role not in [UserRole.OWNER, UserRole.HEAD, UserRole.ACCOUNT_MANAGER]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )


# Auth endpoints
@app.post("/api/v1/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    db_user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        role=user_data.role,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.post("/api/v1/auth/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id, "role": user.role.value},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/v1/auth/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


# User endpoints (admin only)
@app.get("/api/v1/users", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin_role(current_user)
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@app.put("/api/v1/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin_role(current_user)
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user


# Agency endpoints
@app.get("/api/v1/agencies", response_model=List[AgencyResponse])
async def list_agencies(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    agencies = db.query(Agency).offset(skip).limit(limit).all()
    return agencies


@app.post("/api/v1/agencies", response_model=AgencyResponse)
async def create_agency(
    agency_data: AgencyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin_role(current_user)
    db_agency = Agency(**agency_data.model_dump())
    db.add(db_agency)
    db.commit()
    db.refresh(db_agency)
    return db_agency


@app.put("/api/v1/agencies/{agency_id}", response_model=AgencyResponse)
async def update_agency(
    agency_id: int,
    agency_data: AgencyUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin_role(current_user)
    db_agency = db.query(Agency).filter(Agency.id == agency_id).first()
    if not db_agency:
        raise HTTPException(status_code=404, detail="Agency not found")
    
    update_data = agency_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_agency, field, value)
    
    db.commit()
    db.refresh(db_agency)
    return db_agency


# Facebook Account endpoints
@app.get("/api/v1/accounts", response_model=List[FacebookAccountResponse])
async def list_accounts(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[AccountStatus] = None,
    agency_id: Optional[int] = None,
    assigned_user_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(FacebookAccount)
    
    if status_filter:
        query = query.filter(FacebookAccount.status == status_filter)
    if agency_id:
        query = query.filter(FacebookAccount.agency_id == agency_id)
    if assigned_user_id:
        query = query.filter(FacebookAccount.assigned_user_id == assigned_user_id)
    
    accounts = query.offset(skip).limit(limit).all()
    return accounts


@app.post("/api/v1/accounts", response_model=FacebookAccountResponse)
async def create_account(
    account_data: FacebookAccountCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin_role(current_user)
    db_account = FacebookAccount(**account_data.model_dump())
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account


@app.put("/api/v1/accounts/{account_id}", response_model=FacebookAccountResponse)
async def update_account(
    account_id: int,
    account_data: FacebookAccountUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin_role(current_user)
    db_account = db.query(FacebookAccount).filter(FacebookAccount.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    update_data = account_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_account, field, value)
    
    db.commit()
    db.refresh(db_account)
    return db_account


# Proxy endpoints
@app.get("/api/v1/proxies", response_model=List[ProxyResponse])
async def list_proxies(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    proxies = db.query(Proxy).offset(skip).limit(limit).all()
    return proxies


@app.post("/api/v1/proxies", response_model=ProxyResponse)
async def create_proxy(
    proxy_data: ProxyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_admin_role(current_user)
    db_proxy = Proxy(**proxy_data.model_dump())
    db.add(db_proxy)
    db.commit()
    db.refresh(db_proxy)
    return db_proxy


# AdsPower Profile endpoints
@app.get("/api/v1/adspower-profiles", response_model=List[AdsPowerProfileResponse])
async def list_adspower_profiles(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profiles = db.query(AdsPowerProfile).offset(skip).limit(limit).all()
    return profiles


# Comment endpoints
@app.get("/api/v1/comments/account/{account_id}", response_model=List[CommentResponse])
async def list_account_comments(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    comments = db.query(Comment).filter(
        Comment.object_type == CommentType.ACCOUNT,
        Comment.object_id == account_id
    ).all()
    return comments


@app.post("/api/v1/comments", response_model=CommentResponse)
async def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_comment = Comment(
        **comment_data.model_dump(),
        author_id=current_user.id
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


# Notification endpoints
@app.get("/api/v1/notifications", response_model=List[NotificationResponse])
async def list_notifications(
    unread_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Notification).filter(Notification.recipient_id == current_user.id)
    if unread_only:
        query = query.filter(Notification.is_read == False)
    notifications = query.all()
    return notifications


# Dashboard endpoint
@app.get("/api/v1/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    total_accounts = db.query(FacebookAccount).count()
    
    # Accounts by status
    accounts_by_status = {}
    for status in AccountStatus:
        count = db.query(FacebookAccount).filter(FacebookAccount.status == status).count()
        accounts_by_status[status.value] = count
    
    # Accounts by agency
    accounts_by_agency = {}
    agencies = db.query(Agency).all()
    for agency in agencies:
        count = db.query(FacebookAccount).filter(FacebookAccount.agency_id == agency.id).count()
        accounts_by_agency[agency.name] = count
    
    risk_accounts = db.query(FacebookAccount).filter(FacebookAccount.status == AccountStatus.RISK).count()
    banned_accounts = db.query(FacebookAccount).filter(FacebookAccount.status == AccountStatus.BAN).count()
    invalid_proxies = db.query(Proxy).filter(Proxy.is_valid == False).count()
    
    total_expenses = db.query(FacebookAccount.expenses).all()
    total_expenses_sum = sum([e[0] or 0 for e in total_expenses])
    
    return DashboardStats(
        total_accounts=total_accounts,
        accounts_by_status=accounts_by_status,
        accounts_by_agency=accounts_by_agency,
        risk_accounts=risk_accounts,
        banned_accounts=banned_accounts,
        invalid_proxies=invalid_proxies,
        total_expenses=total_expenses_sum,
    )


# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
