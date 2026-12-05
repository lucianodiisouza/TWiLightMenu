# Tema PRIMODEV para o TWiLight Menu++

Tema neo-brutalista para o menu estilo DSi do TWiLight Menu++, com a paleta do
[primo-brutality](https://github.com/lucianodiisouza/primo-brutality): fundo creme,
bordas pretas grossas, sombras duras e destaques em rosa e amarelo.

## Instalar no cartão SD

1. Copie a pasta `_nds` daqui para a raiz do cartão (ela se mistura com a `_nds` que já existe).
2. No DSi, abra o TWiLight Menu++ → **Configurações** → **Tema**: escolha **DSi** e, no tema do DSi, escolha **PRIMODEV**.

## O que tem no tema

```
_nds/TWiLightMenu/dsimenu/themes/PRIMODEV/
├── theme.ini              # posições e cores do texto
├── background/
│   ├── top.png            # tela de cima: faixa amarela + moldura da foto
│   ├── bottom.png         # tela de baixo com a marca PRIMODEV
│   ├── bottom_bubble.png  # balão com o nome do jogo
│   └── bottom_moving.png  # modo de arrastar ícones
├── battery/               # bateria: níveis 0–4, carregando, modo DS
├── volume/                # volume: mudo e 1–4 barras
├── ui/                    # botões L/R, ativos e apagados
└── grf/
    ├── icon_*.bmp         # ícones dos consoles (NES, SNES, GBA, MD...)
    ├── box.bmp            # caixa do jogo: cheia e vazia
    ├── folder.bmp         # pasta
    ├── start_border.bmp   # borda que pulsa em volta do jogo selecionado
    ├── start_text.bmp     # START em cada idioma do DS
    ├── icon_settings.bmp  # configurações
    ├── button_arrow.bmp   # setas da barra de baixo e contorno da janela de rolagem
    ├── scroll_window.bmp  # janela de rolagem
    ├── bips.bmp           # pontinhos de posição: jogo, vazio, configurações
    ├── brace.bmp          # colchetes nas pontas da fileira
    ├── bubble.bmp         # ponta do balão
    ├── moving_arrow.bmp   # seta do modo de arrastar
    ├── launch_dot.bmp     # pontos da animação ao abrir um jogo
    ├── wirelessicons.bmp  # selos de jogo sem fio (local e Wi-Fi)
    ├── dialogbox.bmp      # caixa de diálogo
    ├── cornerbutton.bmp   # menu rápido: configurações e menu do sistema
    ├── small_cart.bmp     # menu rápido: cartão, SD, GBA, manual, apps
    └── progress.bmp       # carregando
```

Nada aqui precisa ser compilado com `grit`. O tema cobre tudo o que o menu estilo DSi
desenha. As variantes que ele não traz (ícones grandes, foto ligada) usam as imagens
PRIMODEV comuns; `box_full`, `box_empty`, `cursor` e os fundos `_ds`/`_l`/`_r` só
existem no tema 3DS.

Regras que os fundos precisam seguir:

- 256x192, RGB, sem transparência (pixels com alpha diferente de 255 são descartados).
- Magenta puro `#FF00FF` é transparente. Em `top.png`, a área (24,24)–(231,179) tem
  que continuar magenta: é onde aparece a foto.
- As cores de texto no `theme.ini` são BGR555 com o bit 15 ligado (preto = `0x8000`).

Regras da bateria, do volume e dos botões L/R (`battery/`, `volume/`, `ui/`):

- PNG RGBA. Só pixels 100% opacos são desenhados; o resto mostra o fundo.
- Bateria 18x11, desenhada em (235,5). Volume 18x12, em (4,5). Botões 78x20, em (0,172) e (178,172), na
  tela de cima. O texto dos botões é desenhado pelo menu, com as cores
  `FontPaletteOverlay` (ativo) e `FontPaletteDisabled` (apagado) do `theme.ini`.

Regras dos ícones e sprites (`grf/`):

- BMP de 4 bits (16 cores), sem compressão, largura múltipla de 8.
- A cor de índice 0 da paleta é transparente (aqui, magenta).
- Cada sprite tem o mesmo tamanho do original; os de vários quadros são empilhados
  na vertical (ex.: `icon_gb.bmp` tem 32x64: GB em cima, GBC embaixo).
- `start_border.bmp` (32x256) tem 3 quadros de 32x80: cada um é a metade esquerda da
  borda, que o menu espelha para a direita e alterna (0-1-2-1-0) para pulsar. A faixa
  preta embaixo é onde o menu escreve START. `StartBorderUserPalette = 0` no
  `theme.ini` impede que a cor do perfil do DSi mude a borda.
- `start_text.bmp` tem 8 quadros de 64x16, um por idioma (JP, EN, FR, DE, IT, ES,
  ZH, KO). Os latinos usam a fonte de pixel; japonês, chinês e coreano reaproveitam
  as letras do tema original, pintadas de branco.
- Os sprites que o menu recolore com a cor do perfil do DSi têm `...UserPalette = 0`
  no `theme.ini`, para manter as cores da marca.

## Gerar de novo

```bash
pip install pillow
python3 primo-theme/tools/generate_theme.py   # fundos
python3 primo-theme/tools/generate_icons.py   # ícones e sprites
python3 primo-theme/tools/generate_ui.py      # bateria, volume e botões L/R
```

`generate_theme.py` aceita `--out` para outra pasta e `--font` para outra fonte do
logotipo (padrão: Arial Black do macOS). `generate_icons.py` e `generate_ui.py` aceitam
`--out` e `--preview arquivo.png` para salvar uma prévia ampliada. Os rótulos dos ícones usam
uma fonte de pixel 5x7 desenhada no próprio script.
