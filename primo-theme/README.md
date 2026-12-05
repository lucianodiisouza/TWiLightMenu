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
└── background/
    ├── top.png            # tela de cima: faixa amarela + moldura da foto
    ├── bottom.png         # tela de baixo com a marca PRIMODEV
    ├── bottom_bubble.png  # balão com o nome do jogo
    └── bottom_moving.png  # modo de arrastar ícones
```

O TWiLight carrega PNG direto, sem precisar compilar com `grit`. Tudo o que o tema
não traz (ícones, caixas, bateria, botões L/R) vem do tema branco embutido.

Regras que as imagens precisam seguir:

- 256x192, RGB, sem transparência (pixels com alpha diferente de 255 são descartados).
- Magenta puro `#FF00FF` é transparente. Em `top.png`, a área (24,24)–(231,179) tem
  que continuar magenta: é onde aparece a foto.
- As cores de texto no `theme.ini` são BGR555 com o bit 15 ligado (preto = `0x8000`).

## Gerar de novo

```bash
pip install pillow
python3 primo-theme/tools/generate_theme.py
```

Opções: `--out` para outra pasta e `--font` para outra fonte do logotipo (padrão:
Arial Black do macOS).
