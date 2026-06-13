"""Entry point — delegates all operations to the SDK layer."""

from bugsleuth.sdk.sdk import BugSleuthSDK


def main() -> None:
    """Run the BugSleuth bug detection workflow."""
    sdk = BugSleuthSDK()
    sdk.run()


if __name__ == "__main__":
    main()
