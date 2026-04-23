from enum import Enum


class UserRole(str, Enum):
    OWNER = "owner"
    HEAD = "head"
    ACCOUNT_MANAGER = "account_manager"
    TEAMLEAD = "teamlead"
    MEDIA_BUYER = "media_buyer"


class AgencyType(str, Enum):
    ACCOUNTS = "accounts"
    PROXIES = "proxies"
    UNIVERSAL = "universal"


class AccountStatus(str, Enum):
    PURCHASE = "purchase"  # Покупка
    SETUP = "setup"  # Сетап
    PREPARED = "prepared"  # Подготовлен
    ASSIGNED = "assigned"  # Выдан в работу
    ACTIVE = "active"  # Активен
    RISK = "risk"  # Риск
    CHECK = "check"  # Чек
    BAN = "ban"  # Бан
    RECOVERY = "recovery"  # Восстановление
    ARCHIVE = "archive"  # Архив


class ProxyStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    INVALID = "invalid"
    TESTING = "testing"


class ProxyType(str, Enum):
    HTTP = "http"
    HTTPS = "https"
    SOCKS4 = "socks4"
    SOCKS5 = "socks5"


class NotificationType(str, Enum):
    EMAIL_RECEIVED = "email_received"
    ACCOUNT_RISK = "account_risk"
    ACCOUNT_BAN = "account_ban"
    PROXY_INVALID = "proxy_invalid"
    STATUS_CHANGED = "status_changed"
    ACCOUNT_ASSIGNED = "account_assigned"
    SYNC_ERROR = "sync_error"


class CommentType(str, Enum):
    ACCOUNT = "account"
    ADSPower_PROFILE = "adspower_profile"
    PROXY = "proxy"
    AGENCY = "agency"
