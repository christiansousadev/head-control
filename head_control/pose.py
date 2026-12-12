from pathlib import Path
from statistics import median
from .arquivos import save_json


class Camera:
    def __init__(self, device):
        import cv2
        import mediapipe as mp

        model = Path("modelos/face.task")
        if not model.is_file():
            raise ValueError("Instale modelos/face.task conforme o README.")
        self.cv2, self.mp = cv2, mp
        opts = mp.tasks.vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_buffer=model.read_bytes()),
            num_faces=2,
            output_facial_transformation_matrixes=True,
        )
        self.reader = mp.tasks.vision.FaceLandmarker.create_from_options(opts)
        self.capture = cv2.VideoCapture(device)
        if not self.capture.isOpened():
            self.close()
            raise ValueError("Câmera indisponível. Confira o índice e as permissões.")

    def read(self):
        ok, bgr = self.capture.read()
        if not ok:
            raise RuntimeError("Câmera desconectada.")
        cv2 = self.cv2
        rgb = cv2.cvtColor(cv2.flip(bgr, 1), cv2.COLOR_BGR2RGB)
        result = self.reader.detect(
            self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        )
        matrices = result.facial_transformation_matrixes
        if len(matrices) != 1:
            return {"valida": False}, rgb
        angles, *_ = cv2.RQDecomp3x3(matrices[0][:3, :3].copy())
        return {"valida": True, "horizontal": angles[1], "vertical": angles[0]}, rgb

    def close(self):
        self.capture.release()
        self.reader.close()


def calibrate(camera, filename):
    cv2 = camera.cv2
    points = []
    try:
        for label in ["Centro", "Esquerda", "Direita", "Cima", "Baixo"]:
            samples = []
            while True:
                item, rgb = camera.read()
                if item["valida"]:
                    samples.append((item["horizontal"], item["vertical"]))
                    samples = samples[-12:]
                else:
                    samples.clear()
                view = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
                cv2.putText(
                    view,
                    f"{label}: {len(samples)}/12 | Espaco confirmar | Esc sair",
                    (10, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 255),
                    2,
                )
                cv2.imshow("HeadControl", view)
                key = cv2.waitKey(10) & 255
                if key == 27:
                    return
                if key == 32 and len(samples) == 12:
                    points.append([median(values) for values in zip(*samples)])
                    break
        c, l, r, u, d = points
        profile = dict(
            horizontal=[l[0], c[0], r[0]],
            vertical=[u[1], c[1], d[1]],
            peso=0.32,
            repouso=0.04,
            ganho=1,
            tempo=850,
        )
        for axis in ("horizontal", "vertical"):
            a, b, z = profile[axis]
            if (a - b) * (z - b) >= 0 or min(abs(a - b), abs(z - b)) < 0.5:
                raise ValueError(
                    "Extremos inválidos. Refaça a calibração com variação de ângulo."
                )
        save_json(filename, profile)
    finally:
        camera.close()
        cv2.destroyAllWindows()
