from concoction import set_global_config
from dynaconf import Dynaconf


def get_config_raw(config_path: str) -> dict:
    settings = Dynaconf(
        settings_files=[config_path],
        environments=True,
        envvar_prefix=False,
        load_dotenv=True,
        merge_enabled=True
    )

    settings = settings.as_dict()
    settings = {k.lower(): v for k, v in settings.items()}

    return settings


def init_config(config_path: str) -> None:
    settings = get_config_raw(config_path)
    set_global_config(settings)
