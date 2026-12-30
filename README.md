# Convui Organic — v0.2.0

A família tipográfica autoral da Convui. A Regular (400) aprovada na v0.1 foi preservada: os contornos TrueType, métricas horizontais e a renderização das amostras verificadas são idênticos. Os novos pesos foram desenhados por expansão/contração controlada dos contornos originais, com correções localizadas de terminais, pequenos resíduos de união e diacríticos. Não foi usada outra fonte como base.

## Fontes

| Peso | Estilo |
| --- | --- |
| 100 | Thin |
| 200 | ExtraLight |
| 300 | Light |
| 400 | Regular |
| 500 | Medium |
| 600 | SemiBold |
| 700 | Bold |
| 800 | ExtraBold |

- 8 pesos estáticos em TTF, OTF e WOFF2.
- Fonte variável TrueType e WOFF2, eixo contínuo `wght` 100–800 (400 padrão).
- 373 glifos, 351 caracteres Unicode, ASCII imprimível, Latin-1 imprimível, Latin Extended-A completo.
- Ligaturas padrão `fi/fl`, discricionárias `co/cv/nv/ui/ft/st/ct/tt`, composição de acentos e numerais tabulares, kerning inicial.

## Testar sem instalar

Descompacte o ZIP e abra `proof.html` no navegador. O laboratório usa a WOFF2 variável incluída, oferece controle de peso/tamanho, ligaturas, numerais tabulares, kerning, fundo escuro e amostras de componentes. Funciona offline.

## Uso CSS

```css
@font-face {
  font-family: "Convui Organic";
  src: url("./fonts/ConvuiOrganic-Variable.woff2") format("woff2");
  font-weight: 100 800;
  font-style: normal;
  font-display: swap;
}
:root { font-family: "Convui Organic", sans-serif; }
.brand { font-variant-ligatures: common-ligatures discretionary-ligatures; }
```

Para instalar localmente, escolha a variável TTF OU os pesos estáticos (TTF ou OTF), evitando instalar a mesma família em vários formatos simultaneamente. Depois de substituir uma versão anterior, limpe a duplicidade de fontes/reinicie os aplicativos.

## Fonte editável e build

- `source/ConvuiOrganic-UFO.designspace`: designspace com oito masters editáveis UFO v3 (contornos quadráticos compatíveis).
- `source/masters/`: UFO e TTF de cada master.
- `source/ConvuiOrganic.designspace`: designspace utilizado para gerar o binário variável com masters TTF.
- `source/ConvuiOrganic-Regular.ttf` e OTF: binários da Regular original, preservados como entrada.
- `source/regular-original/`: arquivo da v0.1, incluindo UFO cúbico, caminhos vetoriais originais, fontes de desenho e features.
- `source/build_family.py`: pipeline de expansão/contração, ajustes ópticos e geração de formatos.
- `source/validate_family.py`: testes e relatório JSON.
- `source/specimen_family.py`: pranchas renderizadas em Pillow.
- `proof/`: pranchas de família e tamanhos, relatório de teste.

Requisitos: Python 3, FontTools com Brotli, Pillow/RAQM. O código tem fallback de Brotli para o Python do sistema Debian; o teste de WOFF2 nesta versão usa especificamente `/usr/bin/python3`, ajustável em outro SO.

```bash
python -m pip install "fonttools[woff]" pillow
python source/build_family.py
python source/validate_family.py
python source/specimen_family.py
```

O designspace UFO serve para edição visual profissional; o script gera novamente os masters a partir da Regular original e não importa automaticamente as alterações feitas manualmente nos UFO.

## Validação e limites

Testes locais: oito pesos, dois formatos desktop, equivalência de amostras portuguesas NFC/NFD, Latin-1/Latin Extended-A, kerning AV, ligaturas e numerais tabulares, seis tamanhos (12/14/16/24/48/96 px), 29 posições do eixo (progressão de tinta), nove WOFF2 decodificados e comparação de métricas com a variável. A Regular estática foi preservada inclusive em OTF.

Esta é a família de trabalho para identidade e prototipação, não uma revisão tipográfica final profissional: os novos pesos são derivados dos contornos compatíveis, não oito desenhos inteiramente independentes. O kerning inicial foi preservado; não houve kerning óptico exaustivo por peso ou hinting manual. Combinações arbitrárias de marcas ainda não têm GPOS mark/mkmk completo. Não há itálico ou monoespaçada. Não houve testes manuais em Windows, macOS, Figma ou navegadores reais. Licença OFL é a proposta, pendente da aprovação final do proprietário; nada foi publicado.
