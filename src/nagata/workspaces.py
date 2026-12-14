"""A file manager that keeps data and results beside a project's code.

A project's code is usually kept in a folder of a "code" folder (such as
"projects/code/my_study"). A `WorkspaceManager` keeps the project's data and
results beside the "code" folder, in the "workspace" that holds it:

    projects/                (the workspace)
        code/
            my_study/        (the project's code)
        data/
            crime/nibrs/     (a project's data, in its own subfolder)
        studies/
            my_study_2026-10-30_09-15-00/   (each run's results)

So data that many projects use is kept once, results are never mixed with
the code, and neither has to be left out of a repository by hand.

Contents:
    WorkspaceManager: a file manager whose folders are in the workspace.
    find_workspace: returns the folder that holds the data and results of
        projects.

"""

from __future__ import annotations

import dataclasses
import os
import pathlib
from typing import ClassVar

from . import base


@dataclasses.dataclass
class WorkspaceManager(base.FileManager):
    """A file manager whose folders are in the workspace, outside the code.

    Its `input_folder` holds data, its `interim_folder` intermediate files,
    and its `output_folder` the results of each run. By default, these are
    the "data" and "studies" folders of the workspace (see
    `find_workspace`), so every project keeps its data and results in the
    same places, outside its code. A project's own data can be kept in a
    subfolder of the data folder (such as "crime/nibrs"), named by
    `data_subfolder`. Relative folders are in `root_folder`, and the folders
    are made if they do not exist.

    A subclass can change where the workspace is found by setting
    `code_folder` and `workspace_variable`, or by overriding
    `_find_workspace`.

    Args:
        root_folder: the workspace, which relative folders are in. Defaults
            to `None`, which uses `_find_workspace`.
        input_folder: the folder of the data. Defaults to "data".
        interim_folder: the folder of intermediate files. Defaults to "input",
            the input folder.
        output_folder: the folder in which each run's results are saved.
            Defaults to "studies".
        data_subfolder: the subfolder of `input_folder` that holds the
            project's data (such as "crime/nibrs"), which becomes the input
            folder. Defaults to `None`, which uses `input_folder` itself.

    Attributes:
        code_folder: the name of the folder that holds projects' code, whose
            parent is the workspace. Defaults to "code".
        workspace_variable: an environment variable that can name the
            workspace. Defaults to `None`, in which case no variable is read.

    """

    root_folder: pathlib.Path | str | None = None  # type: ignore[assignment]
    input_folder: pathlib.Path | str = 'data'
    interim_folder: pathlib.Path | str = 'input'
    output_folder: pathlib.Path | str = 'studies'
    data_subfolder: pathlib.Path | str | None = None
    code_folder: ClassVar[str] = 'code'
    workspace_variable: ClassVar[str | None] = None

    """ Initialization Methods """

    def __post_init__(self) -> None:
        """Finds the workspace and puts the data subfolder in the input folder.

        Then `FileManager` makes each folder (relative folders in the
        workspace).

        """
        root = (
            self._find_workspace() if self.root_folder is None
            else self.root_folder)
        self.root_folder = pathlib.Path(root).expanduser()
        self.root_folder.mkdir(parents = True, exist_ok = True)
        aliases = {'root', 'input', 'interim', 'output'}
        for field in ('input_folder', 'interim_folder', 'output_folder'):
            value = getattr(self, field)
            if isinstance(value, str) and value in aliases:
                continue
            path = pathlib.Path(value).expanduser()
            if not path.is_absolute():
                path = self.root_folder / path
            setattr(self, field, path)
        if self.data_subfolder:
            base_input = (
                self.root_folder if self.input_folder == 'root'
                else pathlib.Path(self.input_folder))
            self.input_folder = base_input / pathlib.Path(
                self.data_subfolder).expanduser()
        super().__post_init__()

    """ Private Methods """

    def _find_workspace(self) -> pathlib.Path:
        """Returns the workspace, when `root_folder` is not given.

        Returns:
            The folder that `find_workspace` finds from the current folder,
                with the class's `code_folder` and `workspace_variable`.

        """
        return find_workspace(
            code_folder = self.code_folder,
            variable = self.workspace_variable)


""" Public Functions """


def find_workspace(
    start: pathlib.Path | str | None = None,
    *,
    code_folder: str = 'code',
    variable: str | None = None,
    root: pathlib.Path | str | None = None) -> pathlib.Path:
    """Returns the folder that holds the data and results of projects.

    Args:
        start: the folder to look up from for a `code_folder`. Defaults to
            `None`, which uses the current folder.
        code_folder: the name of the folder that holds projects' code.
            Defaults to "code".
        variable: an environment variable that can name the workspace.
            Defaults to `None`, in which case no variable is read.
        root: a workspace that was chosen in advance (such as by a package's
            options), which is used if it is given. Defaults to `None`.

    Returns:
        `root`, if it is given; otherwise the folder named by `variable`, if
            it is set; otherwise the folder that holds the nearest folder
            named `code_folder` at or above `start`; and otherwise `start`.

    """
    if root is not None:
        return pathlib.Path(root).expanduser()
    named = os.environ.get(variable) if variable else None
    if named:
        return pathlib.Path(named).expanduser()
    folder = pathlib.Path(start or pathlib.Path.cwd()).expanduser().resolve()
    for path in (folder, *folder.parents):
        if path.name == code_folder:
            return path.parent
    return folder
