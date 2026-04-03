"""
Selectors package

Django Best Practice:
- Selector를 파일별로 분리
- __init__.py에서 export
"""
from .todo_selectors import TodoSelectors

__all__ = [
    'TodoSelectors',
]
