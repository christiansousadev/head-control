# HeadControl · Teclado virtual por permanência

Protótipo de acessibilidade para digitar movendo a cabeça. No exemplo, uma breve passagem pela tecla I é cancelada. Duas permanências completas escrevem OI e uma pausa impede a última tentativa de digitação.

![Demonstração sintética](docs/demo.gif)

## Rodar a demonstração

Com Python 3.12 e PowerShell, abra esta pasta. A demonstração funciona com os dados sintéticos versionados e dispensa webcam. O preparo inicial baixa dependências.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m head_control demo --sem-janela
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m head_control demo
.\.venv\Scripts\python.exe -m head_control usar
```

Confira em `saida/sessao.json` a seleção de O aos 1500 ms e de I aos 3200 ms. A pausa entra aos 4400 ms. O comando `demo --sem-janela --midia` recria a demonstração visual. O modo `usar` abre o teclado completo. Mantenha o ponteiro sobre uma tecla pelo tempo indicado ou use o teclado físico. O botão de ajustes muda tamanho, tempo, contraste e resposta.

## Seleção por permanência

Um anel acompanha o tempo no alvo. Sair da tecla zera a contagem. Após a confirmação, afaste-se por 150 ms para liberar uma nova letra. Durante a pausa, a área de retomada e o botão da janela continuam ativos. Uma leitura inválida cancela a seleção em andamento. Quatro décimos de segundo de ausência levam à pausa automática. A retomada pede passagem por um espaço neutro.

## Câmera opcional

Instale as dependências adicionais e guarde o modelo oficial do MediaPipe em `modelos/face.task` dentro da pasta do projeto. Os comandos abaixo fazem o download uma vez. A captura e a interpretação ocorrem no computador.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-camera.txt
New-Item -ItemType Directory -Path modelos -Force | Out-Null
Invoke-WebRequest -Uri 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task' -OutFile 'modelos/face.task'
.\.venv\Scripts\python.exe -m head_control calibrar --camera 0 --perfil local/perfis/pessoal.json
.\.venv\Scripts\python.exe -m head_control usar --camera 0 --perfil local/perfis/pessoal.json
```

Ajuste a câmera para que apenas uma pessoa apareça. Indique o centro, depois cada extremo confortável. Use Espaço para confirmar ou Esc para cancelar. O arquivo local guarda limites e parâmetros de controle. O cálculo usa a orientação estimada do rosto e calibra os dois sentidos de cada eixo separadamente. Altere o índice 0 se necessário.

Para usar o ponteiro do monitor principal, acrescente `--controlar-sistema` ao comando de uso com câmera e confirme. Esse modo troca o teclado por uma área de teste do mouse. O movimento estável em raio de 20 pixels dispara um clique. Use a pausa da janela e Esc para sair. O simulador usa `dados/exemplo/perfil.json`, com zona de repouso zero e suavização desligada.

## Verificação e limites

Os testes usam o relógio da sequência sintética. Os resultados de referência são determinísticos. Luz, enquadramento e resolução da câmera afetam o uso ao vivo. A validação automatizada cobre os dados simulados e preserva o controle do computador. A sessão com câmera e os atalhos reais precisam ser conferidos no equipamento de destino.

[Captura da interface](docs/tela.png) · [Exemplos de entrada](dados/exemplo) · [Resultados esperados](dados/esperados)
