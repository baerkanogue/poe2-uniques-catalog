from time import sleep

from page import create_page

EXIT_DELAY_SECONDS: int = 10


def exit_countdown() -> None:
    for remaining_seconds in range(EXIT_DELAY_SECONDS, 0, -1):
        print(f"\r\033[KExiting in {remaining_seconds}...", end="", flush=True)
        sleep(1)


def main() -> None:
    create_page()
    exit_countdown()


if __name__ == "__main__":
    main()
