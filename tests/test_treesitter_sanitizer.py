from evalplus.sanitize import code_extract, sanitize


def test_code_extract():
    test_simple = r"""Here is some python code generated
import numpy as np
Sorry, I made a mistake, let me try again
from numpy import sin, cos, tan

def f(x):
    return tan(x)
As you can observe from above
    """
    assert (
        code_extract(test_simple)
        == r"""from numpy import sin, cos, tan

def f(x):
    return tan(x)"""
    )

    test_empty_lines = r"""import numpy as np


import pandas
Sorry, let me try again
from numpy import sin, cos, tan
def f(x):
    return tan(x)
"""
    assert (
        code_extract(test_empty_lines)
        == r"""from numpy import sin, cos, tan
def f(x):
    return tan(x)"""
    )


def test_sanitize_simple():
    icode = r"""Following is the code snippet:
```python
import numpy as np
from numpy import sin, cos

def f(x):
    return np.tan(x)

def g(x):
    return cos(f(x))

def g(x):
    return sin(f(x))

def c(x):
    assert 1==1

assert g(0) == 1
```
"""
    assert (
        sanitize(icode)
        == r"""import numpy as np
from numpy import sin, cos
def f(x):
    return np.tan(x)
def g(x):
    return cos(f(x))"""
    )


def test_sanitize_class():
    icode = r"""Following is the code snippet:
```python
import numpy as np
from numpy import sin, cos
class g():
    def hello_world():
        return 0
def f(x):
    print(g.hello_world())
    return np.tan(x)
```
"""

    assert (
        sanitize(icode)
        == r"""import numpy as np
from numpy import sin, cos
class g():
    def hello_world():
        return 0
def f(x):
    print(g.hello_world())
    return np.tan(x)"""
    )


def test_entrypoint_basic():
    icode = r"""Following is the code snippet:
```python
import numpy as np
from numpy import sin, cos

def f(x):
    return np.tan(x)

def g(x):
    return cos(f(x))

def g(x):
    return sin(f(x))

def c(x):
    return 0

assert g(0) == 1
```
"""
    assert (
        sanitize(icode, "g")
        == r"""import numpy as np
from numpy import sin, cos
def f(x):
    return np.tan(x)
def g(x):
    return cos(f(x))"""
    )


def test_entrypoint_chain():
    icode = r"""Following is the code snippet:
```python
import numpy as np
from numpy import sin, cos

def f(x):
    return c(x)
assert f(1) == 5
def g(x):
    return cos(f(x))

def c(x):
    newObj = h()
    return x

class h():
    def hello_world():
        return 0

class h():
    def goodbye_world():
        return 0


assert g(0) == 1
```
"""
    print(sanitize(icode, "g"))
    assert (
        sanitize(icode, "g")
        == r"""import numpy as np
from numpy import sin, cos
def f(x):
    return c(x)
def g(x):
    return cos(f(x))
def c(x):
    newObj = h()
    return x
class h():
    def hello_world():
        return 0"""
    )


def test_entrypoint_no_chain():
    icode = r"""Following is the code snippet:
```python
import numpy as np
from numpy import sin, cos, sum

def f(x):
    return np.sum(x)
assert f(1) == 5
def g(x):
    return cos(f(x))

def c(x):
    newObj = h()
    return x

class h():
    def hello_world():
        return 0


assert g(0) == 1
```
"""
    assert (
        sanitize(icode, "g")
        == r"""import numpy as np
from numpy import sin, cos, sum
def f(x):
    return np.sum(x)
def g(x):
    return cos(f(x))"""
    )


def test_entrypoint_variable():
    icode = r"""Following is the code snippet:
```python
import numpy as np
from numpy import sin, cos

SOME_CONSTANT = 5

def f(x):
    return c(x)
assert f(1) == 5
def g(x):
    return cos(f(x))

def c(x):
    newObj = h()
    return x

class h():
    def hello_world():
        return SOME_CONSTANT

def d(x):
    return g(x)

# Some tests
assert g(0) == 1
print(g(123))
ret = g(321)
```
"""

    assert (
        sanitize(icode, "g")
        == r"""import numpy as np
from numpy import sin, cos
SOME_CONSTANT = 5
def f(x):
    return c(x)
def g(x):
    return cos(f(x))
def c(x):
    newObj = h()
    return x
class h():
    def hello_world():
        return SOME_CONSTANT"""
    )


def test_future_import_preserved():
    icode = r"""Here is the solution:
```python
from __future__ import annotations
import math

class Node:
    def __init__(self, val: int, nxt: Node | None = None):
        self.val = val
        self.nxt = nxt

def make_node(val: int) -> Node:
    return Node(int(math.fabs(val)))

assert make_node(-3).val == 3
```
"""
    sanitized = sanitize(icode, "make_node")
    assert (
        sanitized
        == r"""from __future__ import annotations
import math
class Node:
    def __init__(self, val: int, nxt: Node | None = None):
        self.val = val
        self.nxt = nxt
def make_node(val: int) -> Node:
    return Node(int(math.fabs(val)))"""
    )
    ns = {}
    exec(sanitized, ns)
    assert ns["make_node"](-3).val == 3


def test_entrypoint_unpacking_and_chained_assignments():
    icode = r"""Here is the solution:
```python
BASE = 10
MOD, INF = BASE * 100, BASE * 1000
(OFFSET, (SCALE, *REST)) = (1, (2, 3, 4))
FIRST = SECOND = 5
UNUSED_A, UNUSED_B = 99, 100

def solve(x):
    return (x + OFFSET + SECOND + INF) % MOD

assert solve(1) == 7
```
"""
    sanitized = sanitize(icode, "solve")
    assert (
        sanitized
        == r"""BASE = 10
MOD, INF = BASE * 100, BASE * 1000
(OFFSET, (SCALE, *REST)) = (1, (2, 3, 4))
FIRST = SECOND = 5
def solve(x):
    return (x + OFFSET + SECOND + INF) % MOD"""
    )
    ns = {}
    exec(sanitized, ns)
    assert ns["solve"](1) == 7


def test_multiple_unpacking_assignments_without_entrypoint():
    icode = r"""```python
a, b = 1, 2
c, d = 3, 4
def total():
    return a + b + c + d
```
"""
    sanitized = sanitize(icode)
    assert (
        sanitized
        == r"""a, b = 1, 2
c, d = 3, 4
def total():
    return a + b + c + d"""
    )
    ns = {}
    exec(sanitized, ns)
    assert ns["total"]() == 10


def test_assignment_rhs_does_not_shadow_definitions():
    icode = r"""```python
pair = (10, 20)
a, b = pair
arr = [0]
arr[0] = helper
class Box:
    pass
box = Box()
box.fn = helper

def helper(x):
    return x + b

def solve(x):
    return helper(x)

assert solve(5) == 25
```
"""
    sanitized = sanitize(icode, "solve")
    assert (
        sanitized
        == r"""pair = (10, 20)
a, b = pair
def helper(x):
    return x + b
def solve(x):
    return helper(x)"""
    )
    ns = {}
    exec(sanitized, ns)
    assert ns["solve"](5) == 25


def test_duplicate_and_discard_unpacking_assignments():
    icode = r"""```python
LIMIT: int = 100
_, x = 0, 10
_, y = 1, 20
x, y = 999, 999

def total():
    return LIMIT + x + y
```
"""
    sanitized = sanitize(icode, "total")
    assert (
        sanitized
        == r"""LIMIT: int = 100
_, x = 0, 10
_, y = 1, 20
def total():
    return LIMIT + x + y"""
    )
    ns = {}
    exec(sanitized, ns)
    assert ns["total"]() == 130
