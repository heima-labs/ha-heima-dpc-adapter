DOMAIN = "heima_pc_adapter"
CONTRACT_VERSION = "1.0"
ADAPTER_ID = "protezione_civile"

CONF_PC_SENSOR_ENTITY = "pc_sensor_entity"
CONF_PHENOMENA_SUBSET = "phenomena_subset"
CONF_UPDATE_INTERVAL_MIN = "update_interval_min"

DEFAULT_UPDATE_INTERVAL_MIN = 15

ALL_PHENOMENA: list[str] = [
    "idrogeologico",
    "temporali",
    "vento",
    "neve_e_gelate",
    "mare",
    "valanghe",
    "incendi_boschivi",
]

PHENOMENA_LABELS: dict[str, str] = {
    "idrogeologico": "Rischio idrogeologico",
    "temporali": "Temporali",
    "vento": "Vento forte",
    "neve_e_gelate": "Neve e gelate",
    "mare": "Mare agitato",
    "valanghe": "Valanghe",
    "incendi_boschivi": "Incendi boschivi",
}

LEVEL_MAP: dict[str, int] = {
    "Verde": 0,
    "Giallo": 1,
    "Arancione": 2,
    "Rosso": 3,
}
