# HeadControl · Dwell-based virtual keyboard

[![Ler em português (PT-BR)](docs/readme-pt-br.svg)](README.pt-BR.md)

Explore an accessibility prototype that turns head orientation into a pointer. To type, hold the pointer on a key until its progress ring fills. The sample shows how a quick pass over a key gets canceled while two deliberate selections produce **OI** (“hello” in Portuguese).

![Synthetic head movement selects O and I, then activates pause](docs/demo.gif)

## Run the replay without a camera

Open PowerShell in the repository root with Python 3.12 available as `python`. The first installation downloads the dependencies. The replay uses synthetic timestamps and coordinates and runs locally.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m head_control demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m head_control demo
.\.venv\Scripts\python.exe -m head_control usar
```

The replay uses a reduced keyboard and the [sample profile](dados/exemplo/perfil.json), with an 800 ms dwell time, zero dead zone and no smoothing. Compare `saida/sessao.json` with the [expected session](dados/esperados/sessao.json) after replaying [oi.jsonl](dados/exemplo/oi.jsonl).

| Time | Action | Text |
|---|---|---|
| 1.5 s | Confirm O | O |
| 3.2 s | Confirm I | OI |
| 4.4 s | Pause. The last attempted selection is ignored. | OI |

![Replay keyboard after selecting the letters O and I](docs/tela.png)

## Try the full keyboard

Close the replay to proceed to `usar`, the final command above. Without a camera you can click keys or type with the physical keyboard. Use **Ajustes** to change dwell time (300–5,000 ms), gain (20–250%), contrast and letter size. **Apagar** removes the last character. To clear the text, choose **Limpar** followed by **Confirmar**.

The [selection logic](head_control/permanencia.py) cancels the timer when you leave a key or tracking becomes invalid. After a selection, move off the key for at least 150 ms to allow another. After 400 ms of invalid tracking, the keyboard pauses. Choose **Retomar** or use the toolbar, then pass through a gap between keys to resume.

## Optional head tracking

Install the camera dependencies and download the MediaPipe Face Landmarker model to `modelos/face.task`. Keep a single face in view. Set a different camera index if required.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task' -OutFile 'modelos/face.task'
.\.venv\Scripts\python.exe -m head_control calibrar --camera 0 --perfil local/perfis/pessoal.json
.\.venv\Scripts\python.exe -m head_control usar --camera 0 --perfil local/perfis/pessoal.json
```

During [calibration](head_control/pose.py), face the center, then look left, right, up and down within a comfortable range. At each position wait for **12/12** valid samples and press Space. Esc cancels. The resulting profile records the movement limits of each axis separately and starts with an 850 ms dwell time. If the center lies outside the measured range, repeat calibration.

To control the primary monitor pointer, add `--controlar-sistema` to the camera-enabled `usar` command and confirm the dialog. This replaces the keyboard with a mouse test area. Keeping the pointer within a 20-pixel radius for the dwell time triggers a real click. Pause from the window and press Esc with the window focused to exit.

## Validation and limits

The [tests](tests/test_teclado.py) check timing, repeated letters, tracking loss and calibration limits. Add `--midia --sem-janela` to `demo` to regenerate the images. The synthetic replay exercises selection logic. Comfort, camera accuracy and system control must be assessed separately on the target device.

---

[**Developer Christian Sousa**](https://christiansousa.dev)
