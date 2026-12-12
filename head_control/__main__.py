import argparse
from .arquivos import read_json, save_json
from .permanencia import Keyboard
from .visual import save_media


def main():
    p = argparse.ArgumentParser(description="HeadControl")
    p.add_argument("modo", choices=["demo", "usar", "calibrar"])
    p.add_argument("--entrada", default="dados/exemplo/oi.jsonl")
    p.add_argument("--saida", default="saida/sessao.json")
    p.add_argument("--perfil")
    p.add_argument("--camera", type=int)
    for option in ("sem-janela", "controlar-sistema", "midia"):
        p.add_argument("--" + option, action="store_true")
    args = p.parse_args()
    if args.modo == "calibrar":
        from .pose import Camera, calibrate

        calibrate(Camera(args.camera or 0), args.perfil or "local/perfis/pessoal.json")
        return
    data = read_json(args.perfil or "dados/exemplo/perfil.json")
    if args.modo == "demo":
        app = Keyboard(data, args.entrada)
        if args.midia:
            frames = []
            for t in [300, 500, 1000, 1350, 1550, 2200, 2800, 3200, 4000, 4400, 5700]:
                app.advance(t)
                frames.append(app.render())
            save_media(frames, "docs", 7)
        app.advance(float("inf"))
        save_json(args.saida, app.summary())
        print(app.summary())
        if not args.sem_janela:
            from .janela import display

            display("HeadControl", Keyboard(data, args.entrada))
        return
    from .janela import display
    from .pose import Camera

    if args.controlar_sistema and args.camera is None:
        p.error("Selecione a câmera para o controle do sistema.")
    camera = Camera(args.camera) if args.camera is not None else None
    display(
        "HeadControl",
        Keyboard(data, system=args.controlar_sistema),
        camera,
        args.controlar_sistema,
    )


if __name__ == "__main__":
    main()
