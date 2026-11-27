import os, sys, wave
D = os.environ.get("PIPE_HOME", os.path.expanduser("~/pipe"))
sys.path.insert(0, D + "/pylib")
import numpy as np, sherpa_onnx
M = D + "/models/vits-piper-fr_FR-siwis-medium"
_e = None
def synth(text, path, speed=1.0):
    global _e
    if _e is None:
        _e = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=M + "/fr_FR-siwis-medium.onnx", tokens=M + "/tokens.txt", data_dir=M + "/espeak-ng-data"),
                num_threads=2, provider="cpu"), max_num_sentences=1))
    a = _e.generate(text, sid=0, speed=speed)
    x = np.asarray(a.samples, dtype=np.float32)
    if x.size == 0: raise RuntimeError("audio vide")
    x = np.clip(x / max(1e-6, np.abs(x).max()) * 0.9, -1, 1)
    pcm = (x * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(a.sample_rate); w.writeframes(pcm.tobytes())
    return len(pcm) / a.sample_rate
