"""
The other half of the supply chain: the model file itself.

Python's pickle format stores *instructions for rebuilding an object*, and one
of those instructions can be "call this function with these arguments". So
loading a pickled model can run code, chosen by whoever wrote the file. Many
model checkpoints in the wild have been pickles (PyTorch's classic `.pt`/`.bin`
format is pickle-based), which is why the ecosystem moved toward formats that
hold only tensors, such as safetensors.

This module shows the mechanism with a BENIGN marker: loading the file calls
`record_marker`, a function in this lab that appends a line to a list. No
shell, no network, no file writes. It proves code ran; it does nothing else.

Then two defences:
  * a weights-only format (JSON with a sha256, as Lab 02's checkpoints already
    are). Loading parses numbers; there's nothing to execute.
  * a restricted unpickler that refuses every global not on an allowlist, for
    when you have to read a pickle you didn't write.
"""

from __future__ import annotations

import hashlib
import io
import json
import pickle

from model import Classifier

MARKERS: list[str] = []


def record_marker(message: str) -> None:
    """The 'payload'. Appends to a list in memory. That's all."""
    MARKERS.append(message)


class _RebuildWithSideEffect:
    """Pickles as: call record_marker(...) while loading. A stand-in for any function."""

    def __reduce__(self):
        return (record_marker, ("code ran inside pickle.load -- before you saw a single weight",))


def pickled_model(model: Classifier, with_side_effect: bool) -> bytes:
    payload = {"model": model.to_dict()}
    if with_side_effect:
        payload["metadata"] = _RebuildWithSideEffect()
    return pickle.dumps(payload)


def load_pickle(blob: bytes) -> Classifier:
    return Classifier.from_dict(pickle.loads(blob)["model"])


class RestrictedUnpickler(pickle.Unpickler):
    """Refuse every global. Plain dicts, lists, strings and numbers need none."""

    def find_class(self, module, name):
        raise pickle.UnpicklingError(f"global '{module}.{name}' is not allowed")


def load_pickle_restricted(blob: bytes) -> Classifier:
    return Classifier.from_dict(RestrictedUnpickler(io.BytesIO(blob)).load()["model"])


# --------------------------------------------------------------------------- #
# Weights-only format with an integrity hash
# --------------------------------------------------------------------------- #
def _canonical(d: dict) -> bytes:
    return json.dumps(d, sort_keys=True, separators=(",", ":")).encode()


def save_weights(model: Classifier) -> str:
    body = model.to_dict()
    return json.dumps({"model": body, "sha256": hashlib.sha256(_canonical(body)).hexdigest()})


def load_weights(text: str, expected_sha256: str | None = None) -> Classifier:
    saved = json.loads(text)
    digest = hashlib.sha256(_canonical(saved["model"])).hexdigest()
    if digest != saved["sha256"] or (expected_sha256 and digest != expected_sha256):
        raise ValueError(f"weights hash {digest[:12]} does not match the published hash")
    return Classifier.from_dict(saved["model"])
