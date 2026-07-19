import torch
from doctr.models import recognition_predictor
from doctr.models.utils import add_whitelist
import numpy as np


ALLOWED = "0123456789/B"


def ocr_extract_label(image: np.ndarray) -> dict:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    predictor = recognition_predictor(
        "parseq",
        pretrained=True,
        symmetric_pad=True,
    ).to(device)

    with add_whitelist(predictor, ALLOWED):
        prediction = predictor([image])[0]

    text, confidence = prediction

    return {"raw": text, "confidence": float(confidence)}
