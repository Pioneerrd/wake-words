import json
import logging
from pathlib import Path

from esphome import external_files
import esphome.codegen as cg
from esphome.components import microphone
import esphome.config_validation as cv
from esphome.const import (
    CONF_ID,
    CONF_MICROPHONE,
    CONF_MODEL,
    CONF_PROBABILITY_CUTOFF,
    CONF_RAW_DATA_ID,
    CONF_TYPE,
    CONF_VERSION,
)
from esphome.core import CORE, HexInt

_LOGGER = logging.getLogger(__name__)

CODEOWNERS = ["@kahrendt"]
DEPENDENCIES = ["microphone"]
AUTO_LOAD = ["esp-tflite-micro"]

DOMAIN = "micro_wake_word"

micro_wake_word_ns = cg.esphome_ns.namespace("micro_wake_word")
MicroWakeWord = micro_wake_word_ns.class_("MicroWakeWord", cg.Component)
WakeWordModel = micro_wake_word_ns.class_("WakeWordModel")

CONF_FEATURE_STEP_SIZE = "feature_step_size"
CONF_MINIMUM_ESPHOME_VERSION = "minimum_esphome_version"
CONF_MODELS = "models"
CONF_ON_WAKE_WORD_DETECTED = "on_wake_word_detected"
CONF_SLIDING_WINDOW_SIZE = "sliding_window_size"
CONF_TENSOR_ARENA_SIZE = "tensor_arena_size"
CONF_TRAINED_LANGUAGES = "trained_languages"
CONF_WAKE_WORD = "wake_word"

TYPE_MICRO = "micro"

def _load_model_config(value):
    manifest_path = Path("/config/wake_words/marusya.json")
    if not manifest_path.exists():
        manifest_path = Path("/config/esphome/wake_words/marusya.json")
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    tflite_path = manifest_path.parent / manifest[CONF_MODEL]
    value["_manifest"] = manifest
    value["_tflite_path"] = str(tflite_path)
    return value

MODEL_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(WakeWordModel),
            cv.Required(CONF_MODEL): cv.string,
            cv.Optional(CONF_PROBABILITY_CUTOFF): cv.percentage,
            cv.Optional(CONF_SLIDING_WINDOW_SIZE): cv.positive_int,
            cv.GenerateID(CONF_RAW_DATA_ID): cv.declare_id(cg.uint8),
        }
    ),
    _load_model_config,
)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(MicroWakeWord),
        cv.Required(CONF_MICROPHONE): microphone.microphone_source_schema(),
        cv.Required(CONF_MODELS): cv.ensure_list(MODEL_SCHEMA),
        cv.Optional(CONF_ON_WAKE_WORD_DETECTED): cv.All(),
    }
).extend(cv.COMPONENT_SCHEMA)
