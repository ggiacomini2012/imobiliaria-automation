# Plano de Migração da Estrutura de Pastas

Este documento descreve o plano passo-a-passo para reorganizar a estrutura do projeto `imobiliaria-automation`.

## 🎯 Objetivo
Transformar a estrutura atual desorganizada em uma arquitetura modular, limpa e profissional, facilitando a manutenção e o entendimento do código.

## 📂 Nova Estrutura Proposta

```text
imobiliaria-automation/
├── app.py                      # Ponto de entrada Web
├── run_server.py               # Script de execução
├── requirements.txt            # Dependências
├── README.md                   # Documentação
│
├── automation/                 # Lógica de automação e envio
│   ├── __init__.py
│   ├── bulk_sender.py          # (Ex-codigo-final)
│   ├── bulk_sender_mac.py      # (Ex-codigo-final)
│   ├── focus_whatsapp.py       # (Ex-raiz)
│   ├── send_image_gui.py       # (Ex-raiz)
│   ├── send_image_mac.py       # (Ex-raiz)
│   └── messages.py             # (Ex-codigo-final)
│
├── data/                       # Dados, contatos e logs
│   ├── __init__.py
│   ├── contacts.py             # (Ex-codigo-final)
│   ├── contacts_template.py    # (Ex-codigo-final)
│   └── log.json                # (Ex-raiz - moveremos o arquivo ou apenas a referência?)
│
├── utils/                      # Utilitários compartilhados
│   ├── __init__.py
│   ├── macos_clipboard.py      # (Ex-macos_image_utils.py)
│   └── message_func.py         # (Ex-codigo-final)
│
├── tests/                      # Testes automatizados
│   └── test_macos_utils.py     # (Ex-test_macos_image_utils.py)
│
├── web/                        # Frontend (Flask)
│   ├── static/
│   └── templates/
│
└── scripts/                    # Scripts de sistema (Shell/Batch)
    └── start_server.command
```

## 📝 Passo a Passo da Migração

### Fase 1: Preparação e Backup
1.  [ ] Criar um backup completo da pasta atual (zip ou cópia).
2.  [ ] Garantir que o git está limpo (`git status`).

### Fase 2: Criação das Pastas
3.  [ ] Criar as novas pastas: `automation`, `data`, `utils`, `tests`, `web`, `scripts`.
4.  [ ] Criar arquivos `__init__.py` vazios em `automation`, `data` e `utils`.

### Fase 3: Movimentação de Arquivos (Sem renomear ainda)
5.  [ ] Mover arquivos de `codigo-final/` para suas novas pastas:
    *   `bulk_sender.py`, `bulk_sender_mac.py`, `messages.py` -> `automation/`
    *   `contacts.py`, `contacts_template.py`, `contacts_template2.py` -> `data/`
    *   `message_func.py` -> `utils/`
6.  [ ] Mover arquivos da raiz para suas novas pastas:
    *   `focus_whatsapp.py`, `send_image_gui.py`, `send_image_mac.py` -> `automation/`
    *   `macos_image_utils.py` -> `utils/`
    *   `test_macos_image_utils.py` -> `tests/`
    *   `start_server.command` -> `scripts/`
    *   `static/` e `templates/` -> `web/` (Cuidado: Flask precisa saber disso)

### Fase 4: Renomeação e Ajustes
7.  [ ] Renomear `utils/macos_image_utils.py` para `utils/macos_clipboard.py`.
8.  [ ] Renomear `tests/test_macos_image_utils.py` para `tests/test_macos_utils.py`.

### Fase 5: Atualização de Código (A parte crítica)
9.  [ ] **Atualizar `app.py`**:
    *   Ajustar caminhos de `template_folder` e `static_folder` na inicialização do Flask.
    *   Atualizar imports (ex: `from codigo_final import...` vira `from automation import...`).
    *   Atualizar caminhos de execução de subprocessos (ex: `bulk_send_script_path_win`).
10. [ ] **Atualizar `automation/bulk_sender.py` e `_mac.py`**:
    *   Corrigir imports de contatos (`from data.contacts import...`).
    *   Corrigir imports de utils (`from utils.message_func import...`).
    *   Corrigir imports de automação (`from automation.send_image_mac import...`).
11. [ ] **Atualizar `automation/send_image_mac.py`**:
    *   Corrigir import de `macos_clipboard`.
12. [ ] **Atualizar `tests/test_macos_utils.py`**:
    *   Corrigir imports para testar o novo caminho.

### Fase 6: Limpeza Final
13. [ ] Deletar a pasta vazia `codigo-final`.
14. [ ] Deletar a pasta `modules` (se decidirmos que não precisamos mais do envio legado).

### Fase 7: Testes
15. [ ] Rodar `tests/test_macos_utils.py` para validar utils.
16. [ ] Iniciar o servidor (`python app.py`) e verificar se o site abre.
17. [ ] Tentar um envio de teste.

## ⚠️ Riscos Conhecidos
*   **Caminhos Relativos:** Scripts que usam `os.path.dirname(__file__)` podem quebrar se não forem ajustados, pois a profundidade da pasta mudou.
*   **Flask Templates:** O Flask busca `templates` na raiz por padrão. Precisaremos configurar explicitamente `app = Flask(__name__, template_folder='web/templates', static_folder='web/static')`.
