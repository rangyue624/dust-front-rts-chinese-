from run import patch


def patch_assets():
    """Compatibility wrapper that reuses the main patch command."""
    patch()


if __name__ == "__main__":
    patch_assets()
