"""도구 공통.

이 도구들은 수업 키트(di-kit)에 있고, 내 저장소(di-pipeline)를 대상으로 일한다.
내 저장소 폴더 안에서 실행하면 그 폴더를, 아니면 키트 옆의 di-pipeline 폴더를 대상으로 삼는다.
"""
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
_cwd = Path.cwd()
ROOT = _cwd if (_cwd / "input" / "context.md").exists() else KIT.parent / "di-pipeline"
OK = "\033[32m✓\033[0m"
NG = "\033[31m✗\033[0m"
INFO = "\033[33m•\033[0m"
