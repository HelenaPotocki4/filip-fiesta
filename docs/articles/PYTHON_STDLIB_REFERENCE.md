# Python Stdlib Reference

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Standard Library, os, pathlib, sys, argparse, re, json, datetime, logging, collections, decimal, threading, queue, math
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Quick reference for 12 essential Python standard library modules. Each entry covers the most-used API, key gotchas, and when to prefer it over alternatives.

______________________________________________________________________

## `os` — Operating System Interface

```python
import os

os.getcwd()                     # current working directory
os.chdir('/path/to/dir')        # change directory
os.listdir('.')                 # list directory contents
os.makedirs('a/b/c', exist_ok=True)  # create nested directories
os.remove('file.txt')           # delete file
os.rename('old.txt', 'new.txt') # rename/move file

os.path.join('dir', 'file.txt') # platform-correct path join
os.path.exists('/path')         # True if path exists
os.path.isfile('/path')         # True if it's a file
os.path.isdir('/path')          # True if it's a directory
os.path.basename('/a/b/file.txt')  # 'file.txt'
os.path.dirname('/a/b/file.txt')   # '/a/b'
os.path.splitext('file.txt')       # ('file', '.txt')

os.environ['HOME']              # read environment variable
os.environ.get('DEBUG', 'false')# with default
```

**Prefer `pathlib.Path` for new code** — it's more readable and object-oriented.

______________________________________________________________________

## `pathlib` — Object-Oriented File Paths (Preferred)

```python
from pathlib import Path

p = Path('/usr/local/bin')
p = Path('.')                   # current directory
p = Path.home()                 # home directory
p = Path(__file__).parent       # directory containing current script

# Path composition with / operator
config = Path.home() / '.config' / 'app' / 'settings.json'

# Inspection
p.exists()
p.is_file()
p.is_dir()
p.name          # 'settings.json'
p.stem          # 'settings' (no extension)
p.suffix        # '.json'
p.parent        # Path('/home/user/.config/app')
p.parts         # ('/', 'home', 'user', ...)
str(p)          # '/home/user/.config/app/settings.json'

# File operations
p.read_text(encoding='utf-8')          # read file as string
p.write_text('content', encoding='utf-8')  # write string to file
p.read_bytes()                         # read as bytes
p.write_bytes(b'\x00\x01')

# Directory operations
p.mkdir(parents=True, exist_ok=True)
p.unlink()              # delete file
list(p.iterdir())       # list directory (non-recursive)
list(p.glob('*.py'))    # glob (non-recursive)
list(p.rglob('*.py'))   # recursive glob
```

______________________________________________________________________

## `sys` — Interpreter State

```python
import sys

sys.argv            # list of command-line arguments; [0] is script name
sys.path            # module search path (list of strings)
sys.version         # Python version string
sys.platform        # 'win32', 'linux', 'darwin'
sys.exit(0)         # exit with code (raises SystemExit)
sys.exit("message") # exit with error message to stderr

# Standard streams
sys.stdin           # read from stdin
sys.stdout          # write to stdout
sys.stderr          # write to stderr (unbuffered by default)

print("error", file=sys.stderr)

# Module registry — all imported modules
sys.modules['os']   # the os module object
```

______________________________________________________________________

## `argparse` — Command-Line Argument Parsing

```python
import argparse

parser = argparse.ArgumentParser(
    description='Process files',
    epilog='Example: prog --verbose input.txt'
)

# Positional argument
parser.add_argument('input', help='Input file path')

# Optional flag
parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')

# Option with value
parser.add_argument('-o', '--output', default='result.txt', help='Output file')
parser.add_argument('-n', '--count', type=int, default=10, help='Number of items')

# Multiple values
parser.add_argument('files', nargs='+', help='One or more files')
parser.add_argument('--items', nargs='*', help='Zero or more items')

# Choices
parser.add_argument('--format', choices=['json', 'csv', 'txt'], default='json')

args = parser.parse_args()
args.input          # 'myfile.txt'
args.verbose        # True or False
args.count          # 10 (int, not string)
```

______________________________________________________________________

## `re` — Regular Expressions

```python
import re

# Common functions
re.findall(r'\d+', '12 apples 3 bananas')   # ['12', '3']
re.search(r'\d+', 'abc 123')                # Match object or None
re.match(r'\d+', '123 abc')                 # matches at START only
re.fullmatch(r'\d+', '123')                 # matches ENTIRE string
re.sub(r'\s+', ' ', 'too  many   spaces')   # 'too many spaces'
re.split(r'[,;]\s*', 'a, b; c,d')          # ['a', 'b', 'c', 'd']

# Compile for reuse (faster if pattern used many times)
pattern = re.compile(r'(\d{4})-(\d{2})-(\d{2})')
m = pattern.match('2026-05-31')
m.group(0)    # '2026-05-31' — full match
m.group(1)    # '2026'       — first capture group
m.groups()    # ('2026', '05', '31')

# Flags
re.findall(r'python', text, re.IGNORECASE)
re.findall(r'^start', text, re.MULTILINE)   # ^ matches after each newline

# Named groups
m = re.match(r'(?P<year>\d{4})-(?P<month>\d{2})', '2026-05')
m.group('year')   # '2026'

# Non-greedy
re.findall(r'<.+?>', '<a>text</a>')   # ['<a>', '</a>']
re.findall(r'<.+>',  '<a>text</a>')   # ['<a>text</a>'] — greedy
```

**Use string methods** for simple cases (`str.replace`, `str.split`, `str.startswith`) — `re` adds overhead for patterns that don't need it.

______________________________________________________________________

## `datetime` — Dates and Times

```python
from datetime import date, datetime, timedelta, timezone

# Current date/time
today = date.today()
now = datetime.now()
utcnow = datetime.now(timezone.utc)   # timezone-aware

# Construction
d = date(2026, 5, 31)
dt = datetime(2026, 5, 31, 14, 30, 0)

# Formatting
d.strftime('%Y-%m-%d')             # '2026-05-31'
dt.strftime('%d/%m/%Y %H:%M')     # '31/05/2026 14:30'
datetime.strptime('2026-05-31', '%Y-%m-%d')  # parse string to datetime

# Arithmetic
tomorrow = today + timedelta(days=1)
last_week = today - timedelta(weeks=1)
delta = datetime(2026, 12, 31) - datetime.now()
delta.days         # number of days
delta.total_seconds()

# ISO format
dt.isoformat()                     # '2026-05-31T14:30:00'
datetime.fromisoformat('2026-05-31T14:30:00')
```

**Always use timezone-aware datetimes** for production code that crosses timezones. Naive datetimes (without timezone) are ambiguous.

______________________________________________________________________

## `logging` — Structured Event Logging

```python
import logging

# Basic configuration (call once at app startup)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(name)s %(levelname)s %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)

# Module-level logger (preferred — gives hierarchical names)
logger = logging.getLogger(__name__)

# Log at different levels (ascending severity)
logger.debug("Detailed info for diagnostics")      # DEBUG=10
logger.info("Confirmation that things work")        # INFO=20
logger.warning("Something unexpected, but OK")      # WARNING=30
logger.error("A function couldn't perform its task") # ERROR=40
logger.critical("Serious error, program may stop") # CRITICAL=50

# Include exception traceback
try:
    risky()
except Exception:
    logger.exception("Unexpected error")   # logs ERROR + full traceback

# Log with structured data (use % formatting, not f-strings — lazy evaluation)
logger.info("User %s logged in from %s", user_id, ip_address)
```

**Use `logging` instead of `print()` in production** — log levels allow filtering without code changes, and output can be redirected to files, syslog, or external services.

______________________________________________________________________

## `collections` — Specialized Containers

```python
from collections import deque, Counter, defaultdict, namedtuple, OrderedDict

# deque — double-ended queue; O(1) on both ends
q = deque([1, 2, 3])
q.append(4)          # right end
q.appendleft(0)      # left end
q.pop()              # from right
q.popleft()          # from left  ← use this for FIFO queues (list.pop(0) is O(n))
q.rotate(2)          # rotate right by 2

# Counter — multiset; counts occurrences
c = Counter(['a', 'b', 'a', 'c', 'a', 'b'])
c.most_common(2)     # [('a', 3), ('b', 2)]
c['a']               # 3
c['z']               # 0  (not KeyError)
c.update(['a', 'd']) # increment counts

# defaultdict — dict with a default factory
d = defaultdict(list)
d['key'].append(1)   # no KeyError on missing key

d = defaultdict(int)
for char in 'mississippi':
    d[char] += 1     # d['m']=1, d['i']=4, etc.

# namedtuple — lightweight immutable record
Point = namedtuple('Point', ['x', 'y'])
p = Point(1, 2)
p.x          # 1
p._asdict()  # {'x': 1, 'y': 2}  (plain dict since Python 3.8, not OrderedDict)
# Consider @dataclass for mutable records or richer behavior

# OrderedDict — dict that remembers insertion order (built-in dict does too in 3.7+)
# Use OrderedDict only for move_to_end() and as an LRU cache
od = OrderedDict()
od.move_to_end('key')        # move to end
od.move_to_end('key', last=False)  # move to front
```

______________________________________________________________________

## `decimal` — Exact Decimal Arithmetic

```python
from decimal import Decimal, getcontext

# Float arithmetic accumulates rounding errors
0.1 + 0.2           # 0.30000000000000004

# Decimal is exact (to configured precision)
Decimal('0.1') + Decimal('0.2')   # Decimal('0.3')

# Always pass strings, not floats
Decimal('0.1')      # correct
Decimal(0.1)        # Decimal('0.1000000000000000055511151231257827021181583404541015625')

# Configure precision globally
getcontext().prec = 10

# Rounding
d = Decimal('2.675')
round(d, 2)         # Decimal('2.68')  (banker's rounding — ROUND_HALF_EVEN; 7 is odd, rounds up)

from decimal import ROUND_HALF_UP
d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)  # Decimal('2.68')

# Use for: financial calculations, tax, currency
price = Decimal('19.99')
tax = Decimal('0.08')
total = (price * (1 + tax)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
```

______________________________________________________________________

## `threading` and `queue` — Concurrency

```python
import threading
import queue

# Thread basics — good for I/O-bound work; GIL limits CPU-bound parallelism
def worker(name, q):
    while True:
        item = q.get()
        if item is None:    # sentinel to stop
            break
        process(item)
        q.task_done()

# Thread-safe queue (use instead of list + manual locking for inter-thread data)
task_queue = queue.Queue()
for item in items:
    task_queue.put(item)

thread = threading.Thread(target=worker, args=('worker-1', task_queue), daemon=True)
thread.start()

task_queue.join()   # block until all items processed (task_done called for each)
task_queue.put(None)  # sentinel to stop worker

# Locks — explicit synchronization
lock = threading.Lock()
with lock:                  # context manager; releases on exit (including exceptions)
    shared_resource.update()

# RLock — re-entrant lock; same thread can acquire multiple times
rlock = threading.RLock()

# Event — signal between threads
event = threading.Event()
event.set()         # signal
event.wait()        # block until signaled
event.clear()       # reset
event.is_set()      # check without blocking

# Thread-local storage
local_data = threading.local()
local_data.value = 42   # each thread has its own .value
```

**GIL**: The Global Interpreter Lock means Python threads can't execute Python bytecode in parallel — only one thread runs at a time. Use `threading` for I/O-bound work (network, disk); use `multiprocessing` for CPU-bound work.

______________________________________________________________________

## `math` — Mathematical Functions

```python
import math

math.pi           # 3.141592653589793
math.e            # 2.718281828459045
math.inf          # infinity
math.nan          # not-a-number

math.sqrt(16)     # 4.0
math.ceil(4.3)    # 5
math.floor(4.7)   # 4
math.fabs(-5.5)   # 5.5 (absolute value, always float)
math.factorial(5) # 120
math.gcd(48, 18)  # 6

math.log(100, 10) # 2.0 (log base 10)
math.log2(8)      # 3.0
math.log10(1000)  # 3.0
math.exp(1)       # 2.718... (e**1)

math.sin(math.pi/2)    # 1.0
math.cos(0)            # 1.0
math.degrees(math.pi)  # 180.0
math.radians(180)      # 3.141...

# Float comparison — never use ==
math.isclose(0.1 + 0.2, 0.3)             # True (rel_tol=1e-9 by default)
math.isclose(0.1 + 0.2, 0.3, rel_tol=1e-9, abs_tol=0.0)

# Robust sum for floating point
math.fsum([0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1])  # 1.0 exactly
```

______________________________________________________________________

## Key Points

- Prefer `pathlib.Path` over `os.path` for file system operations — more readable and composable
- Use `logging` instead of `print()` — levels allow filtering without code changes
- Use `queue.Queue` for inter-thread communication — it's thread-safe; manual locking around a list is error-prone
- Use `decimal.Decimal` for financial math — float accumulates rounding errors
- `collections.deque` for queues (`popleft` is O(1)); `Counter` for frequency counting; `defaultdict` for accumulation patterns
- `math.isclose(a, b)` for float equality — never `a == b`
- `datetime.now(timezone.utc)` for timezone-aware timestamps; naive datetimes are ambiguous across timezones
- `argparse` for non-trivial CLIs; simple scripts can use `sys.argv` directly
