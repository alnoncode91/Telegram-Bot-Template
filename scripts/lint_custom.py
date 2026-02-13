"""
Кастомные правила линтинга для Telegram-бот проекта.

Проверки:
1. Запрет однобуквенных переменных (кроме допустимых: _, i, j, k, x, y, e)
2. Запрет хардкода токена бота в исходном коде
"""

import ast
import re
import sys
from pathlib import Path

# Однобуквенные переменные, которые допустимы
ALLOWED_SINGLE_LETTER = {"_", "i", "j", "k", "x", "y", "e"}

# Паттерны хардкод-токенов Telegram Bot API
# Формат: <bot_id>:<hash>, например 123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TOKEN_PATTERNS = [
    re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b"),
    re.compile(r"""['"](\d{8,10}:[A-Za-z0-9_-]{35})['"]"""),
]

# Файлы/папки, которые пропускаем
SKIP_DIRS = {
    ".venv", "venv", ".git", "__pycache__", "node_modules", ".mypy_cache", ".ruff_cache", "tests",
}
SKIP_FILES = {".env", ".env.example"}


class SingleLetterVarChecker(ast.NodeVisitor):
    """AST-визитор для поиска однобуквенных переменных."""

    def __init__(self, filepath: str) -> None:
        self.filepath = filepath
        self.violations: list[str] = []

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            self._check_name(target, node.lineno)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.target:
            self._check_name(node.target, node.lineno)
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        for arg in node.args.args:
            if len(arg.arg) == 1 and arg.arg not in ALLOWED_SINGLE_LETTER:
                self.violations.append(
                    f"{self.filepath}:{node.lineno}: "
                    f"однобуквенный параметр '{arg.arg}' — используйте осмысленное имя"
                )
        self.generic_visit(node)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_For(self, node: ast.For) -> None:
        self._check_name(node.target, node.lineno)
        self.generic_visit(node)

    def visit_With(self, node: ast.With) -> None:
        for item in node.items:
            if item.optional_vars:
                self._check_name(item.optional_vars, node.lineno)
        self.generic_visit(node)

    def _check_name(self, node: ast.AST, lineno: int) -> None:
        if isinstance(node, ast.Name):
            name = node.id
            if len(name) == 1 and name not in ALLOWED_SINGLE_LETTER:
                self.violations.append(
                    f"{self.filepath}:{lineno}: "
                    f"однобуквенная переменная '{name}' — используйте осмысленное имя"
                )
        elif isinstance(node, (ast.Tuple, ast.List)):
            for elt in node.elts:
                self._check_name(elt, lineno)


def check_single_letter_vars(filepath: Path) -> list[str]:
    """Проверка однобуквенных переменных через AST."""
    try:
        source = filepath.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(filepath))
    except (SyntaxError, UnicodeDecodeError):
        return []

    checker = SingleLetterVarChecker(str(filepath))
    checker.visit(tree)
    return checker.violations


def check_hardcoded_tokens(filepath: Path) -> list[str]:
    """Проверка хардкод-токенов бота в исходном коде."""
    violations: list[str] = []
    try:
        lines = filepath.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return []

    for lineno, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("#") or stripped.startswith("//"):
            continue
        for pattern in TOKEN_PATTERNS:
            if pattern.search(line):
                violations.append(
                    f"{filepath}:{lineno}: "
                    f"обнаружен хардкод токена бота — используйте переменные окружения"
                )
                break

    return violations


def collect_python_files(root: Path) -> list[Path]:
    """Собрать все .py файлы, пропуская служебные директории."""
    files: list[Path] = []
    for path in root.rglob("*.py"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.name in SKIP_FILES:
            continue
        files.append(path)
    return files


def collect_all_text_files(root: Path) -> list[Path]:
    """Собрать все текстовые файлы для проверки токенов."""
    extensions = {".py", ".yml", ".yaml", ".toml", ".cfg", ".ini", ".json", ".md", ".txt", ".sh"}
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.name in SKIP_FILES:
            continue
        if path.is_file() and path.suffix in extensions:
            files.append(path)
    return files


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    all_violations: list[str] = []

    print("🔍 Проверка однобуквенных переменных...")
    for filepath in collect_python_files(root):
        all_violations.extend(check_single_letter_vars(filepath))

    print("🔍 Проверка хардкод-токенов...")
    for filepath in collect_all_text_files(root):
        all_violations.extend(check_hardcoded_tokens(filepath))

    if all_violations:
        print(f"\n❌ Найдено нарушений: {len(all_violations)}\n")
        for violation in all_violations:
            print(f"  {violation}")
        print()
        return 1

    print("\n✅ Все проверки пройдены!\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
