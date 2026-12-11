ARMADA_PLUGIN_FEATURES = "/usr/share/armada/plugin-features"


def armada(features_path: str = ARMADA_PLUGIN_FEATURES) -> bool:
    try:
        with open(features_path, encoding="utf-8") as features:
            return "launch.wrapper" in features.read().split()
    except (OSError, ValueError):
        return False


LAUNCHERS = (armada,)


def launch_options_managed() -> bool:
    return any(launcher() for launcher in LAUNCHERS)
