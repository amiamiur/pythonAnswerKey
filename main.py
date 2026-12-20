#!/usr/bin/env python3
"""Создание файла заданий и проверка ответов, полученных от C++."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TASKS_FILE = BASE_DIR / "tasks.txt"
ANSWERS_FILE = BASE_DIR / "answers.txt"

# Демонстрационные задания. Можно менять или добавлять строки.
TASKS: list[tuple[int, str, int, int]] = [
    (1, "ADD", 10, 5),
    (2, "SUB", 20, 7),
    (3, "MUL", 6, 8),
    (4, "ADD", -3, 9),
    (5, "MUL", 0, 100),
]


def calculate_in_python(operation: str, a: int, b: int) -> int:
    """Решает задание средствами Python для последующего сравнения."""
    if operation == "ADD":
        return a + b
    if operation == "SUB":
        return a - b
    if operation == "MUL":
        return a * b
    raise ValueError(f"Неизвестная операция: {operation}")


def create_tasks() -> None:
    """Записывает задания в файл; программу C++ не запускает."""
    with TASKS_FILE.open("w", encoding="utf-8") as file:
        for task_id, operation, a, b in TASKS:
            file.write(f"{task_id} {operation} {a} {b}\n")

    print(f"Создан файл заданий: {TASKS_FILE.name}")
    print(f"Количество заданий: {len(TASKS)}")
    print("Теперь отдельно запустите C++-программу.")


def read_tasks() -> list[tuple[int, str, int, int]]:
    if not TASKS_FILE.exists():
        raise FileNotFoundError(
            f"Не найден {TASKS_FILE.name}. Сначала выполните: python main.py create"
        )

    tasks: list[tuple[int, str, int, int]] = []
    seen_ids: set[int] = set()

    with TASKS_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            parts = line.split()
            if len(parts) != 4:
                raise ValueError(
                    f"Строка {line_number} в {TASKS_FILE.name}: "
                    "ожидается формат 'ID OPERATION A B'."
                )

            try:
                task_id = int(parts[0])
                a = int(parts[2])
                b = int(parts[3])
            except ValueError as error:
                raise ValueError(
                    f"Строка {line_number}: ID, A и B должны быть целыми числами."
                ) from error

            operation = parts[1]
            if operation not in {"ADD", "SUB", "MUL"}:
                raise ValueError(
                    f"Строка {line_number}: неизвестная операция {operation!r}."
                )
            if task_id in seen_ids:
                raise ValueError(f"Повторяется ID задания {task_id}.")

            seen_ids.add(task_id)
            tasks.append((task_id, operation, a, b))

    return tasks


def read_answers() -> dict[int, int]:
    if not ANSWERS_FILE.exists():
        raise FileNotFoundError(
            f"Не найден {ANSWERS_FILE.name}. Сначала скомпилируйте и запустите C++-программу."
        )

    answers: dict[int, int] = {}
    with ANSWERS_FILE.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            parts = line.split()
            if len(parts) != 2:
                raise ValueError(
                    f"Строка {line_number} в {ANSWERS_FILE.name}: "
                    "ожидается формат 'ID RESULT'."
                )

            try:
                task_id = int(parts[0])
                result = int(parts[1])
            except ValueError as error:
                raise ValueError(
                    f"Строка {line_number}: ID и RESULT должны быть целыми числами."
                ) from error

            if task_id in answers:
                raise ValueError(f"В файле ответов дублируется ID {task_id}.")
            answers[task_id] = result

    return answers


def check_answers() -> bool:
    """Сверяет ответы C++ с результатами независимого решения на Python."""
    tasks = read_tasks()
    answers = read_answers()
    expected_ids = {task[0] for task in tasks}
    actual_ids = set(answers)

    print("\nПроверка результатов:\n")
    all_correct = True

    for task_id, operation, a, b in tasks:
        expected = calculate_in_python(operation, a, b)
        if task_id not in answers:
            print(
                f"Задание #{task_id}: {operation} {a} {b} | "
                f"Python = {expected} | C++ = НЕТ ОТВЕТА"
            )
            all_correct = False
            continue

        actual = answers[task_id]
        is_correct = actual == expected
        status = "OK" if is_correct else "ОШИБКА"
        print(
            f"Задание #{task_id}: {operation} {a} {b} | "
            f"Python = {expected} | C++ = {actual} | {status}"
        )
        all_correct = all_correct and is_correct

    extra_ids = actual_ids - expected_ids
    if extra_ids:
        print(f"\nЛишние ответы для ID: {', '.join(map(str, sorted(extra_ids)))}")
        all_correct = False

    if actual_ids != expected_ids:
        all_correct = False

    print("\nИТОГ: ВСЕ ЗАДАНИЯ ВЫПОЛНЕНЫ ВЕРНО." if all_correct
          else "\nИТОГ: ЕСТЬ ПРОБЛЕМЫ — проверьте задания и файл ответов.")
    return all_correct


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Обмен заданиями между Python и C++ через файлы."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("create", help="создать файл tasks.txt")
    subparsers.add_parser("check", help="проверить answers.txt и сравнить с Python")
    args = parser.parse_args()

    try:
        if args.command == "create":
            create_tasks()
            return 0
        return 0 if check_answers() else 1
    except (OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
