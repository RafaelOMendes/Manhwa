# -*- coding: utf-8 -*-
"""Leitura local (OCR) do inglês de cada balão, pra mandar só TEXTO pro Claude.

Imagem custa muito mais token que texto: com o OCR o Claude recebe as falas
prontas e só vê a imagem das que o OCR não leu com segurança (letra itálica
estilizada, efeito sonoro, recorte que nem é texto). Usa o RapidOCR (ONNX) na placa de vídeo (DirectML) quando dá, senão na CPU.

A fonte das scans em inglês é itálica: quando a leitura reta sai fraca, tenta de
novo "endireitando" o recorte (cisalhamento), que costuma ler bem melhor."""
import os
import re
import threading
from typing import List, Optional

import cv2
import numpy as np

CONF_MIN = 0.93  # abaixo disso a fala vai com imagem pro Claude conferir
_local = threading.local()


def disponivel() -> bool:
    try:
        import rapidocr  # noqa: F401
        return True
    except Exception:
        return False


def usa_gpu() -> bool:
    """Placa de vídeo pelo DirectML (pacote onnxruntime-directml; serve AMD/Intel/NVIDIA
    no Windows). TRADUCAO_OCR_GPU=0 força a CPU."""
    if os.environ.get("TRADUCAO_OCR_GPU", "1") == "0":
        return False
    try:
        import onnxruntime
        return "DmlExecutionProvider" in onnxruntime.get_available_providers()
    except Exception:
        return False


_motor_gpu = None
_trava_gpu = threading.Lock()  # o DirectML trava (segfault) com 2 leituras ao mesmo tempo


def _motor():
    global _motor_gpu
    if usa_gpu():
        with _trava_gpu:
            if _motor_gpu is None:
                import logging
                from rapidocr import RapidOCR
                logging.getLogger("RapidOCR").setLevel(logging.ERROR)
                _motor_gpu = RapidOCR(params={"EngineConfig.onnxruntime.use_dml": True})
        return _motor_gpu
    if getattr(_local, "motor", None) is None:
        import logging
        from rapidocr import RapidOCR
        logging.getLogger("RapidOCR").setLevel(logging.ERROR)
        _local.motor = RapidOCR()
    return _local.motor


def _ler(crop: np.ndarray, inclinacao: float):
    c = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    c = cv2.copyMakeBorder(c, 20, 20, 60, 60, cv2.BORDER_REPLICATE)
    h, w = c.shape[:2]
    if inclinacao:
        M = np.float32([[1, inclinacao, -inclinacao * h / 2], [0, 1, 0]])
        c = cv2.warpAffine(c, M, (w, h), borderMode=cv2.BORDER_REPLICATE)
    motor = _motor()
    if motor is _motor_gpu:
        with _trava_gpu:  # na placa, uma leitura por vez (e ela é rápida)
            r = motor(c)
    else:
        r = motor(c)
    if not r.txts:
        return "", 0.0, 0.0
    alturas = [abs(b[3][1] - b[0][1]) / 2 for b in r.boxes] if r.boxes is not None else []
    return " ".join(t.strip() for t in r.txts), float(np.mean(r.scores)), float(np.median(alturas)) if alturas else 0.0


def _parece_lixo(t: str) -> bool:
    letras = re.findall(r"[A-Za-z]", t)
    if len(letras) < 2:
        return not re.fullmatch(r"[\W\d]*", t or "")  # só pontuação ("......") é fala válida
    minusc = sum(1 for c in letras if c.islower())
    return minusc > len(letras) * 0.3  # as falas são em MAIÚSCULAS


def ler_blocos(Q: np.ndarray, blocos: List[list]) -> List[dict]:
    """[{id, en, conf, alt, escuro, duvida}] na ordem dos blocos."""
    H, W = Q.shape[:2]
    saida = []
    for i, (x0, y0, x1, y1, escuro) in enumerate(blocos):
        crop = Q[max(0, y0 - 6):min(H, y1 + 6), max(0, x0 - 6):min(W, x1 + 6)]
        txt, conf, alt = _ler(crop, 0)
        if conf < 0.97:
            t2, c2, a2 = _ler(crop, 0.22)
            if c2 > conf:
                txt, conf, alt = t2, c2, a2
        txt = re.sub(r"\s+", " ", txt).strip()
        saida.append({"id": i, "en": txt, "conf": round(conf, 2), "alt": round(alt, 1), "escuro": bool(escuro),
                      "duvida": (not txt) or conf < CONF_MIN or _parece_lixo(txt)})
    return saida


def tamanho_relativo(falas: List[dict]) -> Optional[float]:
    """Altura típica da letra das falas (mediana), pra dizer ao Claude o que é grito grande."""
    alts = [f["alt"] for f in falas if f["alt"] and not f["duvida"]]
    return float(np.median(alts)) if alts else None
