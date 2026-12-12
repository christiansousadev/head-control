# HeadControl · Teclado virtual por permanência

[![Read in English](docs/readme-en.svg)](README.md)

Experimente um protótipo de acessibilidade que converte a orientação da cabeça em posição do ponteiro. Para digitar, mantenha o ponteiro sobre a tecla até completar o anel de progresso. O exemplo mostra uma passagem breve cancelada e duas seleções intencionais que escrevem **OI**.

![Movimentos sintéticos da cabeça selecionam O e I e depois ativam a pausa](docs/demo.gif)

## Executar a reprodução sem câmera

Abra o PowerShell na raiz do repositório com Python 3.12 disponível como `python`. A primeira instalação baixa as dependências. A reprodução usa tempos e coordenadas sintéticas e roda localmente.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m head_control demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m head_control demo
.\.venv\Scripts\python.exe -m head_control usar
```

A reprodução usa um teclado reduzido e o [perfil de exemplo](dados/exemplo/perfil.json) com permanência de 800 ms, zona de repouso zero e suavização desligada. Compare `saida/sessao.json` com a [sessão esperada](dados/esperados/sessao.json) após reproduzir [oi.jsonl](dados/exemplo/oi.jsonl).

| Instante | Ação | Texto |
|---|---|---|
| 1,5 s | Confirmar O | O |
| 3,2 s | Confirmar I | OI |
| 4,4 s | Pausar. A última tentativa de seleção é ignorada. | OI |

![Teclado da reprodução após confirmar as letras O e I](docs/tela.png)

## Experimentar o teclado completo

Feche a reprodução para continuar até `usar`, o último comando acima. Sem câmera, clique nas teclas ou digite pelo teclado físico. Em **Ajustes**, altere o tempo de permanência (300 a 5.000 ms), o ganho (20 a 250%), o contraste e o tamanho das letras. **Apagar** remove o último caractere. Para apagar todo o texto, use **Limpar** e depois **Confirmar**.

A [lógica de seleção](head_control/permanencia.py) cancela a contagem ao sair da tecla ou perder o rastreamento. Após confirmar, afaste-se da tecla por pelo menos 150 ms para permitir outra seleção. Após 400 ms de rastreamento inválido, o teclado pausa. Use **Retomar** ou o botão da janela e passe por um espaço neutro entre teclas antes de continuar.

## Rastreamento opcional da cabeça

Instale as dependências de câmera e baixe o modelo Face Landmarker do MediaPipe em `modelos/face.task`. Mantenha apenas um rosto visível. Troque o índice da câmera se necessário.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task' -OutFile 'modelos/face.task'
.\.venv\Scripts\python.exe -m head_control calibrar --camera 0 --perfil local/perfis/pessoal.json
.\.venv\Scripts\python.exe -m head_control usar --camera 0 --perfil local/perfis/pessoal.json
```

Na [calibração](head_control/pose.py), olhe para o centro e depois para esquerda, direita, cima e baixo dentro de limites confortáveis. Em cada posição, aguarde **12/12** leituras válidas e pressione Espaço. Esc cancela. O perfil registra os limites de cada eixo separadamente e começa com 850 ms de permanência. Se o centro ficar fora do intervalo medido, refaça a calibração.

Para controlar o ponteiro no monitor principal, acrescente `--controlar-sistema` ao comando `usar` com câmera e confirme na janela. Esse modo troca o teclado por uma área de teste do mouse. Permanecer em um raio de 20 pixels pelo tempo configurado dispara um clique real. Pause pela janela e pressione Esc com ela em foco para sair.

## Validação e limites

Os [testes](tests/test_teclado.py) conferem tempos, repetição de letras, perda de rastreamento e limites da calibração. Acrescente `--midia --sem-janela` a `demo` para recriar as imagens. A reprodução sintética exercita a lógica de seleção. Conforto, precisão da câmera e controle do sistema precisam de avaliação separada no dispositivo de uso.

---

[**Desenvolvedor Christian Sousa**](https://christiansousa.dev)
