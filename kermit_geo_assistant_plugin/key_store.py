"""The Kermit API key can be kept in the QGIS authentication database (encrypted by the master password).

Saving is the user's choice (a checkbox next to the key field). Without it the plugin never touches the
authentication database. The QGIS settings hold the choice and the id of the authentication configuration,
never the key.
"""

from qgis.core import QgsApplication, QgsAuthMethodConfig

SAVE_SETTING = "geo_ai_assistant/kermit_save_key"
CONFIG_ID_SETTING = "geo_ai_assistant/kermit_auth_cfg"
PLAIN_KEY_SETTING = "geo_ai_assistant/kermit_api_key"
AUTH_METHOD = "APIHeader"
HEADER = "X-API-Key"
CONFIG_NAME = "Kermit GeoAssistant API key"


def wants_saving(settings) -> bool:
    """Did the user choose to keep the key in the authentication database?"""
    return settings.value(SAVE_SETTING, False, type=bool)


def _load(config_id):
    config = QgsAuthMethodConfig()
    loaded, config = QgsApplication.authManager().loadAuthenticationConfig(config_id, config, True)
    return config if loaded else None


def load_key(settings) -> str:
    """The key for the key field. Empty when the user did not choose to save it.

    A key that an older version left in the settings is removed from there and returned once, so it
    can be used in this session.
    """
    plain = settings.value(PLAIN_KEY_SETTING, "")
    if plain:
        settings.remove(PLAIN_KEY_SETTING)
        return plain
    if not wants_saving(settings):
        return ""
    config_id = settings.value(CONFIG_ID_SETTING, "")
    config = _load(config_id) if config_id else None
    return config.configMap().get(HEADER, "") if config else ""


def remember_key(settings, api_key: str, save: bool) -> None:
    """Apply the user's choice: save the key in the authentication database, or forget a saved one."""
    settings.remove(PLAIN_KEY_SETTING)
    settings.setValue(SAVE_SETTING, save)
    if save and api_key:
        _store(settings, api_key)
    elif not save:
        _forget(settings)


def _store(settings, api_key: str) -> None:
    manager = QgsApplication.authManager()
    config_id = settings.value(CONFIG_ID_SETTING, "")
    config = _load(config_id) if config_id else None
    if config is not None and config.configMap().get(HEADER, "") == api_key:
        return
    if config is None:
        if config_id:
            manager.removeAuthenticationConfig(config_id)  # unreadable: do not leave it behind
        config = QgsAuthMethodConfig()
        config.setName(CONFIG_NAME)
        config.setMethod(AUTH_METHOD)
        config.setConfigMap({HEADER: api_key})
        stored, config = manager.storeAuthenticationConfig(config)
    else:
        config.setConfigMap({HEADER: api_key})
        stored = manager.updateAuthenticationConfig(config)
    if stored:
        settings.setValue(CONFIG_ID_SETTING, config.id())


def _forget(settings) -> None:
    config_id = settings.value(CONFIG_ID_SETTING, "")
    if config_id:
        QgsApplication.authManager().removeAuthenticationConfig(config_id)
        settings.remove(CONFIG_ID_SETTING)
