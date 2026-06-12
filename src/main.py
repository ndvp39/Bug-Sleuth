"""Entry point — delegates all operations to the SDK layer."""

from ex04.sdk.sdk import EX04SDK


def main() -> None:
    """Run the EX04 bug detection workflow."""
    sdk = EX04SDK()
    sdk.run()


if __name__ == "__main__":
    main()
