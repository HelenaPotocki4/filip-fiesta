# Quick Logging Reference

**Doc Type**: Knowledge

## Quick Start

```python
from {{your_package}}.logging_config import get_logger

logger = get_logger(__name__)

# Log messages
logger.info("User logged in")
logger.error("Operation failed")
```

## Log Locations

```text
logs/
├── app.log          # Main log (all messages, rotating)
├── errors.log             # Errors only (rotating)
├── app_daily.log    # Daily log (time-based rotation)
└── app_YYYYMMDD.log # Archived daily logs
```

## Log Levels

| Level    | When to Use              | Example                                  |
| -------- | ------------------------ | ---------------------------------------- |
| DEBUG    | Detailed diagnostic info | `logger.debug("Query returned 10 rows")` |
| INFO     | Important operations     | `logger.info("Sale completed: $45.99")`  |
| WARNING  | Unexpected but handled   | `logger.warning("Low stock: 3 units")`   |
| ERROR    | Operation failed         | `logger.error("Payment failed")`         |
| CRITICAL | System failure           | `logger.critical("DB connection lost")`  |

## Common Patterns

### Basic Logging

```python
from {{your_package}}.logging_config import get_logger

logger = get_logger(__name__)

logger.info(f"Sale created: {receipt_number}")
logger.error(f"Failed to save: {error_msg}")
```

### Performance Tracking

```python
from {{your_package}}.logging_config import get_logger, PerformanceLogger

logger = get_logger(__name__)

with PerformanceLogger(logger, "Database query", threshold_ms=1000):
    result = expensive_operation()
```

### Exception Logging

```python
from {{your_package}}.logging_config import get_logger, log_exception

logger = get_logger(__name__)

@log_exception(logger)
def risky_function():
    return do_something()
```

### Manual Exception Logging

```python
try:
    risky_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
```

## Viewing Logs

### PowerShell Commands

```powershell
# View last 50 lines
Get-Content logs\app.log -Tail 50

# Follow live
Get-Content logs\app.log -Wait -Tail 20

# View errors only
Get-Content logs\errors.log

# Search for keyword
Select-String -Path logs\app.log -Pattern "error"

# Find recent errors
Get-Content logs\errors.log | Select-Object -Last 10
```

## Configuration

### Set Log Level via Environment Variable

```powershell
# Console
$env:LOG_LEVEL_CONSOLE="DEBUG"

# File
$env:LOG_LEVEL_FILE="INFO"

# Run app
python src/gui/main.py
```

### Edit Config File

```python
# src/config.py
class Config:
    LOG_LEVEL_CONSOLE: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_LEVEL_FILE: str = "DEBUG"
    LOG_MAX_BYTES: int = 10 * 1024 * 1024  # 10 MB
    LOG_BACKUP_COUNT: int = 5
```

## Debugging Tips

### Enable Verbose Logging

```powershell
$env:LOG_LEVEL_CONSOLE="DEBUG"
python src/gui/main.py
```

### Check for Errors

```powershell
Get-Content logs\errors.log
```

### Monitor in Real-Time

```powershell
Get-Content logs\app.log -Wait -Tail 20
```

### Find Specific Operations

```powershell
# Find all sales
Select-String -Path logs\app.log -Pattern "Sale completed"

# Find user logins
Select-String -Path logs\app.log -Pattern "User logged in"

# Find slow operations
Select-String -Path logs\app.log -Pattern "SLOW OPERATION"
```

## What Gets Logged

### Automatic

- Application startup/shutdown
- User authentication
- Database connections
- SQL queries (at DEBUG level)
- Slow operations (> 1000ms)
- All exceptions with full traceback

### Manual (in your code)

- Business operations (sales, inventory changes)
- Important state changes
- Validation failures
- User actions

## Best Practices

✅ **DO:**

- Include context: `logger.info(f"Sale completed: {receipt_number}, Total: ${total}")`
- Log exceptions with traceback: `logger.error("Failed", exc_info=True)`
- Use appropriate log levels
- Log important state changes

❌ **DON'T:**

- Log passwords or sensitive data
- Log in tight loops (use DEBUG level)
- Log redundant information
- Forget to log errors

## Common Issues

### Logs Not Created

- Check `logs/` directory exists (auto-created)
- Verify write permissions
- Look for "Logging initialized" message

### Too Verbose

```python
# Increase console level to WARNING
setup_logging(console_level=logging.WARNING)
```

### Not Enough Detail

```python
# Decrease file level to DEBUG
setup_logging(file_level=logging.DEBUG)
```

## Log Format

### Console

```text
HH:MM:SS - LEVEL - message
```

### File

```text
YYYY-MM-DD HH:MM:SS - module_name - LEVEL - [filename:line] - message
```

## File Rotation

- **Size-based**: app.log and errors.log rotate at 10MB
- **Time-based**: Daily logs rotate at midnight
- **Retention**: 5 rotating backups, 30 days of daily logs

## Examples

### Sales Operation

```python
logger.info(f"Sale started: Cashier={cashier_name}")
logger.debug(f"Adding item: {sku}, Qty={qty}, Price=${price}")
logger.info(f"Sale completed: {receipt_number}, Total=${total}")
```

### Error Handling

```python
try:
    result = process_payment(amount)
    logger.info(f"Payment processed: ${amount}")
except PaymentError as e:
    logger.error(f"Payment failed: {e}", exc_info=True)
    raise
```

### Performance Monitoring

```python
with PerformanceLogger(logger, "Generate report", threshold_ms=5000):
    report = generate_daily_report()
```

## Testing

Run the test script to verify logging:

```powershell
python test_logging.py
```
