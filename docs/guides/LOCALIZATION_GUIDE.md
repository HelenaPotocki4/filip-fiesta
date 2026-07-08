# Localization & Internationalization Guide

**Domain**: Localization (l10n) & Internationalization (i18n)\
**Last Updated**: February 3, 2026\
**Part of**: [GitHub Copilot Instructions Knowledge Base](../../.github/copilot-instructions.md)

______________________________________________________________________

## Overview

This guide provides comprehensive patterns for building multilingual applications with proper localization and internationalization support.

**Target Audience**: GitHub Copilot AI agents implementing localization features

**Related Guides**:

- **AL Language**: See `AL_LANGUAGE_GUIDE.md` for AL Labels pattern (mandatory for BC)
- **Python**: See `PYTHON_GUIDE.md` for babel/gettext patterns
- **C#**: See `CSHARP_GUIDE.md` for ResourceManager patterns
- **JavaScript**: See `TYPESCRIPT_GUIDE.md` for i18next patterns

______________________________________________________________________

## 🌍 Localization & Internationalization (i18n)

<!-- TODO: Customize localization system for your framework -->

**CRITICAL: All user-facing strings MUST use localization/translation function.**

### Why Localization Matters

- Supports multiple languages
- Provides better UX for international users
- Makes the application marketable globally
- Maintains consistency across the entire application

### Generic Localization Principles

1. **Externalize all user-facing strings** - Never hardcode UI text
1. **Use translation keys** - Hierarchical, dot-notation keys (e.g., `common.save`, `errors.validation_failed`)
1. **Support variable substitution** - Parameterized translations
1. **Regional formatting** - Numbers, dates, currencies
1. **Right-to-left (RTL) support** - If targeting Arabic, Hebrew, etc.

### Translation Function Naming

**Common names across languages:**

- `tr()` / `t()` - Short form
- `translate()` - Explicit form
- `__()` - PHP/Laravel style
- `$t()` - Vue.js style
- `i18n.t()` - i18next style
- `Label()` - AL Language style

### Example Implementation by Language

**Example for Python (custom system):**

```python
# src/utils/localization.py
from typing import Dict, Optional
import json

class Translator:
    def __init__(self, locale: str = 'en'):
        self.locale = locale
        self.translations = self._load_translations(locale)
    
    def _load_translations(self, locale: str) -> Dict:
        with open(f'translations/{locale}.json') as f:
            return json.load(f)
    
    def tr(self, key: str, **kwargs) -> str:
        """Translate key with optional variable substitution."""
        keys = key.split('.')
        value = self.translations
        for k in keys:
            value = value.get(k, key)
        
        if isinstance(value, str) and kwargs:
            return value.format(**kwargs)
        return value if isinstance(value, str) else key

# Usage
from src.utils.localization import tr

button_text = tr('common.save')
error_msg = tr('errors.validation_failed', field='username')
```

**Example for Python (using babel):**

```python
from flask_babel import gettext as _

# Usage
button_text = _('Save')
error_msg = _('Validation failed for %(field)s', field='username')
```

**Example for C# (ASP.NET Core):**

```csharp
using Microsoft.Extensions.Localization;

public class MyController : Controller
{
    private readonly IStringLocalizer<MyController> _localizer;
    
    public MyController(IStringLocalizer<MyController> localizer)
    {
        _localizer = localizer;
    }
    
    public IActionResult Index()
    {
        var message = _localizer["common.save"];
        var error = _localizer["errors.validation_failed", "username"];
        return View();
    }
}
```

**Example for Java (Spring Boot):**

```java
import org.springframework.context.MessageSource;
import org.springframework.context.i18n.LocaleContextHolder;

@Service
public class MyService {
    private final MessageSource messageSource;
    
    public MyService(MessageSource messageSource) {
        this.messageSource = messageSource;
    }
    
    public String getLocalizedMessage(String key, Object... args) {
        return messageSource.getMessage(key, args, LocaleContextHolder.getLocale());
    }
    
    // Usage
    String message = getLocalizedMessage("common.save");
    String error = getLocalizedMessage("errors.validation_failed", "username");
}
```

**Example for JavaScript/TypeScript (i18next):**

```typescript
import i18n from 'i18next';

// Usage
const buttonText = i18n.t('common.save');
const errorMsg = i18n.t('errors.validation_failed', { field: 'username' });
```

**Example for React:**

```typescript
import { useTranslation } from 'react-i18next';

function MyComponent() {
    const { t } = useTranslation();
    
    return (
        <div>
            <button>{t('common.save')}</button>
            <p>{t('errors.validation_failed', { field: 'username' })}</p>
        </div>
    );
}
```

**Example for AL Language:**

```al
procedure ShowMessage()
var
    MessageTxt: Label 'Save', Comment = 'Button text for save action';
    ErrorMsg: Label 'Validation failed for %1', Comment = '%1 = field name';
begin
    Message(MessageTxt);
    Error(ErrorMsg, 'Username');
end;
```

### Translation File Structure

**Example JSON structure (common):**

```json
{
  "common": {
    "save": "Save",
    "cancel": "Cancel",
    "delete": "Delete",
    "edit": "Edit",
    "search": "Search"
  },
  "errors": {
    "validation_failed": "Validation failed for {field}",
    "not_found": "{entity} not found",
    "unauthorized": "You are not authorized to perform this action"
  },
  "messages": {
    "save_success": "{entity} saved successfully",
    "delete_confirm": "Are you sure you want to delete {entity}?"
  }
}
```

### Where to Use Translation Function

**ALWAYS use for:**

- Button labels
- Menu items
- Dialog titles
- Tab titles
- Table headers
- Form labels
- Error messages
- Success messages
- Validation messages
- Status messages
- Tooltips
- Placeholder text

**NEVER use for:**

- Technical strings (file paths, URLs, SQL queries)
- Empty strings
- Format-only strings (`{0}`, `{}`)
- CSS styles
- Numbers (format separately)
- Punctuation only

### Regional Formatting

**Numbers, Dates, Currencies - Format according to locale:**

**Example for Python:**

```python
from babel.numbers import format_currency, format_decimal
from babel.dates import format_date, format_datetime

# Format currency
amount_str = format_currency(123.45, 'USD', locale='en_US')  # "$123.45"
amount_str = format_currency(123.45, 'EUR', locale='de_DE')  # "123,45 €"

# Format numbers
number_str = format_decimal(1234.56, locale='en_US')  # "1,234.56"
number_str = format_decimal(1234.56, locale='de_DE')  # "1.234,56"

# Format dates
date_str = format_date(datetime.now(), locale='en_US')  # "Jan 15, 2026"
date_str = format_date(datetime.now(), locale='de_DE')  # "15.01.2026"
```

**Example for C#:**

```csharp
using System.Globalization;

// Format currency
var cultureUS = new CultureInfo("en-US");
var cultureDE = new CultureInfo("de-DE");

string amountUS = 123.45m.ToString("C", cultureUS);  // "$123.45"
string amountDE = 123.45m.ToString("C", cultureDE);  // "123,45 €"

// Format dates
DateTime now = DateTime.Now;
string dateUS = now.ToString("d", cultureUS);  // "1/15/2026"
string dateDE = now.ToString("d", cultureDE);  // "15.01.2026"
```

**Example for JavaScript:**

```javascript
// Format currency
const amountUS = new Intl.NumberFormat('en-US', { 
    style: 'currency', 
    currency: 'USD' 
}).format(123.45);  // "$123.45"

const amountDE = new Intl.NumberFormat('de-DE', { 
    style: 'currency', 
    currency: 'EUR' 
}).format(123.45);  // "123,45 €"

// Format dates
const dateUS = new Intl.DateTimeFormat('en-US').format(new Date());  // "1/15/2026"
const dateDE = new Intl.DateTimeFormat('de-DE').format(new Date());  // "15.01.2026"
```

### Code Review Checklist for Localization

**When reviewing code, verify:**

- [ ] All user-facing strings use translation function
- [ ] Translation keys follow naming convention
- [ ] Variables passed correctly (no string concatenation)
- [ ] Technical strings (paths, CSS) don't use translation
- [ ] Translation keys exist in default language file
- [ ] No hardcoded strings in UI components
- [ ] Numbers/dates/currencies use regional formatting
- [ ] All supported languages have translations for new keys

______________________________________________________________________
