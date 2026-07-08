# Logging System Documentation

## Overview

The application uses a centralized logging configuration that provides comprehensive error tracking, debugging capabilities, and performance monitoring.

## Log Files Location

All log files are stored in the `logs/` directory in the application root:

- **app.log** - Main application log with all messages (rotating, max 10MB)
- **errors.log** - Error and critical messages only (rotating, max 10MB)
- **app_daily.log** - Daily rotating log (kept for 30 days)
- **app_YYYYMMDD.log** - Archived daily logs

## Log Levels

### Console Output

- **Default**: INFO level
- **Environment Variable**: Set `LOG_LEVEL_CONSOLE=DEBUG` for more verbose output

### File Output

- **Default**: DEBUG level
- **Environment Variable**: Set `LOG_LEVEL_FILE=INFO` to reduce verbosity

### Available Levels

- **DEBUG**: Detailed diagnostic information (function entry/exit, variable values)
- **INFO**: Important business operations (user login, sale completed, inventory updated)
- **WARNING**: Unexpected but handled situations (low stock, session timeout)
- **ERROR**: Errors that prevented operation (database failure, payment error)
- **CRITICAL**: System-wide failures (database unavailable, configuration error)

## Log Format

### Console

```
HH:MM:SS - LEVEL - message
```

Example: `14:23:45 - INFO - User logged in: admin`

### File

```
YYYY-MM-DD HH:MM:SS - module_name - LEVEL - [filename:line] - message
```

Example: `2025-12-23 14:23:45 - auth_service - INFO - [auth_service.py:67] - User logged in: admin`

## Using Logging in Code

### Basic Usage

```python
from src.utils.logging_config import get_logger

logger = get_logger(__name__)

# Log messages
logger.debug("Detailed debugging information")
logger.info("Important business operation")
logger.warning("Something unexpected happened")
logger.error("Operation failed")
logger.critical("System failure")
```

### Performance Logging

Track operation performance and log warnings for slow operations:

```python
from src.utils.logging_config import PerformanceLogger, get_logger

logger = get_logger(__name__)

# Log operations that exceed 1000ms threshold
with PerformanceLogger(logger, "Database query", threshold_ms=1000):
    result = expensive_database_query()
```

### Exception Logging

Automatically log exceptions with full traceback:

```python
from src.utils.logging_config import log_exception, get_logger

logger = get_logger(__name__)

@log_exception(logger)
def risky_operation():
    # If this raises an exception, it will be logged with full traceback
    result = do_something_risky()
    return result
```

### Entry/Exit Logging

Log function entry and exit for debugging:

```python
from src.utils.logging_config import log_entry_exit, get_logger

logger = get_logger(__name__)

@log_entry_exit(logger, level=logging.DEBUG)
def complex_function(arg1, arg2):
    # Function entry and exit will be logged with arguments and results
    return arg1 + arg2
```

### Temporary Log Level Changes

Change log level temporarily for a code block:

```python
from src.utils.logging_config import LoggerContext, get_logger
import logging

logger = get_logger(__name__)

# Temporarily increase verbosity
with LoggerContext(logger, logging.DEBUG):
    # Debug messages will be logged here even if normal level is INFO
    logger.debug("This will be logged")
```

## Configuration

### Environment Variables

Set these before starting the application:

```powershell
# Windows PowerShell
$env:LOG_LEVEL_CONSOLE="DEBUG"
$env:LOG_LEVEL_FILE="INFO"
python src/gui/main.py
```

```bash
# Linux/Mac
export LOG_LEVEL_CONSOLE=DEBUG
export LOG_LEVEL_FILE=INFO
python src/gui/main.py
```

### Config File

Edit `src/config.py` to change default settings:

```python
class Config:
    # Logging Configuration
    LOG_DIRECTORY: Path = LOG_DIR
    LOG_LEVEL_CONSOLE: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_LEVEL_FILE: str = "DEBUG"
    LOG_MAX_BYTES: int = 10 * 1024 * 1024  # 10 MB per file
    LOG_BACKUP_COUNT: int = 5  # Keep 5 backup files
```

## Log File Rotation

### Size-Based Rotation

- **app.log** and **errors.log** rotate when they reach 10MB
- Up to 5 backup files are kept (app.log.1, app.log.2, etc.)

### Time-Based Rotation

- **app_daily.log** rotates at midnight
- Daily logs are kept for 30 days
- Format: app_YYYYMMDD.log

## Debugging Tips

### Enable Verbose Logging

```powershell
# Set console to DEBUG for maximum verbosity
$env:LOG_LEVEL_CONSOLE="DEBUG"
python src/gui/main.py
```

### View Real-Time Logs

```powershell
# Windows PowerShell - tail the log file
Get-Content logs\app.log -Wait -Tail 50
```

```bash
# Linux/Mac
tail -f logs/app.log
```

### Filter Error Logs Only

```powershell
# View only errors
Get-Content logs\errors.log
```

### Search Logs

```powershell
# Find specific error
Select-String -Path logs\app.log -Pattern "error_keyword"

# Find all SQL errors
Select-String -Path logs\app.log -Pattern "SQL"
```

## Common Log Patterns

### User Authentication

```
2025-12-23 14:23:45 - auth_service - INFO - [auth_service.py:67] - User logged in: admin
2025-12-23 14:23:50 - auth_service - WARNING - [auth_service.py:52] - Failed login attempt for user: cashier1
```

### Sales Operations

```
2025-12-23 14:25:10 - sales_service - INFO - [sales_service.py:123] - Sale created: RECEIPT-000001
2025-12-23 14:25:11 - inventory_service - INFO - [inventory_service.py:89] - Inventory deducted: Product SKU001, Qty: 2
2025-12-23 14:25:12 - sales_service - INFO - [sales_service.py:234] - Sale completed: RECEIPT-000001, Total: $45.99
```

### Performance Warnings

```
2025-12-23 14:30:15 - report_service - WARNING - [report_service.py:156] - SLOW OPERATION: Generate daily report took 2345.67ms (threshold: 1000ms)
```

### Database Errors

```
2025-12-23 14:35:20 - database - ERROR - [database.py:45] - Database connection failed: timeout
2025-12-23 14:35:21 - sales_service - ERROR - [sales_service.py:301] - Exception in create_sale: [Errno 2] No such file or directory
```

## Maintenance

### Cleaning Old Logs

```powershell
# Remove logs older than 30 days
Get-ChildItem logs\ -Filter *.log* | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-30)} | Remove-Item
```

### Backup Logs

```powershell
# Backup current logs
$date = Get-Date -Format "yyyyMMdd"
Compress-Archive -Path logs\*.log -DestinationPath "backups\logs_$date.zip"
```

## SQLAlchemy Logging

SQLAlchemy logging is set to WARNING by default to reduce noise. To enable SQL query logging:

```python
# In your code or config
import logging
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

This will log all SQL queries to the log files.

## Troubleshooting

### Logs Not Being Created

1. Check that `logs/` directory exists (should be auto-created)
1. Check file permissions
1. Verify logging is initialized: Look for "Logging initialized" message

### Too Much Log Output

1. Increase LOG_LEVEL_CONSOLE to WARNING or ERROR
1. Reduce SQLAlchemy verbosity (already set to WARNING)
1. Increase LOG_MAX_BYTES if files rotate too frequently

### Not Enough Detail

1. Set LOG_LEVEL_FILE to DEBUG
1. Enable SQLAlchemy query logging
1. Add more debug statements in your code

### Performance Impact

- Logging has minimal performance impact at INFO level
- DEBUG level may impact performance in production
- File logging is asynchronous and shouldn't block operations

## Best Practices

1. **Use appropriate log levels**

   - DEBUG: Temporary debugging, development only
   - INFO: Normal operations, important events
   - WARNING: Unexpected but handled
   - ERROR: Failed operations
   - CRITICAL: System failures

1. **Include context in messages**

   ```python
   # Good
   logger.info(f"Sale completed: {receipt_number}, Total: ${total}")

   # Bad
   logger.info("Sale completed")
   ```

1. **Log exceptions with traceback**

   ```python
   try:
       risky_operation()
   except Exception as e:
       logger.error(f"Operation failed: {e}", exc_info=True)
   ```

1. **Don't log sensitive data**

   - Don't log passwords or full credit card numbers
   - Be careful with personal information (GDPR compliance)

1. **Use performance logging for slow operations**

   ```python
   with PerformanceLogger(logger, "Database query", threshold_ms=500):
       result = db.query(Model).all()
   ```

## Integration with Monitoring Tools

The log format is compatible with:

- **Elastic Stack (ELK)**: Parse structured logs
- **Splunk**: Import and analyze logs
- **CloudWatch**: AWS log ingestion
- **Custom monitoring**: Parse log files programmatically

Example log parser regex:

```regex
^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) - ([\w.]+) - (\w+) - \[([^:]+):(\d+)\] - (.+)$
```

Captures: timestamp, module, level, filename, line, message
