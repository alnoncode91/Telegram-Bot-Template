"""Тесты для кастомных правил линтинга."""

import textwrap
from pathlib import Path

from scripts.lint_custom import check_hardcoded_tokens, check_single_letter_vars


def _write_temp_py(tmp_path: Path, code: str) -> Path:
    filepath = tmp_path / "test_file.py"
    filepath.write_text(textwrap.dedent(code), encoding="utf-8")
    return filepath


class TestSingleLetterVars:
    """Тесты на запрет однобуквенных переменных."""

    def test_single_letter_detected(self, tmp_path: Path) -> None:
        filepath = _write_temp_py(tmp_path, """\
            a = 10
            b = 20
        """)
        violations = check_single_letter_vars(filepath)
        assert len(violations) == 2
        assert "'a'" in violations[0]
        assert "'b'" in violations[1]

    def test_allowed_single_letters(self, tmp_path: Path) -> None:
        filepath = _write_temp_py(tmp_path, """\
            _ = None
            for i in range(10):
                for j in range(10):
                    pass
            x = 1
            y = 2
        """)
        violations = check_single_letter_vars(filepath)
        assert len(violations) == 0

    def test_normal_names_pass(self, tmp_path: Path) -> None:
        filepath = _write_temp_py(tmp_path, """\
            count = 10
            user_name = "test"
            total_sum = 0
        """)
        violations = check_single_letter_vars(filepath)
        assert len(violations) == 0

    def test_function_param_detected(self, tmp_path: Path) -> None:
        filepath = _write_temp_py(tmp_path, """\
            def foo(a, b):
                return a + b
        """)
        violations = check_single_letter_vars(filepath)
        assert len(violations) == 2

    def test_async_function_param_detected(self, tmp_path: Path) -> None:
        filepath = _write_temp_py(tmp_path, """\
            async def handler(m):
                pass
        """)
        violations = check_single_letter_vars(filepath)
        assert len(violations) == 1
        assert "'m'" in violations[0]

    def test_for_loop_var_detected(self, tmp_path: Path) -> None:
        filepath = _write_temp_py(tmp_path, """\
            for n in range(10):
                pass
        """)
        violations = check_single_letter_vars(filepath)
        assert len(violations) == 1
        assert "'n'" in violations[0]

    def test_exception_var_allowed(self, tmp_path: Path) -> None:
        filepath = _write_temp_py(tmp_path, """\
            try:
                pass
            except Exception as e:
                print(e)
        """)
        violations = check_single_letter_vars(filepath)
        assert len(violations) == 0


class TestHardcodedTokens:
    """Тесты на запрет хардкод-токенов."""

    def test_hardcoded_token_detected(self, tmp_path: Path) -> None:
        filepath = tmp_path / "bad.py"
        filepath.write_text(
            'BOT_TOKEN = "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz_12345678"',
            encoding="utf-8",
        )
        violations = check_hardcoded_tokens(filepath)
        assert len(violations) == 1
        assert "хардкод токена" in violations[0]

    def test_env_var_usage_passes(self, tmp_path: Path) -> None:
        filepath = tmp_path / "good.py"
        filepath.write_text(
            'BOT_TOKEN = os.getenv("BOT_TOKEN")',
            encoding="utf-8",
        )
        violations = check_hardcoded_tokens(filepath)
        assert len(violations) == 0

    def test_comment_with_token_ignored(self, tmp_path: Path) -> None:
        filepath = tmp_path / "comment.py"
        filepath.write_text(
            "# Example: 1234567890:ABCdefGHIjklMNOpqrsTUVwxyz_12345678",
            encoding="utf-8",
        )
        violations = check_hardcoded_tokens(filepath)
        assert len(violations) == 0

    def test_token_in_json_detected(self, tmp_path: Path) -> None:
        filepath = tmp_path / "config.json"
        filepath.write_text(
            '{"token": "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz_12345678"}',
            encoding="utf-8",
        )
        violations = check_hardcoded_tokens(filepath)
        assert len(violations) == 1

    def test_no_false_positive_on_short_numbers(self, tmp_path: Path) -> None:
        filepath = tmp_path / "normal.py"
        filepath.write_text(
            'user_id = 12345\nname = "hello_world"',
            encoding="utf-8",
        )
        violations = check_hardcoded_tokens(filepath)
        assert len(violations) == 0
