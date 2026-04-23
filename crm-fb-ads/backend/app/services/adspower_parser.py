import re
from typing import Optional, Dict, Any


class AdsPowerRemarkParser:
    """Парсер ремарок из AdsPower для извлечения данных Facebook-аккаунта"""

    @staticmethod
    def parse_remark(remark: str) -> Dict[str, Any]:
        """
        Парсит ремарку и извлекает структурированные данные
        
        Примеры форматов ремарок:
        - email: test@example.com | password: pass123 | page: https://facebook.com/page
        - Ad Account: 123456789 (Account Name) | BM: 987654321 (Business Manager)
        - Pixel: 111222333444555 (Pixel Name)
        - FP: https://fingerprint.com/abc123
        """
        if not remark:
            return {}

        result = {
            "fb_email": None,
            "fb_password": None,
            "page_url": None,
            "fp_urls": [],
            "ad_account_name": None,
            "ad_account_id": None,
            "bm_name": None,
            "bm_id": None,
            "pixel_name": None,
            "pixel_id": None,
        }

        # Парсинг email
        email_match = re.search(r'email[:\s]+([^\s|]+)', remark, re.IGNORECASE)
        if email_match:
            result["fb_email"] = email_match.group(1).strip()

        # Парсинг пароля
        password_match = re.search(r'password[:\s]+([^\s|]+)', remark, re.IGNORECASE)
        if password_match:
            result["fb_password"] = password_match.group(1).strip()

        # Парсинг ссылки на страницу
        page_match = re.search(r'page[:\s]+(https?://[^\s|]+)', remark, re.IGNORECASE)
        if page_match:
            result["page_url"] = page_match.group(1).strip()

        # Парсинг FP ссылок
        fp_matches = re.findall(r'FP[:\s]*(https?://[^\s|]+)', remark, re.IGNORECASE)
        if fp_matches:
            result["fp_urls"] = [fp.strip() for fp in fp_matches]

        # Парсинг Ad Account (формат: ID (Name) или Name (ID))
        ad_account_pattern = r'(?:Ad\s*Account|AD)[:\s]*([^\n|]+)'
        ad_account_match = re.search(ad_account_pattern, remark, re.IGNORECASE)
        if ad_account_match:
            ad_account_str = ad_account_match.group(1).strip()
            # Попытка извлечь ID и имя
            id_name_match = re.search(r'(\d{9,})\s*\(([^)]+)\)', ad_account_str)
            name_id_match = re.search(r'([^(\d]+)\s*\((\d{9,})\)', ad_account_str)
            
            if id_name_match:
                result["ad_account_id"] = id_name_match.group(1)
                result["ad_account_name"] = id_name_match.group(2).strip()
            elif name_id_match:
                result["ad_account_name"] = name_id_match.group(1).strip()
                result["ad_account_id"] = name_id_match.group(2)
            else:
                # Если только ID или только имя
                id_only = re.search(r'\b(\d{9,})\b', ad_account_str)
                if id_only:
                    result["ad_account_id"] = id_only.group(1)
                else:
                    result["ad_account_name"] = ad_account_str

        # Парсинг BM (формат: ID (Name) или Name (ID))
        bm_pattern = r'(?:BM|Business\s*Manager)[:\s]*([^\n|]+)'
        bm_match = re.search(bm_pattern, remark, re.IGNORECASE)
        if bm_match:
            bm_str = bm_match.group(1).strip()
            id_name_match = re.search(r'(\d{9,})\s*\(([^)]+)\)', bm_str)
            name_id_match = re.search(r'([^(\d]+)\s*\((\d{9,})\)', bm_str)
            
            if id_name_match:
                result["bm_id"] = id_name_match.group(1)
                result["bm_name"] = id_name_match.group(2).strip()
            elif name_id_match:
                result["bm_name"] = name_id_match.group(1).strip()
                result["bm_id"] = name_id_match.group(2)
            else:
                id_only = re.search(r'\b(\d{9,})\b', bm_str)
                if id_only:
                    result["bm_id"] = id_only.group(1)
                else:
                    result["bm_name"] = bm_str

        # Парсинг Pixel (формат: ID (Name) или Name (ID))
        pixel_pattern = r'(?:Pixel)[:\s]*([^\n|]+)'
        pixel_match = re.search(pixel_pattern, remark, re.IGNORECASE)
        if pixel_match:
            pixel_str = pixel_match.group(1).strip()
            id_name_match = re.search(r'(\d{12,})\s*\(([^)]+)\)', pixel_str)
            name_id_match = re.search(r'([^(\d]+)\s*\((\d{12,})\)', pixel_str)
            
            if id_name_match:
                result["pixel_id"] = id_name_match.group(1)
                result["pixel_name"] = id_name_match.group(2).strip()
            elif name_id_match:
                result["pixel_name"] = name_id_match.group(1).strip()
                result["pixel_id"] = name_id_match.group(2)
            else:
                id_only = re.search(r'\b(\d{12,})\b', pixel_str)
                if id_only:
                    result["pixel_id"] = id_only.group(1)
                else:
                    result["pixel_name"] = pixel_str

        return result

    @staticmethod
    def validate_email(email: str) -> bool:
        """Проверяет валидность email"""
        if not email:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_ad_account_id(ad_id: str) -> bool:
        """Проверяет валидность ID рекламного аккаунта Facebook"""
        if not ad_id:
            return False
        return re.match(r'^\d{9,}$', ad_id) is not None

    @staticmethod
    def validate_bm_id(bm_id: str) -> bool:
        """Проверяет валидность ID Business Manager"""
        if not bm_id:
            return False
        return re.match(r'^\d{9,}$', bm_id) is not None

    @staticmethod
    def validate_pixel_id(pixel_id: str) -> bool:
        """Проверяет валидность ID Pixel"""
        if not pixel_id:
            return False
        return re.match(r'^\d{12,}$', pixel_id) is not None
