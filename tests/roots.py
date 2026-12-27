"""Square roots that hold a square factor, for more than one test module.

SymPy remembers the factorizations it has made. ``sp.sqrt(p**2 * q)`` stays as
it is for two primes above ``2**15``, and it becomes ``p*sqrt(q)`` once the
radicand was factored anywhere in the process. A test about such a root would
then pass without the code it is about. So a test builds the root with
``kept`` and uses the fixture ``sympy_forgets`` of ``conftest.py``.
"""

from __future__ import annotations

import sympy as sp
from sympy.core.cache import clear_cache
from sympy.ntheory.factor_ import factor_cache


def kept(radicand: int) -> sp.Expr:
    """Return the square root with its radicand as it is given."""
    return sp.Pow(sp.Integer(radicand), sp.Rational(1, 2), evaluate=False)


def forget() -> None:
    """Clear what SymPy remembers of factorizations and of built powers."""
    factor_cache.cache_clear()
    clear_cache()
