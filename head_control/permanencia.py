from math import dist
from .replay import Timeline
from .visual import frame, box, text, cursor, INK, MUTED, WHITE, TEAL, LINE


def normalize(angle, limits, profile):
    lo, center, hi = limits
    if (lo - center) * (hi - center) >= 0:
        raise ValueError("Limites precisam envolver o centro.")
    delta = angle - center
    direction = 1 if delta * (hi - center) > 0 else -1
    reach = abs((hi if direction > 0 else lo) - center)
    amount = abs(delta) / reach
    dead = profile["repouso"]
    value = max(0, (amount - dead) / (1 - dead)) * profile["ganho"]
    return 0.5 + 0.5 * direction * min(1, value)


class Keyboard(Timeline):
    def __init__(self, profile, source=None, system=False):
        self.profile = profile
        self.system = system
        self.high = False
        self.large = False
        self.screen = None
        super().__init__(source)

    def reset(self):
        self.pos = None
        self.paused = self.neutral = self.confirm = False
        self.target = self.lock = self.left = self.invalid = self.anchor = None
        self.held = self.clock = 0
        self.value = ""
        self.actions = []

    def keys(self):
        if self.paused:
            return [("Retomar", 0.75, 0.75, 0.24, 0.24)]
        if self.system:
            return []
        if self.source:
            return [
                ("O", 0.25, 0.25, 0.2, 0.2),
                ("I", 0.75, 0.25, 0.2, 0.2),
                ("Pausa", 0.75, 0.75, 0.2, 0.2),
            ]
        keys = []
        for row, letters in enumerate(["QWERTYUIOP", "ASDFGHJKLÇ", "ZXCVBNM"]):
            for column, letter in enumerate(letters):
                keys.append(
                    (
                        letter,
                        (column + 0.5 + (10 - len(letters)) / 2) / 10,
                        (row + 0.5) / 4,
                        0.09,
                        0.20,
                    )
                )
        for i, label in enumerate(
            ["Espaço", "Apagar", "Confirmar" if self.confirm else "Limpar", "Pausa"]
        ):
            keys.append((label, (i + 0.5) / 4, 0.875, 0.231, 0.2))
        return keys

    def hit(self, x, y):
        for key, cx, cy, w, h in self.keys():
            if abs(x - cx) <= w / 2 and abs(y - cy) <= h / 2:
                return key
        return None

    def action(self, key, t):
        if self.paused and key != "Retomar":
            return
        self.actions.append(dict(tecla=key, t_ms=t))
        if key == "Pausa":
            self.paused = True
        elif key == "Retomar":
            self.paused = False
            self.neutral = True
            self.anchor = None
        elif key == "Apagar":
            self.value = self.value[:-1]
        elif key == "Confirmar" and self.confirm:
            self.value = ""
        elif key == "Clique":
            import pyautogui

            pyautogui.click()
        elif key == "Espaço":
            self.value += " "
        elif len(key) == 1:
            self.value += key
        self.confirm = key == "Limpar"
        self.target = None
        self.lock = key
        self.left = None

    def observe(self, t, obs):
        self.clock = t
        if not obs["valida"]:
            self.target = self.pos = None
            if self.invalid is None:
                self.invalid = t
            if t - self.invalid >= 400 and not self.paused:
                self.action("Pausa", t)
            return
        self.invalid = None
        point = tuple(
            normalize(obs[k], self.profile[k], self.profile)
            for k in ("horizontal", "vertical")
        )
        if self.pos:
            point = tuple(
                a + (b - a) * self.profile["peso"] for a, b in zip(self.pos, point)
            )
        self.select(t, point)

    def select(self, t, point):
        self.pos = point
        key = self.hit(*point)
        if self.neutral:
            if key is None:
                self.neutral = False
                self.lock = None
            return
        if self.system and not self.paused:
            import pyautogui

            w, h = pyautogui.size()
            x, y = point
            pixel = (2 + round(x * (w - 5)), 2 + round(y * (h - 5)))
            pyautogui.moveTo(*pixel, _pause=False)
            if self.anchor is None or dist(self.anchor, pixel) > 20:
                self.anchor = pixel
                self.target = self.lock = None
            key = "Clique"
        if self.lock:
            if key == self.lock:
                self.left = None
                return
            if self.left is None:
                self.left = t
            if t - self.left < 150:
                return
            self.lock = None
        if key != self.target:
            self.target = key
            self.held = t
        if key and t - self.held >= self.profile["tempo"]:
            self.action(key, t)

    def pointer(self, x, y, kind):
        if kind == "press":
            key = self.hit((x - 40) / 1040, (y - 212) / 420)
            if key:
                self.action(key, self.clock)

    def shortcut(self, key):
        if key == "Backspace":
            self.action("Apagar", self.clock)
        elif key == " ":
            self.action("Espaço", self.clock)
        elif len(key) == 1 and key.isalpha():
            self.action(key.upper(), self.clock)

    def settings(self):
        from PySide6.QtWidgets import (
            QDialog,
            QFormLayout,
            QSpinBox,
            QCheckBox,
            QDialogButtonBox,
        )

        panel = QDialog()
        panel.setWindowTitle("Ajustes")
        form = QFormLayout(panel)
        tempo = QSpinBox()
        tempo.setRange(300, 5000)
        tempo.setValue(self.profile["tempo"])
        form.addRow("Tempo (ms)", tempo)
        gain = QSpinBox()
        gain.setRange(20, 250)
        gain.setValue(round(self.profile["ganho"] * 100))
        form.addRow("Ganho (%)", gain)
        toggles = []
        for label, value in (
            ("Alto contraste", self.high),
            ("Letras grandes", self.large),
        ):
            opt = QCheckBox(label)
            opt.setChecked(value)
            form.addRow(opt)
            toggles.append(opt)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(panel.accept)
        buttons.rejected.connect(panel.reject)
        form.addRow(buttons)
        if panel.exec():
            self.profile.update(tempo=tempo.value(), ganho=gain.value() / 100)
            self.high, self.large = [opt.isChecked() for opt in toggles]

    def controls(self):
        return [
            (
                "Pausar / retomar",
                lambda: self.action("Retomar" if self.paused else "Pausa", self.clock),
            ),
            ("Ajustes", self.settings),
        ]

    def summary(self):
        return dict(texto=self.value, pausado=self.paused, acoes=self.actions)

    def hint(self):
        return "Seleção por permanência    •    Afaste o ponteiro para repetir a letra    •    Esc: sair"

    def render(self):
        image, d = frame(
            "HeadControl",
            "Teclado por permanência",
            "Pausado" if self.paused else f"Seleção em {self.profile['tempo']} ms",
            not self.paused,
        )
        box(d, (40, 106, 1080, 196), WHITE, edge=LINE)
        text(d, 65, 132, self.value[-32:] + "|", 32, INK, True)
        if self.paused:
            text(d, 560, 300, "Controle em pausa", 36, INK, True, "mm")
        elif self.system:
            text(d, 560, 300, "Cursor do monitor principal", 32, INK, True, "mm")
        for label, x, y, w, h in self.keys():
            px, py = 40 + 1040 * x, 212 + 420 * y
            focus = label == self.target
            fill = TEAL if focus else INK if self.high else WHITE
            box(
                d,
                (px - w * 520, py - h * 210, px + w * 520, py + h * 210),
                fill,
                17,
                TEAL if focus else LINE,
            )
            text(
                d,
                px,
                py,
                label,
                36 if self.large else 28,
                WHITE if self.high or focus else INK,
                True,
                "mm",
            )
        if self.pos:
            x, y = self.pos
            px, py = 40 + 1040 * x, 212 + 420 * y
            cursor(d, px + 32, py - 20)
            if self.target:
                part = min(1, (self.clock - self.held) / self.profile["tempo"])
                d.arc(
                    (px + 9, py - 43, px + 55, py + 3),
                    -90,
                    -90 + 360 * part,
                    fill="#f5ac38",
                    width=6,
                )
        text(d, 40, 653, "Seleções   " + str(len(self.actions)), 17, MUTED, True)
        return image
