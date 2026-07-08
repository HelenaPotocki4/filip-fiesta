"""
Localization/Translation system for the application.

This module provides internationalization (i18n) support for the application,
allowing UI elements, receipts, and reports to be displayed in different languages.

Also includes regional settings support for:
- Date and time formats
- Number formats (decimal separator, thousands separator)
- Currency formats
"""

import json
import locale
import logging
import sys
from pathlib import Path
from typing import Dict, Optional, Any, Tuple
from datetime import datetime
from decimal import Decimal

from src.utils.logging_config import get_logger

logger = get_logger(__name__)


class TranslationManager:
    """
    Manages translations for the application.
    
    Features:
    - Load translations from JSON files
    - Auto-detect system language
    - Fallback to English for missing translations
    - Support for nested translation keys
    - Cache translations for performance
    """
    
    _instance = None
    _translations: Dict[str, Dict[str, Any]] = {}
    _current_language: str = "en"
    _fallback_language: str = "en"
    _translations_dir: Path = None
    
    def __new__(cls):
        """Singleton pattern to ensure one instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize translation manager."""
        if self._initialized:
            return
            
        # Set translations directory
        # Try multiple locations to support both development and build scenarios
        base_dir = Path(__file__).resolve().parent.parent
        
        # Location 1: Development - src/translations/
        dev_path = base_dir / "translations"
        
        # Location 2: Build (flat structure) - translations/ inside the PyInstaller bundle
        # When frozen with PyInstaller, __file__ points to the .pyc inside the bundle
        # Resource files are accessed via the temporary extraction directory
        if getattr(sys, 'frozen', False):
            # Running as compiled executable (PyInstaller bundle)
            bundle_dir = Path(sys._MEIPASS)  # PyInstaller sets this to the temporary extraction directory
            build_path = bundle_dir / "translations"
        else:
            # Running in development
            build_path = None
        
        # Determine which path to use
        if build_path and build_path.exists():
            self._translations_dir = build_path
            logger.debug(f"Using build translations path: {self._translations_dir}")
        elif dev_path.exists():
            self._translations_dir = dev_path
            logger.debug(f"Using development translations path: {self._translations_dir}")
        else:
            # Fallback: create directory in development location
            self._translations_dir = dev_path
            self._translations_dir.mkdir(exist_ok=True)
            logger.warning(f"Translations directory not found, created: {self._translations_dir}")
        
        # Auto-detect system language
        system_lang = self._detect_system_language()
        
        # Load English (fallback) first
        self._load_language(self._fallback_language)
        
        # Try to load system language if different from English
        if system_lang != self._fallback_language:
            try:
                self._load_language(system_lang)
                self._current_language = system_lang
                logger.info(f"Loaded system language: {system_lang}")
            except FileNotFoundError:
                logger.warning(
                    f"Translation file for {system_lang} not found, using English"
                )
                self._current_language = self._fallback_language
        
        self._initialized = True
        logger.info(f"TranslationManager initialized with language: {self._current_language}")
    
    def _detect_system_language(self) -> str:
        """
        Detect system language from locale settings.
        
        Returns:
            Two-letter language code (e.g., 'en', 'hr', 'de')
        """
        try:
            # Get system locale
            system_locale = locale.getdefaultlocale()[0]
            
            # Check if locale is valid (not 'C' or None)
            if system_locale and system_locale.upper() != 'C':
                # Extract language code (first 2 characters)
                # Examples: 'en_US' -> 'en', 'hr_HR' -> 'hr'
                lang_code = system_locale[:2].lower()
                logger.debug(f"Detected system locale: {system_locale}, language: {lang_code}")
                return lang_code
            
        except Exception as e:
            logger.warning(f"Error detecting system language: {e}")
        
        # Default to English
        return "en"
    
    def _load_language(self, lang_code: str) -> None:
        """
        Load translations for a specific language.
        
        Args:
            lang_code: Two-letter language code (e.g., 'en', 'hr')
            
        Raises:
            FileNotFoundError: If translation file doesn't exist
        """
        translation_file = self._translations_dir / f"{lang_code}.json"
        
        if not translation_file.exists():
            raise FileNotFoundError(
                f"Translation file not found: {translation_file}"
            )
        
        try:
            with open(translation_file, 'r', encoding='utf-8') as f:
                translations = json.load(f)
                self._translations[lang_code] = translations
                logger.info(f"Loaded translations for language: {lang_code}")
                
        except Exception as e:
            logger.error(f"Error loading translation file {translation_file}: {e}")
            raise
    
    def get_available_languages(self) -> Dict[str, str]:
        """
        Get list of available languages.
        
        Returns:
            Dictionary mapping language codes to language names
            Example: {'en': 'English', 'hr': 'Croatian'}
        """
        available = {}
        
        if not self._translations_dir.exists():
            return {'en': 'English'}
        
        for file in self._translations_dir.glob("*.json"):
            lang_code = file.stem
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    translations = json.load(f)
                    # Get language name from meta section
                    language_name = translations.get('meta', {}).get('name', lang_code.upper())
                    available[lang_code] = language_name
            except Exception as e:
                logger.warning(f"Error reading language file {file}: {e}")
        
        return available
    
    def set_language(self, lang_code: str) -> bool:
        """
        Set the current language.
        
        Args:
            lang_code: Two-letter language code
            
        Returns:
            True if language was set successfully, False otherwise
        """
        if lang_code == self._current_language:
            return True
        
        # Check if language is already loaded
        if lang_code not in self._translations:
            try:
                self._load_language(lang_code)
            except FileNotFoundError:
                logger.error(f"Cannot set language {lang_code}: translation file not found")
                return False
        
        self._current_language = lang_code
        logger.info(f"Language changed to: {lang_code}")
        
        return True
    
    def get_current_language(self) -> str:
        """Get the current language code."""
        return self._current_language
    
    def translate(self, key: str, **kwargs) -> str:
        """
        Translate a key to the current language.
        
        Supports nested keys with dot notation (e.g., 'menu.file.open').
        Supports variable substitution with {variable_name}.
        
        Args:
            key: Translation key (e.g., 'login.username' or 'menu.file')
            **kwargs: Variables to substitute in the translation
            
        Returns:
            Translated string, or the key itself if translation not found
            
        Examples:
            tr('login.username')  # Returns translated username label
            tr('welcome.message', name='John')  # Returns "Welcome, John!"
        
        Note:
            Caching is not used for this method due to unhashable **kwargs parameter.
        """
        # Try current language first
        value = self._get_nested_value(
            self._translations.get(self._current_language, {}),
            key
        )
        
        # Fallback to English if not found
        if value is None and self._current_language != self._fallback_language:
            value = self._get_nested_value(
                self._translations.get(self._fallback_language, {}),
                key
            )
            
            if value is not None:
                logger.debug(
                    f"Translation key '{key}' not found in {self._current_language}, "
                    f"using fallback: {self._fallback_language}"
                )
        
        # If still not found, return the key itself
        if value is None:
            logger.warning(f"Translation key not found: {key}")
            return key
        
        # Substitute variables if provided
        if kwargs:
            try:
                return value.format(**kwargs)
            except KeyError as e:
                logger.warning(f"Variable substitution failed for key '{key}': {e}")
                return value
        
        return value
    
    def _get_nested_value(self, data: Dict, key: str) -> Optional[str]:
        """
        Get value from nested dictionary using dot notation.
        
        Args:
            data: Dictionary to search
            key: Dot-separated key path (e.g., 'menu.file.open')
            
        Returns:
            Value if found, None otherwise
        """
        keys = key.split('.')
        current = data
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return None
        
        return current if isinstance(current, str) else None
    
    def has_translation(self, key: str) -> bool:
        """
        Check if a translation exists for a key.
        
        Args:
            key: Translation key
            
        Returns:
            True if translation exists, False otherwise
        """
        return self.translate(key) != key


# Global translation manager instance
_translation_manager = None


def get_translation_manager() -> TranslationManager:
    """Get the global translation manager instance."""
    global _translation_manager
    if _translation_manager is None:
        _translation_manager = TranslationManager()
    return _translation_manager


def tr(key: str, **kwargs) -> str:
    """
    Shorthand function for translating text.
    
    This is the main function used throughout the application.
    
    Args:
        key: Translation key (e.g., 'login.username')
        **kwargs: Variables to substitute in the translation
        
    Returns:
        Translated string
        
    Examples:
        tr('login.username')  # Simple translation
        tr('welcome.message', name='John')  # With variable substitution
        tr('error.product_not_found', sku='ABC123')  # Error message
    """
    return get_translation_manager().translate(key, **kwargs)


def set_language(lang_code: str) -> bool:
    """
    Set the application language.
    
    Args:
        lang_code: Two-letter language code (e.g., 'en', 'hr')
        
    Returns:
        True if successful, False otherwise
    """
    return get_translation_manager().set_language(lang_code)


def get_current_language() -> str:
    """Get the current language code."""
    return get_translation_manager().get_current_language()


def get_available_languages() -> Dict[str, str]:
    """
    Get available languages.
    
    Returns:
        Dictionary mapping language codes to names
    """
    return get_translation_manager().get_available_languages()


class RegionalSettings:
    """
    Manages regional/locale settings for formatting.
    
    Handles:
    - Date and time formats
    - Number formats (decimal/thousands separators)
    - Currency formats
    """
    
    # Regional format definitions
    REGIONAL_FORMATS = {
        'en_US': {
            'name': 'English (United States)',
            'date_format': '%m/%d/%Y',
            'time_format': '%I:%M:%S %p',
            'datetime_format': '%m/%d/%Y %I:%M:%S %p',
            'decimal_separator': '.',
            'thousands_separator': ',',
            'currency_symbol': '$',
            'currency_position': 'before',  # 'before' or 'after'
            'currency_space': False,  # Space between symbol and amount
        },
        'en_GB': {
            'name': 'English (United Kingdom)',
            'date_format': '%d/%m/%Y',
            'time_format': '%H:%M:%S',
            'datetime_format': '%d/%m/%Y %H:%M:%S',
            'decimal_separator': '.',
            'thousands_separator': ',',
            'currency_symbol': '£',
            'currency_position': 'before',
            'currency_space': False,
        },
        'hr_HR': {
            'name': 'Croatian (Croatia)',
            'date_format': '%d.%m.%Y',
            'time_format': '%H:%M:%S',
            'datetime_format': '%d.%m.%Y %H:%M:%S',
            'decimal_separator': ',',
            'thousands_separator': '.',
            'currency_symbol': '€',
            'currency_position': 'after',
            'currency_space': True,
        },
        'de_DE': {
            'name': 'German (Germany)',
            'date_format': '%d.%m.%Y',
            'time_format': '%H:%M:%S',
            'datetime_format': '%d.%m.%Y %H:%M:%S',
            'decimal_separator': ',',
            'thousands_separator': '.',
            'currency_symbol': '€',
            'currency_position': 'after',
            'currency_space': True,
        },
        'fr_FR': {
            'name': 'French (France)',
            'date_format': '%d/%m/%Y',
            'time_format': '%H:%M:%S',
            'datetime_format': '%d/%m/%Y %H:%M:%S',
            'decimal_separator': ',',
            'thousands_separator': ' ',
            'currency_symbol': '€',
            'currency_position': 'after',
            'currency_space': True,
        },
    }
    
    _instance = None
    _current_region: str = 'en_US'
    
    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize regional settings."""
        if self._initialized:
            return
        
        # Auto-detect regional settings from system
        self._current_region = self._detect_system_region()
        self._initialized = True
        logger.info(f"RegionalSettings initialized with region: {self._current_region}")
    
    def _detect_system_region(self) -> str:
        """
        Detect system regional settings.
        
        Returns:
            Region code (e.g., 'en_US', 'hr_HR')
        """
        try:
            system_locale = locale.getdefaultlocale()[0]
            
            # Check if locale is valid (not 'C' or None)
            if system_locale and system_locale.upper() != 'C':
                # Check for exact match first
                if system_locale in self.REGIONAL_FORMATS:
                    return system_locale
                
                # Try to match by language code
                lang_code = system_locale[:2]
                for region_code in self.REGIONAL_FORMATS:
                    if region_code.startswith(lang_code):
                        return region_code
        except Exception as e:
            logger.warning(f"Error detecting system region: {e}")
        
        # Default to en_US
        return 'en_US'
    
    def set_region(self, region_code: str) -> bool:
        """
        Set the current region.
        
        Args:
            region_code: Region code (e.g., 'en_US', 'hr_HR')
            
        Returns:
            True if successful, False if region not supported
        """
        if region_code not in self.REGIONAL_FORMATS:
            logger.error(f"Unsupported region: {region_code}")
            return False
        
        self._current_region = region_code
        logger.info(f"Region changed to: {region_code}")
        
        return True
    
    def get_current_region(self) -> str:
        """Get the current region code."""
        return self._current_region
    
    def get_available_regions(self) -> Dict[str, str]:
        """
        Get available regions.
        
        Returns:
            Dictionary mapping region codes to names
        """
        return {code: info['name'] for code, info in self.REGIONAL_FORMATS.items()}
    
    def get_region_format(self, key: str) -> Any:
        """
        Get a format setting for the current region.
        
        Args:
            key: Format key (e.g., 'date_format', 'decimal_separator')
            
        Returns:
            Format value or None if not found
        """
        return self.REGIONAL_FORMATS.get(self._current_region, {}).get(key)
    
    def format_date(self, date: datetime, format_override: Optional[str] = None) -> str:
        """
        Format a date according to regional settings.
        
        Args:
            date: datetime object
            format_override: Optional format string to override regional default
            
        Returns:
            Formatted date string
        
        Note:
            Caching is not used for this method because datetime objects are unhashable.
        """
        fmt = format_override or self.get_region_format('date_format')
        return date.strftime(fmt)
    
    def format_time(self, time: datetime, format_override: Optional[str] = None) -> str:
        """
        Format a time according to regional settings.
        
        Args:
            time: datetime object
            format_override: Optional format string to override regional default
            
        Returns:
            Formatted time string
        
        Note:
            Caching is not used for this method because datetime objects are unhashable.
        """
        fmt = format_override or self.get_region_format('time_format')
        return time.strftime(fmt)
    
    def format_datetime(self, dt: datetime, format_override: Optional[str] = None) -> str:
        """
        Format a datetime according to regional settings.
        
        Args:
            dt: datetime object
            format_override: Optional format string to override regional default
            
        Returns:
            Formatted datetime string
        
        Note:
            Caching is not used for this method because datetime objects are unhashable.
        """
        fmt = format_override or self.get_region_format('datetime_format')
        return dt.strftime(fmt)
    
    def format_number(self, number: float, decimals: int = 2) -> str:
        """
        Format a number according to regional settings.
        
        Args:
            number: Number to format
            decimals: Number of decimal places
            
        Returns:
            Formatted number string
        
        Note:
            Caching is not used for this method due to float precision issues.
            Two floats that are logically equal may have different hash values.
        """
        decimal_sep = self.get_region_format('decimal_separator')
        thousands_sep = self.get_region_format('thousands_separator')
        
        # Format with specified decimals
        formatted = f"{number:.{decimals}f}"
        
        # Split into integer and decimal parts
        parts = formatted.split('.')
        integer_part = parts[0]
        decimal_part = parts[1] if len(parts) > 1 else ''
        
        # Add thousands separator
        if thousands_sep:
            # Add separator from right to left every 3 digits
            integer_list = list(integer_part)
            for i in range(len(integer_list) - 3, 0, -3):
                integer_list.insert(i, thousands_sep)
            integer_part = ''.join(integer_list)
        
        # Combine with regional decimal separator
        if decimal_part:
            return f"{integer_part}{decimal_sep}{decimal_part}"
        return integer_part
    
    def format_currency(self, amount: float, decimals: int = 2, 
                       symbol_override: Optional[str] = None) -> str:
        """
        Format a currency amount according to regional settings.
        
        Args:
            amount: Amount to format
            decimals: Number of decimal places
            symbol_override: Optional currency symbol to override regional default
            
        Returns:
            Formatted currency string
        
        Note:
            Caching is not used for this method due to float precision issues.
            Two floats that are logically equal may have different hash values.
        """
        # Format the number
        number_str = self.format_number(amount, decimals)
        
        # Get currency settings
        symbol = symbol_override or self.get_region_format('currency_symbol')
        position = self.get_region_format('currency_position')
        space = self.get_region_format('currency_space')
        
        # Build currency string
        space_char = ' ' if space else ''
        
        if position == 'before':
            return f"{symbol}{space_char}{number_str}"
        else:
            return f"{number_str}{space_char}{symbol}"
    
    def parse_number(self, number_str: str) -> Optional[float]:
        """
        Parse a number string according to regional settings.
        
        Args:
            number_str: Number string to parse
            
        Returns:
            Parsed number or None if invalid
        """
        try:
            decimal_sep = self.get_region_format('decimal_separator')
            thousands_sep = self.get_region_format('thousands_separator')
            
            # Remove thousands separator
            cleaned = number_str.replace(thousands_sep, '')
            
            # Replace decimal separator with dot
            cleaned = cleaned.replace(decimal_sep, '.')
            
            return float(cleaned)
        except (ValueError, AttributeError) as e:
            logger.warning(f"Error parsing number '{number_str}': {e}")
            return None


# Global regional settings instance
_regional_settings = None


def get_regional_settings() -> RegionalSettings:
    """Get the global regional settings instance."""
    global _regional_settings
    if _regional_settings is None:
        _regional_settings = RegionalSettings()
    return _regional_settings


def set_region(region_code: str) -> bool:
    """
    Set the application region.
    
    Args:
        region_code: Region code (e.g., 'en_US', 'hr_HR')
        
    Returns:
        True if successful, False otherwise
    """
    return get_regional_settings().set_region(region_code)


def get_current_region() -> str:
    """Get the current region code."""
    return get_regional_settings().get_current_region()


def get_available_regions() -> Dict[str, str]:
    """Get available regions."""
    return get_regional_settings().get_available_regions()


def format_date(date: datetime, format_override: Optional[str] = None) -> str:
    """Format a date according to regional settings."""
    return get_regional_settings().format_date(date, format_override)


def format_time(time: datetime, format_override: Optional[str] = None) -> str:
    """Format a time according to regional settings."""
    return get_regional_settings().format_time(time, format_override)


def format_datetime(dt: datetime, format_override: Optional[str] = None) -> str:
    """Format a datetime according to regional settings."""
    return get_regional_settings().format_datetime(dt, format_override)


def format_number(number: float, decimals: int = 2) -> str:
    """Format a number according to regional settings."""
    return get_regional_settings().format_number(number, decimals)


def format_currency(amount: float, decimals: int = 2, 
                   symbol_override: Optional[str] = None) -> str:
    """Format a currency amount according to regional settings."""
    return get_regional_settings().format_currency(amount, decimals, symbol_override)


def parse_number(number_str: str) -> Optional[float]:
    """Parse a number string according to regional settings."""
    return get_regional_settings().parse_number(number_str)
