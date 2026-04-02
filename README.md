# Rockit Vision - Hand Gesture Recognition

Este projeto foi desenvolvido durante a NLW 22 Operator da Rocketseat. O NLW (Next Level Week) é um evento intensivo de programação e, a edição Operator tem como foco o conceito onde o profissional atua como um Operador de Inteligência Artificial para construir soluções completas e de alto nível.

Todo o código, a arquitetura e a interface deste sistema foram desenvolvidos por Inteligência Artificial, operada por mim. Este projeto serve como um caso de uso prático de como a colaboração estratégica entre um operador humano e a IA pode resultar em aplicações robustas e modernas em pouco tempo.

Ao longo da NLW 22 aprendemos sobre como o computador pode reconhecer números de forma prática e usamos modelos do Hugging Face para Image Classification, Image Segmentation e Object Detection. Por fim, desenvolvemos o Rockit Vision como aplicação web para reconhecimento de gestos.

---

## Sobre o Rockit Vision

O Rockit Vision é um sistema de reconhecimento de gestos em tempo real que utiliza Visão Computacional para identificar articulações das mãos (landmarks) e classificar gestos através de um modelo de Machine Learning customizado.

### Funcionalidades

- **Reconhecimento Dual-Hand:** Processamento de até duas mãos simultaneamente.
- **Match de Gestos:** Identificação de quando as duas mãos realizam o mesmo gesto, acionando a exibição de uma imagem temática correspondente.
- **Controle de Transmissão:** Ajuste dinâmico da qualidade da imagem (compressão JPEG) via WebSockets para otimização de banda.
- **Visualização Customizada:** Opção para ocultar ou exibir os pontos de articulação (landmarks) da mão no feed de vídeo.
- **Performance:** Contador de FPS integrado para monitoramento da fluidez do sistema.

### Gestos Suportados

O sistema reconhece e exibe artes para os seguintes gestos:
- Paz
- Joinha
- Olá
- Hangloose

---

## Tecnologias Utilizadas

A stack tecnológica foi selecionada com foco em performance e agilidade:

- **FastHTML:** Framework Python para construção de interfaces web reativas.
- **MediaPipe:** Solução do Google para extração de pontos 3D das mãos.
- **Scikit-learn:** Utilizado para o modelo de classificação de gestos.
- **WebSockets:** Comunicação bidirecional contínua entre cliente e servidor.
- **Uv:** Gerenciador de pacotes e ambientes Python de alta performance.

---

## Como Executar o Projeto

### 1. Pré-requisitos
- Python 3.12 ou superior.
- Webcam funcional.
- (Opcional) Gerenciador [uv](https://github.com/astral-sh/uv).

### 2. Instalação das Dependências

Utilizando o **uv**:
```bash
uv sync
```

Utilizando o **pip**:
```bash
pip install -r requirements.txt
```

### 3. Configuração de Modelos

Por razões de segurança, os modelos treinados não estão incluídos diretamente neste repositório público. Para que a aplicação funcione, você deve garantir que os seguintes arquivos estejam presentes na pasta `models/`:

-   `gesture_recognizer.task`: Modelo base do MediaPipe para reconhecimento de gestos.
-   `gesture_model.joblib`: Modelo Scikit-learn customizado para classificação.
-   `label_encoder.joblib`: Codificador de labels utilizado pelo modelo.

> [!IMPORTANT]
> A aplicação não iniciará corretamente se esses arquivos estiverem ausentes na pasta `./models/`.

### 4. Ativos de Gestos

Para a funcionalidade de "Match de Gestos", o sistema procura por imagens correspondentes em `./assets/images/gestures/`. Certifique-se de que as imagens (ex: `paz.png`, `ola.png`) correspondam aos nomes dos gestos cadastrados no seu classificador.

### 5. Execução

Com o **uv**:
```bash
uv run app.py
```

Com **Python**:
```bash
python app.py
```

### 6. Acesso
Abra o navegador no link fornecido pelo terminal.

---

## Funcionamento Técnico

1. **Captura:** O navegador captura o vídeo da webcam e envia frames comprimidos via WebSocket.
2. **Processamento:** O backend Python recebe o frame e utiliza o MediaPipe para extrair as coordenadas dos pontos de cada mão.
3. **Classificação:** Esses pontos são enviados para um modelo classificador treinado (Scikit-learn).
4. **Resposta:** O servidor devolve para o navegador a imagem processada (com os desenhos, se ativado) e os dados do gesto detectado.
5. **Interface:** O frontend atualiza o DOM e o Canvas sem necessidade de recarregar a página.

---

Desenvolvido durante a NLW 22 Operator da Rocketseat.
Operado por mim.
