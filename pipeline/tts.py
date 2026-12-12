import os, sys, wave
D = os.environ.get("PIPE_HOME", os.path.expanduser("~/pipe"))
sys.path.insert(0, D + "/pylib")
import numpy as np, sherpa_onnx
MODELS = {"fr": ("vits-piper-fr_FR-siwis-medium", "fr_FR-siwis-medium.onnx"), "ar": ("vits-piper-ar_JO-kareem-medium", "ar_JO-kareem-medium.onnx")}
_e = {}
def synth(text, path, speed=1.0, lang="fr"):
    if lang not in _e:
        d, f = MODELS[lang]; M = D + "/models/" + d
        _e[lang] = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=M + "/" + f, tokens=M + "/tokens.txt", data_dir=M + "/espeak-ng-data"),
                num_threads=2, provider="cpu"), max_num_sentences=1))
    a = _e[lang].generate(text, sid=0, speed=speed)
    x = np.asarray(a.samples, dtype=np.float32)
    if x.size == 0: raise RuntimeError("audio vide")
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    pcm = (x * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(a.sample_rate); w.writeframes(pcm.tobytes())
    return len(pcm) / a.sample_rate
