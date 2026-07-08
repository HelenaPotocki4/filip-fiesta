# Python: PyQt6 vs PySide6 — Library Selection & API Differences

**Category**: ⭐ Best Practices
**Doc Type**: Python
**Tags**: Python, Qt, PyQt6, PySide6, GUI, Desktop, Licensing, Signals, Slots, Enums, Cross-Platform
**Date Added**: 2026-05-31

______________________________________________________________________

## Overview

Both PyQt6 and PySide6 are Python bindings for the same Qt6 C++ framework. Their APIs are **99.9% identical** — anything written with one library transfers easily to the other. The differences are:

- Licensing (the primary decision factor)
- Signal/slot class names
- Enum/flag namespace rules
- `.ui` file loading API
- A few minor method changes
- Two PySide6-exclusive "Pythonic" feature flags

______________________________________________________________________

## Licensing

This is the **primary and most important difference**.

| Library     | License                                              | Implication                                                                                            |
| ----------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| **PyQt6**   | GNU GPL v3 or commercial (paid, Riverbank Computing) | Distributing a closed-source app requires buying a commercial license; GPL app must release all source |
| **PySide6** | LGPL v3 (free)                                       | You can distribute proprietary closed-source apps without fees or source disclosure                    |

**PySide6 LGPL obligations** (all automatically satisfied by standard Python apps):

- Dynamically link to the library (Python does this by default)
- Provide a way for users to replace/modify the LGPL component
- Include LGPL license documentation
- Provide access to PySide6 source code

**Why PyQt6 remains popular despite the LGPL advantage:**

- Has been available longer (~2016 vs PySide6's ~2018)
- Larger existing community, tutorials, and Q&A resources
- Commercial support directly from Riverbank Computing

______________________________________________________________________

## Quick Decision Guide

| Use case                           | Recommendation | Reason                                            |
| ---------------------------------- | -------------- | ------------------------------------------------- |
| Commercial / closed-source app     | **PySide6**    | No licensing fees; no source disclosure           |
| Open-source project                | Either         | Both work equally; choose based on familiarity    |
| Internal tool (not distributed)    | Either         | GPL restrictions don't apply to private use       |
| Library / widget for others to use | **PySide6**    | Downstream users keep proprietary freedom         |
| Existing PyQt5 project             | PyQt6          | Fewer migration changes; same Riverbank ecosystem |

The current industry standard for new projects is **PySide6**.

______________________________________________________________________

## Signal and Slot Naming

The behavior is identical — only the class and decorator names differ.

| Feature        | PyQt6          | PySide6          |
| -------------- | -------------- | ---------------- |
| Signal class   | `pyqtSignal`   | `Signal`         |
| Slot decorator | `@pyqtSlot`    | `@Slot`          |
| Import module  | `PyQt6.QtCore` | `PySide6.QtCore` |

**PyQt6:**

```python
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot

class Counter(QObject):
    value_changed = pyqtSignal(int)

    @pyqtSlot(int)
    def on_value_changed(self, value):
        print(f"New value: {value}")
```

**PySide6:**

```python
from PySide6.QtCore import QObject, Signal, Slot

class Counter(QObject):
    value_changed = Signal(int)

    @Slot(int)
    def on_value_changed(self, value):
        print(f"New value: {value}")
```

**Cross-library alias trick** — write the same signal/slot code for both:

```python
from PyQt6.QtCore import pyqtSignal as Signal, pyqtSlot as Slot
```

______________________________________________________________________

## Enum and Flag Namespaces

This is the largest **breaking change** introduced with Qt6 (affects both libraries relative to PyQt5/PySide2, but in slightly different ways).

|                       | PyQt6                              | PySide6                              |
| --------------------- | ---------------------------------- | ------------------------------------ |
| Fully qualified names | **Required** — short names removed | Supported                            |
| Short names           | **Not supported**                  | Supported for backward compatibility |

```python
# SHORT — works in PySide6, FAILS in PyQt6
Qt.AlignLeft
Qt.DecorationRole

# FULLY QUALIFIED — works in both
Qt.AlignmentFlag.AlignLeft
Qt.ItemDataRole.DecorationRole
```

**Rule:** Always use fully-qualified enum names to guarantee compatibility with both libraries and to be future-proof.

______________________________________________________________________

## Loading `.ui` Files (Qt Designer / Qt Creator)

This is the **other major API difference**.

### PyQt6 — `uic.loadUi()` (one step)

```python
import sys
from PyQt6 import QtWidgets, uic

app = QtWidgets.QApplication(sys.argv)
window = uic.loadUi("mainwindow.ui")
window.show()
app.exec()
```

Loading onto an existing object (typical in `__init__`):

```python
from PyQt6 import QtWidgets, uic

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        uic.loadUi("mainwindow.ui", self)   # second arg = target object
```

### PySide6 — `QUiLoader().load()` (two steps)

```python
import sys
from PySide6 import QtWidgets
from PySide6.QtUiTools import QUiLoader

loader = QUiLoader()
app = QtWidgets.QApplication(sys.argv)
window = loader.load("mainwindow.ui", None)
window.show()
app.exec()
```

**Key PySide6 limitation:** The second argument to `load()` is the **parent widget**, not the target object. You **cannot** load a UI directly onto `self` in `__init__` the way PyQt6 allows.

| Operation                      | PyQt6                    | PySide6                          |
| ------------------------------ | ------------------------ | -------------------------------- |
| Load `.ui`                     | `uic.loadUi(path)`       | `QUiLoader().load(path, parent)` |
| Load onto `self` in `__init__` | `uic.loadUi(path, self)` | Not directly possible            |
| Steps required                 | 1                        | 2 (instantiate loader first)     |

______________________________________________________________________

## Pre-Compiling `.ui` Files to Python

Both libraries provide CLI tools. The **resulting generated code is used identically**.

**PyQt6:**

```sh
pyuic6 mainwindow.ui -o MainWindow.py
pyuic6 mainwindow.ui -o MainWindow.py -x   # -x: also adds __main__ demo runner (PyQt6 only)
```

**PySide6:**

```sh
pyside6-uic mainwindow.ui -o MainWindow.py
```

**Using the generated UI (identical for both):**

```python
import sys
from PyQt6 import QtWidgets   # or: from PySide6 import QtWidgets
from MainWindow import Ui_MainWindow

class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

app = QtWidgets.QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()
```

______________________________________________________________________

## `QMouseEvent` Method Change (PyQt6)

PyQt6 **removed** the `.pos()`, `.x()`, and `.y()` shorthand methods from `QMouseEvent`.

```python
# REMOVED in PyQt6 (still works in PySide6)
def mousePressEvent(self, event):
    x = event.x()    # AttributeError in PyQt6
    y = event.y()    # AttributeError in PyQt6

# CORRECT for both libraries
def mousePressEvent(self, event):
    x = event.position().x()
    y = event.position().y()
```

Use `.position()` in all new code — it works in both libraries.

______________________________________________________________________

## PySide6-Exclusive Features (`__feature__`)

PySide6 provides two opt-in Python feature flags **not available in PyQt6**:

- `snake_case` — use Python `snake_case` method names instead of Qt's `camelCase`
- `true_property` — assign/access properties directly without getter/setter calls

```python
# PySide6 only — do NOT use if you need PyQt6 compatibility
from __feature__ import snake_case, true_property

table = QTableWidget()
table.column_count = 2          # true_property: direct assignment
button = QPushButton("Add")
button.enabled = False           # true_property

layout = QVBoxLayout()
layout.add_widget(table)         # snake_case
layout.add_widget(button)
```

**Standard (works in both):**

```python
table.setColumnCount(2)
button.setEnabled(False)
layout.addWidget(table)
layout.addWidget(button)
```

Avoid `__feature__` imports in any code that must stay cross-library compatible.

______________________________________________________________________

## Cross-Library Compatibility Pattern

For **library/widget authors** who want to support both PyQt6 and PySide6 from one codebase:

```python
import sys

try:
    import PyQt6
except ImportError:
    try:
        import PySide6
    except ImportError:
        raise ImportError("Neither PyQt6 nor PySide6 is installed")

if "PyQt6" in sys.modules:
    from PyQt6 import QtGui, QtWidgets, QtCore
    from PyQt6.QtCore import pyqtSignal as Signal, pyqtSlot as Slot
else:
    from PySide6 import QtGui, QtWidgets, QtCore
    from PySide6.QtCore import Signal, Slot
```

**Requirement:** PyQt6 or PySide6 must already be imported (in `sys.modules`) before this block runs — the `try` block at the top ensures that. This pattern is used in published Python Qt custom widget libraries.

For standalone applications, there is no need for this pattern — just use whichever library you prefer.

______________________________________________________________________

## Complete Difference Reference

| Aspect                        | PyQt6                       | PySide6                                 |
| ----------------------------- | --------------------------- | --------------------------------------- |
| License                       | GPL v3 or commercial (paid) | LGPL v3 (free for proprietary use)      |
| Maintained by                 | Riverbank Computing         | The Qt Company                          |
| Signal class                  | `pyqtSignal`                | `Signal`                                |
| Slot decorator                | `@pyqtSlot`                 | `@Slot`                                 |
| Enum names                    | Fully qualified required    | Both short and long supported           |
| UI file loading               | `uic.loadUi()` — 1 step     | `QUiLoader().load()` — 2 steps          |
| Load UI onto existing object  | Yes (`self` as 2nd arg)     | No                                      |
| `pyuic -x` demo runner flag   | Yes                         | No                                      |
| `QMouseEvent.pos()/.x()/.y()` | Removed — use `.position()` | Still available                         |
| `snake_case` feature flag     | Not supported               | `from __feature__ import snake_case`    |
| `true_property` feature flag  | Not supported               | `from __feature__ import true_property` |

______________________________________________________________________

## Key Rules

| Rule                                          | Detail                                                                                   |
| --------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Commercial apps → PySide6                     | LGPL avoids licensing fees and source disclosure requirement                             |
| Always use fully qualified enum names         | `Qt.AlignmentFlag.AlignLeft` not `Qt.AlignLeft` — required in PyQt6, portable in PySide6 |
| Use `.position()` for mouse events            | `.pos()/.x()/.y()` removed in PyQt6; `.position()` works in both                         |
| Avoid `__feature__` imports in shared code    | `snake_case`/`true_property` are PySide6-only; break PyQt6 compatibility                 |
| Alias `pyqtSignal` → `Signal` for portability | `from PyQt6.QtCore import pyqtSignal as Signal` unifies signal code                      |
| Standalone apps need no compatibility shim    | Only library/widget authors need the conditional import pattern                          |
