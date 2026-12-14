"""Python file management using a common, intuitive syntax"""

from __future__ import annotations

__version__ = '0.2.2'

__author__: str = 'Corey Rayburn Yung'

__all__: list[str] = [
    'WorkspaceManager',
    'find_workspace',
    'safe_filename',
    'safe_path']


from .base import *  # noqa: F403
from .descriptors import *  # noqa: F403
from .formats import *  # noqa: F403
from .lazy import *  # noqa: F403
from .paths import safe_filename, safe_path
from .workspaces import WorkspaceManager, find_workspace
