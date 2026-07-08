"""Date range utilities for reports."""

from datetime import date, timedelta
from typing import Tuple
from enum import Enum


class DateRangePreset(Enum):
    """Predefined date range presets."""
    TODAY = "today"
    YESTERDAY = "yesterday"
    LAST_7_DAYS = "last_7_days"
    THIS_WEEK = "this_week"
    LAST_WEEK = "last_week"
    THIS_MONTH = "this_month"
    LAST_MONTH = "last_month"
    CUSTOM = "custom"


class DateRangeHelper:
    """Helper for date range calculations."""
    
    @staticmethod
    def get_preset_range(preset: DateRangePreset) -> Tuple[date, date]:
        """
        Get date range for preset.
        
        Args:
            preset: DateRangePreset enum value
            
        Returns:
            Tuple of (from_date, to_date)
        """
        today = date.today()
        
        if preset == DateRangePreset.TODAY:
            return today, today
        
        elif preset == DateRangePreset.YESTERDAY:
            yesterday = today - timedelta(days=1)
            return yesterday, yesterday
        
        elif preset == DateRangePreset.LAST_7_DAYS:
            return today - timedelta(days=6), today
        
        elif preset == DateRangePreset.THIS_WEEK:
            # Monday of current week to today
            monday = today - timedelta(days=today.weekday())
            return monday, today
        
        elif preset == DateRangePreset.LAST_WEEK:
            # Monday to Sunday of last week
            last_monday = today - timedelta(days=today.weekday() + 7)
            last_sunday = last_monday + timedelta(days=6)
            return last_monday, last_sunday
        
        elif preset == DateRangePreset.THIS_MONTH:
            # First day of current month to today
            first_day = date(today.year, today.month, 1)
            return first_day, today
        
        elif preset == DateRangePreset.LAST_MONTH:
            # First to last day of previous month
            first_of_current = date(today.year, today.month, 1)
            last_of_previous = first_of_current - timedelta(days=1)
            first_of_previous = date(last_of_previous.year, last_of_previous.month, 1)
            return first_of_previous, last_of_previous
        
        else:  # CUSTOM
            return today, today
    
    @staticmethod
    def validate_date_range(from_date: date, to_date: date, max_days: int = 365) -> Tuple[bool, str]:
        """
        Validate date range.
        
        Args:
            from_date: Start date
            to_date: End date
            max_days: Maximum allowed days in range
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        today = date.today()
        
        # From date must be <= To date
        if from_date > to_date:
            return False, "From date must be before or equal to To date"
        
        # Dates cannot be in future
        if from_date > today:
            return False, "From date cannot be in the future"
        
        if to_date > today:
            return False, "To date cannot be in the future"
        
        # Check max range
        days_diff = (to_date - from_date).days
        if days_diff > max_days:
            return False, f"Date range cannot exceed {max_days} days"
        
        return True, ""
    
    @staticmethod
    def format_date_range(from_date: date, to_date: date, format_str: str = "%b %d, %Y") -> str:
        """
        Format date range for display.
        
        Args:
            from_date: Start date
            to_date: End date
            format_str: Date format string
            
        Returns:
            Formatted date range string
        """
        if from_date == to_date:
            return from_date.strftime(format_str)
        else:
            return f"{from_date.strftime(format_str)} - {to_date.strftime(format_str)}"
