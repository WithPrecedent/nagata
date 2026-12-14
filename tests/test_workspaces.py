"""Tests the workspaces and paths modules."""

from __future__ import annotations

import dataclasses
import pathlib

import pytest

import nagata


def test_safe_filename_and_safe_path_reject_traversal(
    tmp_path: pathlib.Path) -> None:
    cleaned = nagata.safe_filename('../evil.csv')
    assert '/' not in cleaned and '\\' not in cleaned and '..' not in cleaned
    assert nagata.safe_filename('a:b?c') == 'a_b_c'
    assert nagata.safe_filename(' .. ', fallback = 'run') == 'run'
    assert nagata.safe_path(tmp_path, 'table.csv') == tmp_path / 'table.csv'
    for name in ('../outside.csv', str(tmp_path.resolve().anchor)):
        with pytest.raises(ValueError, match = 'escapes'):
            nagata.safe_path(tmp_path, name)
    with pytest.raises(ValueError, match = 'invalid'):
        nagata.safe_path(tmp_path, '..')


def test_the_workspace_holds_the_code_folder(tmp_path: pathlib.Path) -> None:
    project = tmp_path / 'code' / 'my_study'
    project.mkdir(parents = True)
    assert nagata.find_workspace(project) == tmp_path
    assert nagata.find_workspace(tmp_path / 'code') == tmp_path
    assert nagata.find_workspace(project, code_folder = 'src') == (
        project.resolve())


def test_the_variable_and_the_root_name_the_workspace(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv('NAGATA_TEST_WORKSPACE', str(tmp_path / 'named'))
    start = tmp_path / 'code'
    assert nagata.find_workspace(start) == tmp_path
    assert nagata.find_workspace(
        start, variable = 'NAGATA_TEST_WORKSPACE') == tmp_path / 'named'
    assert nagata.find_workspace(
        start,
        variable = 'NAGATA_TEST_WORKSPACE',
        root = tmp_path / 'chosen') == tmp_path / 'chosen'


def test_a_workspace_manager_keeps_data_and_studies_in_the_workspace(
    tmp_path: pathlib.Path) -> None:
    manager = nagata.WorkspaceManager(
        root_folder = tmp_path, data_subfolder = 'crime/nibrs')
    assert manager.root_folder == tmp_path
    assert manager.input_folder == tmp_path / 'data' / 'crime' / 'nibrs'
    assert manager.interim_folder == manager.input_folder
    assert manager.output_folder == tmp_path / 'studies'
    assert manager.input_folder.is_dir()
    assert manager.output_folder.is_dir()
    absolute = nagata.WorkspaceManager(
        root_folder = tmp_path, output_folder = tmp_path / 'elsewhere')
    assert absolute.output_folder == tmp_path / 'elsewhere'


def test_a_subclass_chooses_where_the_workspace_is(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch) -> None:

    @dataclasses.dataclass
    class Named(nagata.WorkspaceManager):
        workspace_variable = 'NAGATA_TEST_WORKSPACE'

    monkeypatch.setenv('NAGATA_TEST_WORKSPACE', str(tmp_path / 'named'))
    manager = Named()
    assert manager.root_folder == tmp_path / 'named'
    assert manager.input_folder == tmp_path / 'named' / 'data'
