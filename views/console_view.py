import config
from common.exceptions import AMSException, OperationCancelledException

def paginate_rows(rows, page_size: int = None):
    size = page_size or config.PAGE_SIZE
    for start in range(0, len(rows), size):
        yield rows[start:start + size]


def print_table_paginated(rows, columns) -> None:
    if not rows:
        print("(no records found)")
        return

    pages = list(paginate_rows(rows, config.PAGE_SIZE))
    total_pages = len(pages)
    for page_number, page_rows in enumerate(pages, start=1):
        print_table(page_rows, columns)
        if page_number < total_pages:
            choice = input(
                f"\n-- Page {page_number}/{total_pages}. "
                "Press Enter for next page, or 'q' to stop: "
            ).strip().lower()
            if choice == "q":
                break

def print_header(title: str) -> None:
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)

def print_table(rows, columns) -> None:
    if not rows:
        print("(no records found)")
        return
    widths = []
    for key, header in columns:
        max_data_width = max((len(str(row.get(key, ""))) for row in rows), default=0)
        widths.append(max(len(header), max_data_width, 4))

    header_line = " | ".join(header.ljust(w) for (_, header), w in zip(columns, widths))
    print(header_line)
    print("-" * len(header_line))
    for row in rows:
        line = " | ".join(
            str(row.get(key, "")).ljust(w) for (key, _), w in zip(columns, widths)
        )
        print(line)

def prompt(text: str, required: bool = True) -> str:
    while True:
        try:
            value = input(f"{text}: ").strip()
        except EOFError:
            raise OperationCancelledException()

        if value or not required:
            return value

        print("This field cannot be empty. Please try again.")

def prompt_float(text: str, required: bool = True):
    raw = prompt(text, required=required)
    if not raw:
        return None
    try:
        return float(raw)
    except ValueError:
        print("Please enter a valid number.")
        return prompt_float(text, required=required)

def prompt_int(text: str, required: bool = True):
    raw = prompt(text, required=required)
    if raw == "":
        return None
    try:
        return int(raw)
    except ValueError:
        print("Please enter a valid whole number.")
        return prompt_int(text, required=required)

def prompt_choice(text: str, choices) -> str:
    choice_list = ", ".join(choices)
    while True:
        value = input(f"{text} [{choice_list}]: ").strip().upper()
        if value in choices:
            return value
        print(f"Please enter one of: {choice_list}")

def pause() -> None:
    try:
        input("\nPress Enter to continue...")
    except EOFError:
        print("\nInput cancelled.")

def run_safely(action) -> None:
    try:
        action()
    except OperationCancelledException:
        print("\n[INFO] Operation cancelled.")
    except AMSException as exc:
        print(f"\n[ERROR] {exc}")
    except EOFError:
        print("\n[INFO] Input cancelled.")
    except KeyboardInterrupt:
        print("\n[INFO] Operation cancelled by user.")
    except Exception as exc:  # pragma: no cover
        print(f"\n[UNEXPECTED ERROR] {exc}")
