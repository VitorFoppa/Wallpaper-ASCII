# ASCII Wallpaper

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Linux-Mint-87CF3E?style=for-the-badge&logo=linuxmint&logoColor=white" />
  <img src="https://img.shields.io/badge/Cinnamon-Desktop-DC682E?style=for-the-badge" />
  <img src="https://img.shields.io/badge/GTK-3-4A86CF?style=for-the-badge&logo=gtk&logoColor=white" />
  <img src="https://img.shields.io/badge/GStreamer-Multimedia-EB8C00?style=for-the-badge" />
</p>

<p align="center">
  <strong>Transforme imagens comuns em experiências visuais animadas com ASCII.</strong>
  <br />
  Um projeto em Python para criar papéis de parede animados e explorar a integração com o ambiente Cinnamon no Linux.
</p>

---

## Sobre o projeto

O **ASCII Wallpaper** é um projeto desenvolvido em Python com o objetivo de transformar imagens convencionais em representações artísticas utilizando caracteres ASCII, criando uma experiência visual dinâmica para o desktop Linux.

A proposta é explorar diferentes níveis de resolução na representação ASCII, alternando entre imagens com menos detalhes e versões progressivamente mais definidas.

Além da geração visual, o projeto busca integrar essa experiência diretamente ao ambiente gráfico Cinnamon, utilizando recursos nativos do sistema para apresentar o conteúdo animado também no protetor de tela.

O desenvolvimento prioriza:

- Processamento e representação de imagens em ASCII.
- Transições visuais entre diferentes níveis de detalhamento.
- Reprodução contínua de conteúdo animado.
- Integração com o ambiente Cinnamon.
- Preservação da tela de bloqueio e do mecanismo de autenticação original.
- Gerenciamento adequado dos recursos de vídeo e interface gráfica.

## Objetivos

- Converter imagens pessoais em arte ASCII.
- Criar animações com diferentes níveis de resolução.
- Desenvolver uma experiência visual contínua, sem interrupções perceptíveis.
- Trabalhar com resolução de saída de 1366 × 768 pixels.
- Integrar a reprodução animada ao Cinnamon Screensaver.
- Manter compatibilidade com a estrutura original do protetor de tela.
- Implementar mecanismos de segurança, backup e restauração das alterações no sistema.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal do projeto |
| GTK 3 | Interface gráfica |
| GStreamer | Reprodução e gerenciamento de vídeo |
| GObject Introspection (PyGObject) | Integração entre Python e bibliotecas GTK/GStreamer |
| Cinnamon | Ambiente gráfico e protetor de tela |
| Git | Versionamento e controle de alterações |
| Linux | Plataforma de desenvolvimento e execução |

### Integração multimídia

A integração com o Cinnamon utiliza componentes do GTK e GStreamer.

A reprodução do vídeo é baseada em:

- `Gst.ElementFactory.make("playbin")`: gerenciamento da reprodução.
- `gtksink`: apresentação do vídeo dentro de um componente GTK.
- `Gtk.Stack`: gerenciamento das diferentes visualizações.
- `WallpaperStack`: componente responsável pela apresentação do papel de parede.
- `MonitorView`: gerenciamento da visualização e do ciclo de vida dos recursos.

## Funcionamento

O projeto trabalha com duas partes principais: a geração do conteúdo visual e sua apresentação no ambiente gráfico.

### 1. Transformação em ASCII

Uma imagem convencional é utilizada como origem para a criação de uma representação visual baseada em caracteres.

A proposta visual trabalha com diferentes níveis de detalhamento:

- **Baixa resolução:** representação simplificada, com menos caracteres.
- **Resolução intermediária:** equilíbrio entre simplicidade e definição.
- **Alta resolução:** maior quantidade de detalhes na imagem.

A intenção é alternar continuamente entre esses níveis, criando uma animação visual dinâmica.

### 2. Efeitos visuais

Além das representações ASCII tradicionais, o projeto possui diferentes variações visuais utilizadas durante o processamento:

- Efeito CRT.
- Scanlines.
- Pixelização.
- Diferentes níveis de resolução.

Essas variações permitem explorar diferentes estilos de representação da imagem original.

### 3. Geração do vídeo

O conteúdo processado é preparado para reprodução em vídeo.

Arquivo de saída utilizado no desenvolvimento:

```text
output/wallpaper_ascii.mp4
```

Resolução de referência:

```text
1366x768
```

### 4. Reprodução no Cinnamon

Para integrar o vídeo ao protetor de tela, foi desenvolvida uma implementação baseada na estrutura original do Cinnamon Screensaver.

A arquitetura utiliza:

```text
Cinnamon Screensaver
        |
      Stage
        |
   MonitorView
        |
   WallpaperStack
        |
     Gtk.Stack
        |
   GStreamer
        |
     playbin
        |
     gtksink
        |
  wallpaper_ascii.mp4
```

A implementação procura preservar os componentes originais responsáveis por:

- Gerenciamento da tela de bloqueio.
- Exibição do relógio.
- Sobreposição dos elementos da interface.
- Exibição do diálogo de desbloqueio.
- Autenticação do usuário via PAM.

O objetivo é adicionar a reprodução animada sem substituir o mecanismo de segurança do Cinnamon.

## Estrutura do projeto

O projeto está organizado em módulos independentes, separando a aplicação principal, o processamento de imagens, a geração de animações, a integração com o Cinnamon e os testes.

```text
Wallpaper-ASCII/
│
├── app/
│   ├── animacao/
│   ├── processamento/
│   ├── wallpaper/
│   ├── __init__.py
│   └── main.py
│
├── assets/
│   └── imagens/
│
├── backups/
│   └── cinnamon-screensaver/
│       ├── monitorView-original.py
│       ├── monitorView-video.py
│       ├── monitorView-video-duplicado.py
│       ├── monitorView-video-pre-lifecycle.py
│       ├── monitorView-video-v2.py
│       ├── monitorView-video-v2.py.before-user-path.bak
│       └── monitorView-video-v2.py.pre-eos
│
├── output/
│   ├── ascii_alta.png
│   ├── ascii_baixa.png
│   ├── ascii_intermediaria.png
│   ├── ascii_crt_alta.png
│   ├── ascii_crt_baixa.png
│   ├── ascii_crt_intermediaria.png
│   ├── ascii_scanlines_alta.png
│   ├── ascii_scanlines_baixa.png
│   ├── ascii_scanlines_intermediaria.png
│   ├── imagem_ascii.png
│   ├── imagem_preparada.png
│   ├── pixelizada_alta.png
│   ├── pixelizada_baixa.png
│   ├── pixelizada_intermediaria.png
│   └── wallpaper_ascii.mp4
│
├── scripts/
│   ├── instalar_cinnamon_wallpaper.sh
│   └── restaurar_cinnamon_wallpaper.sh
│
├── tests/
│   ├── components/
│   │   ├── teste_falha_componentes.py
│   │   ├── teste_falha_video.py
│   │   ├── teste_monitor_view.py
│   │   ├── teste_wallpaper_stack.py
│   │   ├── teste_wallpaper_stack_v2.py
│   │   └── teste_wallpaper_stack_loop.py
│   │
│   ├── gtk/
│   │   └── teste_video_gtk.py
│   │
│   └── integration/
│       ├── teste_recriacao_monitores.py
│       ├── teste_recriacao_monitores_v2.py
│       ├── teste_recriacao_monitores_v3.py
│       ├── teste_recriacao_monitores_v4.py
│       ├── teste_recriacao_monitores_v5.py
│       ├── teste_recriacao_monitores_v6.py
│       ├── teste_recriacao_monitores_v7.py
│       ├── teste_recriacao_monitores_v8.py
│       ├── teste_recriacao_monitores_v9.py
│       └── teste_recriacao_monitores_v10.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

### Organização dos módulos

| Diretório | Responsabilidade |
|---|---|
| `app/animacao/` | Recursos relacionados à criação e controle das animações. |
| `app/processamento/` | Processamento e transformação das imagens. |
| `app/wallpaper/` | Componentes relacionados à apresentação do papel de parede. |
| `assets/imagens/` | Imagens utilizadas como recursos de entrada. |
| `backups/` | Cópias e versões de referência dos arquivos originais do Cinnamon. |
| `output/` | Imagens processadas e vídeos gerados. |
| `scripts/` | Instalação e restauração da integração com o Cinnamon. |
| `tests/components/` | Testes individuais dos componentes. |
| `tests/gtk/` | Testes de reprodução e integração com GTK. |
| `tests/integration/` | Testes de integração e recriação dos monitores. |

## Instalação

### Pré-requisitos

- Linux com ambiente gráfico Cinnamon.
- Python 3.
- GTK 3.
- GStreamer.
- PyGObject.
- Git.

As bibliotecas GTK e GStreamer precisam estar disponíveis no sistema operacional.

### 1. Clonar o repositório

```bash
git clone https://github.com/VitorFoppa/Wallpaper-ASCII.git
```

Entre no diretório:

```bash
cd Wallpaper-ASCII
```

### 2. Criar o ambiente virtual

```bash
python3 -m venv .venv
```

Ative o ambiente:

```bash
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Observação:** GTK 3, GStreamer e PyGObject também dependem de bibliotecas do sistema. A instalação dessas dependências deve ser realizada conforme a distribuição Linux utilizada.

## Integração com Cinnamon

O projeto possui scripts específicos para instalar e restaurar a integração com o Cinnamon Screensaver.

### 1. Simular a instalação

Antes de modificar os arquivos do sistema, execute:

```bash
./scripts/instalar_cinnamon_wallpaper.sh --dry-run
```

O modo `--dry-run` verifica as condições da instalação sem aplicar as alterações.

### 2. Instalar

Após a validação:

```bash
./scripts/instalar_cinnamon_wallpaper.sh
```

O script realiza a integração com o Cinnamon Screensaver.

**Atenção:** a instalação modifica arquivos pertencentes ao sistema. Execute o procedimento com os privilégios solicitados pelo instalador e mantenha os backups disponíveis.

### 3. Restaurar a implementação original

Caso seja necessário retornar à implementação original:

```bash
./scripts/restaurar_cinnamon_wallpaper.sh
```

O procedimento permite reverter as alterações realizadas durante a integração.

## Testes

Os testes fazem parte do processo de desenvolvimento e validam principalmente o comportamento da reprodução de vídeo e o gerenciamento do ciclo de vida dos componentes.

### 1. Testes de componentes

Localização: `tests/components/`

Responsáveis por verificar o comportamento isolado dos componentes, incluindo:

- Funcionamento do `WallpaperStack`.
- Reprodução contínua do conteúdo.
- Comportamento do `MonitorView`.
- Tratamento de falhas nos componentes.
- Tratamento de erros durante a reprodução de vídeo.

### 2. Testes GTK

Localização: `tests/gtk/`

O arquivo `teste_video_gtk.py` verifica a integração da reprodução de vídeo com a interface GTK.

### 3. Testes de integração

Localização: `tests/integration/`

A sequência de testes de recriação dos monitores, da versão inicial até a V10, foi utilizada durante a evolução da integração com o Cinnamon Screensaver.

Os testes investigam aspectos como:

- Ciclo de vida dos componentes.
- Recriação das visualizações.
- Gerenciamento dos players GStreamer.
- Encerramento dos recursos anteriores.
- Continuidade da reprodução.
- Estabilidade da hierarquia de componentes.

A versão V10 representa a evolução mais recente dessa sequência de testes identificada no projeto.

### 4. Validação da implementação Python

A implementação utilizada na integração pode ser validada com:

```bash
/usr/bin/python3 - <<'PY'
from pathlib import Path

arquivo = Path(
    "backups/cinnamon-screensaver/monitorView-video-v2.py"
)

compile(arquivo.read_bytes(), str(arquivo), "exec")

print("OK: sintaxe Python válida.")
PY
```

## Segurança e estabilidade

Uma preocupação importante do projeto é não comprometer a funcionalidade original do protetor de tela.

Por isso, a integração considera alguns princípios:

1. Preservar a estrutura original do Cinnamon Screensaver.
2. Não substituir o mecanismo de autenticação.
3. Manter o diálogo de desbloqueio original.
4. Encerrar corretamente os recursos do GStreamer.
5. Evitar a permanência de players antigos após a recriação dos monitores.
6. Disponibilizar backup e procedimento de restauração.
7. Validar as alterações antes de aplicá-las ao sistema.

## Controle de arquivos locais

O ambiente virtual Python e os arquivos de cache não fazem parte do código-fonte do projeto.

Os seguintes itens devem permanecer fora do versionamento:

```gitignore
.venv/
__pycache__/
*.py[cod]
```

Os arquivos gerados em `output/` e as imagens em `assets/` devem ser versionados conforme sua importância para a demonstração, reprodução e execução do projeto.

## Status do desenvolvimento

<details>
<summary><strong>Funcionalidades implementadas e validadas</strong></summary>

- [x] Ambiente de desenvolvimento configurado.
- [x] Integração GTK 3 e GStreamer.
- [x] Identificação da estrutura original do Cinnamon Screensaver.
- [x] Reprodução de vídeo utilizando `playbin`.
- [x] Apresentação do vídeo com `gtksink`.
- [x] Implementação de gerenciamento de vídeo no `WallpaperStack`.
- [x] Implementação V2 do `MonitorView`.
- [x] Mecanismo de fallback para a imagem original em caso de erro.
- [x] Gerenciamento do encerramento dos recursos de vídeo.
- [x] Testes de reprodução contínua.
- [x] Testes de recriação dos monitores.
- [x] Validação da hierarquia `Overlay → MonitorView → WallpaperStack`.
- [x] Scripts de instalação e restauração.
- [x] Simulação da instalação com `--dry-run`.
- [x] Versionamento das alterações com Git.

</details>

<details>
<summary><strong>Próximas etapas</strong></summary>

- [ ] Validar a experiência completa utilizando o bloqueio real do Cinnamon.
- [ ] Verificar o comportamento após bloqueio e desbloqueio repetidos.
- [ ] Avaliar a estabilidade em diferentes sessões.
- [ ] Refinar a experiência visual das transições ASCII.
- [ ] Melhorar a documentação de instalação e configuração.
- [ ] Ampliar os testes de compatibilidade e desempenho.

</details>

## Motivação

Este projeto nasceu da ideia de transformar o papel de parede tradicional em algo mais dinâmico e experimental.

A arte ASCII oferece uma maneira diferente de representar imagens, combinando programação, processamento visual e criatividade.

Mais do que desenvolver um conversor de imagens, o objetivo é explorar como tecnologias de interface gráfica e multimídia podem ser utilizadas para modificar a experiência de uso de um ambiente Linux.

## Autor

**Vitor Foppa**

Desenvolvido como projeto pessoal de estudos e experimentação em Python, Linux, interfaces gráficas e processamento multimídia.

- GitHub: [@VitorFoppa](https://github.com/VitorFoppa)

---

<p align="center">
  Desenvolvido com Python, Linux e muita curiosidade.
  <br />
  <strong>ASCII Wallpaper</strong>
</p>