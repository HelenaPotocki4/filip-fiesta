# Python Development Guide

**Language**: Python 3.10+\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides Python-specific development patterns, frameworks, and best practices for GitHub Copilot AI agents.

**Target Audience**: GitHub Copilot AI agents working on Python projects

**Related Guides**:

- **Domain Guides** (`docs/domains/`): Testing, Security, Database, Localization, Error Handling, Architecture
- **Universal Patterns**: See main instructions for framework-agnostic patterns

______________________________________________________________________

## Python Ecosystem

### Common Frameworks

- **Web**: Django, Flask, FastAPI, Pyramid
- **GUI**: PyQt6, PySide6, Tkinter, Kivy
- **ORM**: SQLAlchemy, Django ORM, Peewee, Tortoise ORM
- **Testing**: pytest, unittest, nose2
- **Task Queue**: Celery, RQ, Dramatiq
- **API**: FastAPI, Django REST Framework, Flask-RESTful

### Package Management

- **pip** - Standard package installer
- **poetry** - Modern dependency management
- **pipenv** - Pip + virtualenv
- **conda** - Scientific computing packages

______________________________________________________________________

## Code Style & Quality

### PEP 8 Compliance

```python
# Follow PEP 8 style guide
# Max line length: 100 characters
# Use 4 spaces for indentation
# Use snake_case for functions/variables
# Use PascalCase for classes
```

### Type Hints (Required)

```python
from decimal import Decimal
from typing import List, Optional, Dict

def calculate_total(amount: Decimal, tax_rate: float) -> Decimal:
    """Calculate total with tax.
    
    Args:
        amount: Base amount before tax
        tax_rate: Tax rate as decimal (e.g., 0.20 for 20%)
    
    Returns:
        Total amount including tax
    """
    return amount * (1 + Decimal(str(tax_rate)))

def get_active_users(session: Session) -> List[User]:
    """Retrieve all active users."""
    return session.query(User).filter_by(is_active=True).all()
```

### Linters & Analyzers

- **pylint** - Comprehensive Python linter
- **flake8** - Style guide enforcement
- **mypy** - Static type checker
- **black** - Code formatter
- **bandit** - Security issue scanner

**Configuration (pyproject.toml)**:

```toml
[tool.black]
line-length = 100
target-version = ['py310']

[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true

[tool.pylint.messages_control]
max-line-length = 100
```

______________________________________________________________________

## Testing Patterns

### pytest (Recommended)

```python
import pytest
from decimal import Decimal
from myapp.services import PriceCalculator

def test_calculate_total_with_tax():
    """Test price calculation includes tax correctly."""
    # Arrange
    calculator = PriceCalculator()
    amount = Decimal('100.00')
    tax_rate = 0.20
    
    # Act
    result = calculator.calculate_total(amount, tax_rate)
    
    # Assert
    assert result == Decimal('120.00')

@pytest.fixture
def sample_user(db_session):
    """Create sample user for testing."""
    user = User(username="testuser", email="test@example.com")
    db_session.add(user)
    db_session.commit()
    return user

def test_user_authentication(sample_user):
    """Test user can authenticate."""
    assert sample_user.authenticate("correct_password") is True
    assert sample_user.authenticate("wrong_password") is False
```

**See**: `docs/domains/TESTING_GUIDE.md` for comprehensive testing patterns

______________________________________________________________________

## Database (SQLAlchemy)

### Model Definition

```python
from sqlalchemy import Column, Integer, String, Decimal, DateTime, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()

class UserRole(enum.Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.USER)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    orders = relationship("Order", back_populates="user")
```

### Repository Pattern

```python
from sqlalchemy.orm import Session
from typing import List, Optional

class UserRepository:
    """Data access layer for User entities."""
    
    def __init__(self, session: Session):
        self.session = session
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.session.query(User).filter_by(id=user_id).first()
    
    def get_active_users(self) -> List[User]:
        """Get all active users."""
        return self.session.query(User).filter_by(is_active=True).all()
    
    def create(self, user: User) -> User:
        """Create new user."""
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user
    
    def delete(self, user: User) -> None:
        """Delete user (with validation)."""
        # Validate before delete
        if user.orders:
            raise ValueError("Cannot delete user with existing orders")
        
        self.session.delete(user)
        self.session.commit()
```

**See**: `docs/domains/DATABASE_GUIDE.md` for database design patterns

______________________________________________________________________

## Localization (babel)

### Setup

```python
# Install: pip install Babel Flask-Babel (for Flask) or django-babel (for Django)

from flask_babel import Babel, gettext as _

babel = Babel(app)

# Use translation function
def create_user(username: str) -> User:
    if User.query.filter_by(username=username).first():
        raise ValueError(_("errors.user_already_exists"))
    
    user = User(username=username)
    db.session.add(user)
    db.session.commit()
    
    print(_("messages.user_created", username=username))
    return user
```

### Translation Files

```
translations/
├── en/
│   └── LC_MESSAGES/
│       ├── messages.po
│       └── messages.mo
├── es/
│   └── LC_MESSAGES/
│       ├── messages.po
│       └── messages.mo
```

**See**: `docs/domains/LOCALIZATION_GUIDE.md` for localization patterns

______________________________________________________________________

## Error Handling

### Custom Exceptions

```python
class ApplicationError(Exception):
    """Base exception for application errors."""
    pass

class ValidationError(ApplicationError):
    """Data validation failed."""
    pass

class NotFoundError(ApplicationError):
    """Resource not found."""
    pass

class PermissionError(ApplicationError):
    """User lacks permission."""
    pass

# Usage
def get_user(user_id: int) -> User:
    user = User.query.get(user_id)
    if not user:
        raise NotFoundError(f"User {user_id} not found")
    return user
```

### Error Handling Pattern

```python
from myapp.utils.logging import get_logger

logger = get_logger(__name__)

def process_order(order_id: int) -> Order:
    try:
        order = Order.query.get(order_id)
        if not order:
            raise NotFoundError(f"Order {order_id} not found")
        
        order.process()
        db.session.commit()
        
        logger.info(f"Order {order_id} processed successfully")
        return order
        
    except ValidationError as e:
        logger.warning(f"Order {order_id} validation failed: {e}")
        raise
    except Exception as e:
        logger.error(f"Order {order_id} processing failed: {e}", exc_info=True)
        db.session.rollback()
        raise ApplicationError("Order processing failed") from e
```

**See**: `docs/domains/ERROR_HANDLING_GUIDE.md` for error handling patterns

______________________________________________________________________

## Security

### Password Hashing (bcrypt)

```python
import bcrypt

def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
```

### RBAC Enforcement

```python
from functools import wraps
from flask import g, abort

def require_permission(permission: str):
    """Decorator to enforce permission checks."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not g.current_user:
                abort(401)  # Unauthorized
            
            if not g.current_user.has_permission(permission):
                abort(403)  # Forbidden
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# Usage
@app.route('/users/<int:user_id>', methods=['DELETE'])
@require_permission('users.delete')
def delete_user(user_id: int):
    """Delete user (requires permission)."""
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return '', 204
```

**See**: `docs/domains/SECURITY_GUIDE.md` for security patterns

______________________________________________________________________

## Logging

### Centralized Logging

```python
import logging
from logging.handlers import RotatingFileHandler
import os

def setup_logging(app):
    """Configure application logging."""
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = RotatingFileHandler(
        'logs/app.log',
        maxBytes=10240000,  # 10MB
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    
    app.logger.setLevel(logging.INFO)
    app.logger.info('Application startup')

# Usage
from flask import current_app as app

app.logger.info(f"User {user_id} logged in")
app.logger.warning(f"Failed login attempt for {username}")
app.logger.error(f"Database connection failed", exc_info=True)
```

______________________________________________________________________

## Virtual Environments

### venv (Standard Library)

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### poetry (Recommended)

```bash
# Install poetry
pip install poetry

# Initialize project
poetry init

# Add dependencies
poetry add flask sqlalchemy

# Install dependencies
poetry install

# Activate shell
poetry shell
```

______________________________________________________________________

## Deployment

### Production Server

- **Gunicorn** (WSGI) - For Flask, Django
- **Uvicorn** (ASGI) - For FastAPI
- **uWSGI** - Legacy option

```bash
# Gunicorn (Flask/Django)
gunicorn -w 4 -b 0.0.0.0:8000 myapp:app

# Uvicorn (FastAPI)
uvicorn myapp:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8000", "myapp:app"]
```

______________________________________________________________________

## Quick Reference

**Common Commands**:

```bash
# Run application
python app.py                    # Development
flask run                        # Flask dev server
python manage.py runserver       # Django dev server
uvicorn main:app --reload       # FastAPI dev server

# Testing
pytest                           # Run tests
pytest --cov=myapp              # With coverage
pytest -v                        # Verbose

# Linting
pylint myapp/                    # Check code quality
flake8 myapp/                    # Check PEP 8
mypy myapp/                      # Type checking
black myapp/                     # Format code

# Dependencies
pip install -r requirements.txt  # Install deps
pip freeze > requirements.txt    # Save deps
poetry install                   # Poetry install
poetry add package-name          # Add package
```

**Project Structure**:

```
myproject/
├── myapp/                  # Application package
│   ├── __init__.py
│   ├── models/            # Database models
│   ├── services/          # Business logic
│   ├── api/              # API routes
│   ├── utils/            # Utilities
│   └── config.py         # Configuration
├── tests/                 # Test suite
├── requirements.txt       # Dependencies
├── pyproject.toml        # Poetry config
├── setup.py              # Package setup
└── README.md
```

______________________________________________________________________

**Navigation**: [← Back to Languages](./README.md) | [↑ Main Instructions](../../.github/copilot-instructions.md) | [→ Domain Guides](../domains/)

**Last Updated**: February 3, 2026
