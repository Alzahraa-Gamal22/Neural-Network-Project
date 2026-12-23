"""Inference pipeline for Banking Customer Intent Detection."""

from __future__ import annotations

import json
import os
import pickle
import re
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from intent_descriptions import format_intent_label, get_intent_description

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "bilstm_model.keras"
PREPROCESSING_DIR = BASE_DIR / "models" / "preprocessing"
CONFIG_PATH = PREPROCESSING_DIR / "config.pkl"
TOKENIZER_PATH = PREPROCESSING_DIR / "tokenizer.pkl"
LABEL_ENCODER_PATH = PREPROCESSING_DIR / "label_encoder.pkl"


class ModelUnavailableError(RuntimeError):
    """Raised when the trained model or preprocessing artifacts cannot be loaded."""


class InvalidInputError(ValueError):
    """Raised when user input is empty or contains no tokenizable content."""


@dataclass(frozen=True)
class IntentPrediction:
    """Single predicted intent candidate with model confidence score."""

    rank: int
    raw_intent: str
    display_name: str
    confidence_pct: float
    description: str


@dataclass(frozen=True)
class PredictionResult:
    """Structured prediction output containing the top intent and top 3 candidates."""

    top_prediction: IntentPrediction
    top_3: list[IntentPrediction]


def normalize_text(text: str) -> str:
    """Normalize raw user inquiry using the training preprocessing conventions."""
    normalized = text.replace("\u2019", "'").replace("\u2018", "'")
    normalized = normalized.strip().lower()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


_KERAS_315_OPTIONAL_KEYS = {"quantization_config", "input_axes", "output_axes"}


def _sanitize_keras_config(obj: Any) -> Any:
    """Recursively strip Keras 3.15+ null metadata fields for older Keras 3.x compatibility."""
    if isinstance(obj, dict):
        return {
            key: _sanitize_keras_config(val)
            for key, val in obj.items()
            if not (key in _KERAS_315_OPTIONAL_KEYS and val is None)
        }
    if isinstance(obj, list):
        return [_sanitize_keras_config(item) for item in obj]
    return obj


def _load_keras_model(model_path: Path) -> Any:
    """Load the saved .keras model with compatibility handling across Keras 3.x releases."""
    import keras
    import tensorflow as tf

    try:
        return tf.keras.models.load_model(model_path, compile=False)
    except (TypeError, ValueError) as exc:
        if "quantization_config" not in str(exc) and "input_axes" not in str(exc):
            raise

        with zipfile.ZipFile(model_path, "r") as archive:
            config_data = json.loads(archive.read("config.json").decode("utf-8"))
            sanitized_config = _sanitize_keras_config(config_data)
            model = keras.saving.deserialize_keras_object(sanitized_config)

            with tempfile.NamedTemporaryFile(suffix=".weights.h5", delete=False) as tmp:
                tmp.write(archive.read("model.weights.h5"))
                tmp_weights_path = tmp.name

        try:
            model.load_weights(tmp_weights_path)
        finally:
            if os.path.exists(tmp_weights_path):
                os.remove(tmp_weights_path)

        return model


class BankingIntentPredictor:
    """Loads the trained BiLSTM model and preprocessing artifacts for intent inference."""

    def __init__(
        self,
        model_path: Path = MODEL_PATH,
        config_path: Path = CONFIG_PATH,
        tokenizer_path: Path = TOKENIZER_PATH,
        label_encoder_path: Path = LABEL_ENCODER_PATH,
    ) -> None:
        required_paths = {
            "Trained model": model_path,
            "Preprocessing config": config_path,
            "Saved tokenizer": tokenizer_path,
            "Saved label encoder": label_encoder_path,
        }
        missing = [
            f"{label} ({path.relative_to(BASE_DIR) if path.is_relative_to(BASE_DIR) else path})"
            for label, path in required_paths.items()
            if not path.is_file()
        ]
        if missing:
            raise ModelUnavailableError(
                "This application requires a trained model and its preprocessing artifacts. "
                f"Missing: {', '.join(missing)}."
            )

        try:
            with open(config_path, "rb") as f:
                self.config: dict[str, Any] = pickle.load(f)
            with open(tokenizer_path, "rb") as f:
                self.tokenizer = pickle.load(f)
            with open(label_encoder_path, "rb") as f:
                self.label_encoder = pickle.load(f)
            self.model = _load_keras_model(model_path)
        except Exception as exc:
            raise ModelUnavailableError(
                f"Failed to load the trained model or preprocessing artifacts: {exc}"
            ) from exc

        required_keys = {"max_len", "padding", "truncating"}
        if not required_keys.issubset(self.config):
            raise ModelUnavailableError(
                "Preprocessing configuration is incomplete and cannot be used for inference."
            )

    def predict(self, text: str, top_k: int = 3) -> PredictionResult:
        """Run end-to-end preprocessing and BiLSTM inference on a customer inquiry."""
        if not text or not text.strip():
            raise InvalidInputError("Please enter a banking inquiry before clicking Analyze.")

        from tensorflow.keras.preprocessing.sequence import pad_sequences

        normalized = normalize_text(text)
        sequences = self.tokenizer.texts_to_sequences([normalized])

        if not sequences or len(sequences[0]) == 0:
            raise InvalidInputError(
                "Your inquiry did not contain recognizable words. Please describe your issue in plain text."
            )

        padded = pad_sequences(
            sequences,
            maxlen=int(self.config["max_len"]),
            padding=str(self.config["padding"]),
            truncating=str(self.config["truncating"]),
        )

        probabilities = np.asarray(self.model.predict(padded, verbose=0)[0], dtype=np.float64)
        top_indices = np.argsort(probabilities)[-top_k:][::-1]
        decoded_labels = self.label_encoder.inverse_transform(top_indices)

        candidates: list[IntentPrediction] = []
        for rank, (idx, raw_intent) in enumerate(zip(top_indices, decoded_labels), start=1):
            raw_str = str(raw_intent)
            candidates.append(
                IntentPrediction(
                    rank=rank,
                    raw_intent=raw_str,
                    display_name=format_intent_label(raw_str),
                    confidence_pct=float(probabilities[idx]) * 100.0,
                    description=get_intent_description(raw_str),
                )
            )

        return PredictionResult(
            top_prediction=candidates[0],
            top_3=candidates,
        )
