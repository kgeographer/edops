"""The basin level a profile is built at: 6 (the default, and what the route serves) or 8 (whgm WO-07's trial).

Set for a stretch of code with `with level.at(8):`; queries name public.basin06 and go through `q()`, which puts the
current level's table and view in their place. A context variable, so each request or build keeps its own level."""
from contextlib import contextmanager
from contextvars import ContextVar

LEVELS = (6, 8)
_LEVEL = ContextVar('profile_level', default=6)


def get():
    return _LEVEL.get()


def table():
    return f'public.basin0{_LEVEL.get()}'


def q(sql):
    """`sql` written for Level 6, with the current level's basin table and persist view in place of Level 6's."""
    n = _LEVEL.get()
    return sql if n == 6 else sql.replace('public.v_basin06_persist_rev2', f'public.v_basin0{n}_persist_rev2').replace(
        'public.basin06', f'public.basin0{n}')


@contextmanager
def at(n):
    if n not in LEVELS:
        raise ValueError(f'level {n}: profiles are built at Level 6 or 8')
    token = _LEVEL.set(n)
    try:
        yield
    finally:
        _LEVEL.reset(token)
