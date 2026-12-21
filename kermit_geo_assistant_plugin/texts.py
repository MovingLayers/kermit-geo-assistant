"""The texts the user sees in the plugin, in German and in English.

The language is the setting `kermit_geo_assistant/language` ("de" or "en"). German is the default, also for an
unknown value. A text that has no version in the chosen language is shown in English.
"""

from qgis.PyQt.QtCore import QSettings

SETTING_KEY = "kermit_geo_assistant/language"
DEFAULT_LANGUAGE = "de"
FALLBACK_LANGUAGE = "en"

TEXTS = {
    "de": {
        "connection_settings": "Verbindung",
        "url_placeholder": "Server-URL eingeben",
        "api_key_placeholder": "API-Schlüssel eingeben",
        "api_key_label": "API-Schlüssel:",
        "save_key": "Schlüssel in QGIS speichern",
        "connect": "Verbinden",
        "disconnect": "Trennen",
        "status_disconnected": "Status: Nicht verbunden",
        "status_connected": "Status: Mit Kermit verbunden",
        "status_error": "Status: Fehler — {message}",
        "status_reconnecting": "Status: {text} (Versuch {tries} von {total})",
        "connection_lost": "Verbindung zum Server verloren. Bitte neu verbinden.",
        "reconnecting": "Verbindung verloren. Verbindung wird wiederhergestellt …",
        "reconnected": "Verbindung wiederhergestellt. Die bisherige Unterhaltung ist beendet. Bitte schreiben Sie Ihre Anfrage erneut.",
        "reconnect_failed": "Verbindung zum Server verloren. Die Wiederherstellung ist fehlgeschlagen. Bitte neu verbinden.",
        "tagline": "Wir bringen Geodaten zum Sprechen",
        "start_hint": "Verbinden Sie sich, um mit Kermit GeoAssistant zu chatten",
        "greeting": "Hallo! Ich bin Ihr Kermit GeoAssistant. Wie kann ich Ihnen heute helfen?",
        "prompt_placeholder": "Nachricht an den Assistenten …",
        "pending": "Anfrage wird bearbeitet …",
        "error": "Fehler: {message}",
        "cancel": "Abbrechen",
        "clear_chat": "Chat leeren",
        "attach_files": "Dateien anhängen",
        "attach_unavailable": "Dateien anhängen ist nicht verfügbar: {reason}",
        "file_dialog_title": "Dateien anhängen",
        "file_filter_supported": "Unterstützte Dateien ({patterns})",
        "file_filter_expected": "Erwartete Dateien ({patterns})",
        "remove": "Entfernen",
        "attached": "Angehängt: {names}",
        "upload_failed": "Die Nachricht wurde nicht gesendet. Diese Dateien konnten nicht angehängt werden:\n{lines}",
        "upload_progress": "Dateien werden hochgeladen: {done} von {total}",
        "save_excel_title": "Excel-Datei speichern",
        "excel_filter": "Excel-Dateien (*.xlsx)",
        "save_pdf_title": "PDF speichern",
        "pdf_filter": "PDF-Dateien (*.pdf)",
        "download_failed": "Die Datei konnte nicht vom Server geladen werden.",
        "save_failed": "Die Datei konnte nicht gespeichert werden.",
        "layout_missing": "Die Druckzusammenstellung \"{name}\" ist nicht mehr im Projekt. Bitte führen Sie die Prüfung erneut aus.",
        "export_failed": "Das PDF konnte nicht erstellt werden.",
    },
    "en": {
        "connection_settings": "Connection",
        "url_placeholder": "Enter server URL",
        "api_key_placeholder": "Enter API key",
        "api_key_label": "API key:",
        "save_key": "Save key in QGIS",
        "connect": "Connect",
        "disconnect": "Disconnect",
        "status_disconnected": "Status: Disconnected",
        "status_connected": "Status: Connected to Kermit",
        "status_error": "Status: Error — {message}",
        "status_reconnecting": "Status: {text} (attempt {tries} of {total})",
        "connection_lost": "Connection to the server lost. Please connect again.",
        "reconnecting": "Connection lost. Restoring the connection …",
        "reconnected": "Connection restored. The previous conversation has ended. Please write your request again.",
        "reconnect_failed": "Connection to the server lost. The restore failed. Please connect again.",
        "tagline": "Shaping our environment by making geodata speak",
        "start_hint": "Connect to start chatting with Kermit GeoAssistant",
        "greeting": "Hello! I am your Kermit GeoAssistant. How can I help you today?",
        "prompt_placeholder": "Ask the assistant …",
        "pending": "Processing your request …",
        "error": "Error: {message}",
        "cancel": "Cancel",
        "clear_chat": "Clear chat",
        "attach_files": "Attach files",
        "attach_unavailable": "Attaching files is not available: {reason}",
        "file_dialog_title": "Attach files",
        "file_filter_supported": "Supported files ({patterns})",
        "file_filter_expected": "Expected files ({patterns})",
        "remove": "Remove",
        "attached": "Attached: {names}",
        "upload_failed": "The message was not sent. These files could not be attached:\n{lines}",
        "upload_progress": "Uploading files: {done} of {total}",
        "save_excel_title": "Save Excel file",
        "excel_filter": "Excel files (*.xlsx)",
        "save_pdf_title": "Save PDF",
        "pdf_filter": "PDF files (*.pdf)",
        "download_failed": "The file could not be loaded from the server.",
        "save_failed": "The file could not be saved.",
        "layout_missing": "The print layout \"{name}\" is no longer in the project. Please run the check again.",
        "export_failed": "The PDF could not be created.",
    },
}


def language() -> str:
    """The language of the texts: the saved setting, German when none is saved or the saved one is unknown."""
    chosen = str(QSettings().value(SETTING_KEY, DEFAULT_LANGUAGE) or DEFAULT_LANGUAGE).lower()
    return chosen if chosen in TEXTS else DEFAULT_LANGUAGE


def text(key: str, **values) -> str:
    """The text with this key in the chosen language, with the values filled in."""
    texts = TEXTS[language()]
    template = texts.get(key) or TEXTS[FALLBACK_LANGUAGE][key]
    return template.format(**values) if values else template
