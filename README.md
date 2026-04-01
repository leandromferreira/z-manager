# PZ Manager

API REST em Python para gerenciamento de servidores **Project Zomboid** multiplayer. Reescrita do projeto [rbm4/pzmanager](https://github.com/rbm4/pzmanager/tree/main) em Python com FastAPI.

---

## Funcionalidades

### Gerenciamento do Servidor
- **Executar comandos** via RCON ou arquivo de controle (`zomboid.control`)
- **Reinício manual** imediato ou com sequência de avisos (10min → 5min → 1min → 15s)
- **Reinício agendado** diariamente em horário configurável via APScheduler
- **Wipe do servidor** protegido por senha, encerra o processo para reset manual
- **Status do servidor** — verifica se o processo está rodando, PID e uptime

### Rastreamento de Kills de Zumbis
- **Ingere dados via JSON ou JSONL** enviados pelo servidor PZ
- **Reconstrói Steam ID** a partir dos componentes `steamIdHigh` / `steamIdLow`
- **Atualiza personagens** com kills, horas de sobrevivência, localização, saúde, infecção e 32 habilidades
- **Concede moedas** automaticamente por kill (padrão: 6 moedas/kill)
- **Cria usuário automaticamente** se o Steam ID não existir no banco

### Leaderboards
- **Top por kills** — ranking dos personagens com mais zumbis eliminados
- **Top por horas** — ranking dos personagens com mais tempo de sobrevivência
- Filtrável por **temporada**

### Gerenciamento de Logs
- **Listar arquivos** disponíveis no diretório de logs do servidor
- **Visualizar conteúdo** completo de um arquivo de log
- **Tail** — últimas N linhas de um arquivo (padrão: 50)
- **Download** — baixar arquivo de log como attachment
- **Merge** — concatenar múltiplos arquivos em uma única resposta
- Proteção contra **path traversal** — acesso restrito ao diretório configurado

### Limpeza de Mapa
- **Listar chunks** — inventaria todos os arquivos `.bin` no diretório de mapa
- **Limpar chunks não utilizados** — remove arquivos fora de raio de proteção
- **Modo dry-run** (padrão) — simula sem deletar; confirmação explícita necessária
- **Coordenadas protegidas** — lista de chunks a preservar (ex.: safehouses, carros)

### Temporadas
- **Nova temporada** — desativa a temporada atual e cria uma nova
- **Encerrar temporada** — marca a temporada ativa como finalizada
- **Listar todas** as temporadas com datas e status

### Administração de Jogadores
- **Listar jogadores** com Steam ID, nome, role e status de ban
- **Banir jogador** com motivo opcional
- **Remover ban** de um jogador

### Notificações Discord
- Webhook com suporte a **embeds coloridos** por prioridade
- Notificações automáticas: avisos de reinício, boot/shutdown, erros no log
- Cores: azul (info), verde (success), laranja (warning), vermelho (error)

### Monitor em Tempo Real
- **Tail de log** assíncrono — detecta novas linhas enquanto o servidor roda
- Notifica no Discord quando o servidor inicia ou para
- Alerta quando `ERROR` ou `CRITICAL` aparece no log

---

## Estrutura do Projeto

```
z-manager/
├── main.py                          # Ponto de entrada
├── pyproject.toml                   # Dependências (uv/pip)
├── .env.example                     # Variáveis de ambiente de exemplo
└── zmanager/
    ├── config.py                    # Leitura de variáveis de ambiente
    ├── database.py                  # Engine e sessão SQLAlchemy
    └── app/
        ├── domain/
        │   ├── entities.py          # Dataclasses de domínio
        │   └── ports/               # Protocolos (interfaces)
        │       ├── notifier.py
        │       ├── restart.py
        │       └── server_commands.py
        ├── infrastructure/
        │   ├── adapters/
        │   │   ├── rcon_adapter.py
        │   │   ├── bash_adapter.py
        │   │   ├── discord_webhook_adapter.py
        │   │   └── log_tail_adapter.py
        │   └── database/
        │       ├── models.py        # Modelos SQLAlchemy
        │       └── repositories.py  # Acesso ao banco
        ├── application/
        │   └── services/
        │       ├── server_service.py
        │       ├── restart_service.py
        │       ├── zombie_kills_service.py
        │       ├── log_service.py
        │       ├── map_cleaner_service.py
        │       ├── season_service.py
        │       ├── player_service.py
        │       └── monitor_service.py
        └── presentation/
            ├── api.py               # App FastAPI + lifespan
            └── routers/
                ├── server.py        # /api/server/*
                ├── zombie_kills.py  # /api/zombie-kills/*
                ├── logs.py          # /api/logs/*
                ├── map_cleaner.py   # /api/map-cleaner/*
                └── admin.py         # /api/admin/*
```

---

## Instalação

```bash
# Com uv (recomendado)
uv sync

# Ou com pip
pip install -e .
```

> Após alterar o `pyproject.toml`, rode `uv sync` para atualizar o ambiente.

---

## Configuração

```bash
cp .env.example .env
# edite .env com suas configurações
```

| Variável | Padrão | Descrição |
|---|---|---|
| `RCON_PASSWORD` | _(vazio)_ | Senha RCON do PZ. Se vazio, usa arquivo de controle |
| `RCON_HOST` | `localhost` | IP do servidor PZ |
| `RCON_PORT` | `27015` | Porta RCON |
| `WIPE_PASSWORD` | _(vazio)_ | Senha obrigatória para operações de wipe |
| `DISCORD_WEBHOOK_URL` | _(vazio)_ | URL do webhook Discord |
| `SCHEDULED_RESTART_ENABLED` | `true` | Ativar reinício diário automático |
| `SCHEDULED_RESTART_HOUR` | `6` | Hora do reinício (0–23) |
| `SCHEDULED_RESTART_TIMEZONE` | `America/Sao_Paulo` | Fuso horário do agendamento |
| `SERVER_LOG_DIR` | `/opt/pzserver/Zomboid/Logs` | Diretório de logs do servidor |
| `MAP_DIR` | `/opt/pzserver/Zomboid/Saves/Multiplayer` | Diretório de saves |
| `DATABASE_URL` | `sqlite:///zomboid.db` | URL do banco de dados |
| `ZOMBIE_KILL_COINS` | `6` | Moedas concedidas por kill de zumbi |

---

## Uso

```bash
python main.py
# ou
z-manager
```

API disponível em `http://0.0.0.0:8080`  
Swagger UI: `http://0.0.0.0:8080/docs`

---

## Endpoints

### Servidor — `/api/server`
| Método | Endpoint | Descrição |
|---|---|---|
| `GET` | `/status` | Status do processo do servidor |
| `POST` | `/command` | Executar comando (JSON: `{"command": "..."}`) |
| `POST` | `/command/text` | Executar comando (query param `?command=...`) |
| `POST` | `/restart` | Reiniciar (`graceful: true` para avisos progressivos) |
| `POST` | `/wipe` | Encerrar servidor para wipe (campo `password` obrigatório) |
| `POST` | `/new-season` | Criar nova temporada |

### Kills de Zumbis — `/api/zombie-kills`
| Método | Endpoint | Descrição |
|---|---|---|
| `POST` | `/consume` | Ingerir lista de snapshots (array JSON) |
| `POST` | `/consume/jsonl` | Ingerir dados em formato JSONL |
| `GET` | `/leaderboard/kills` | Ranking por kills (`?season_id=&limit=10`) |
| `GET` | `/leaderboard/hours` | Ranking por horas de sobrevivência |

### Logs — `/api/logs`
| Método | Endpoint | Descrição |
|---|---|---|
| `GET` | `/list` | Listar arquivos de log disponíveis |
| `GET` | `/view/{filename}` | Ver conteúdo completo |
| `GET` | `/tail/{filename}` | Últimas N linhas (`?lines=50`) |
| `POST` | `/merge` | Mesclar múltiplos logs |
| `GET` | `/download/{filename}` | Download do arquivo |

### Limpeza de Mapa — `/api/map-cleaner`
| Método | Endpoint | Descrição |
|---|---|---|
| `GET` | `/list` | Listar arquivos de chunk |
| `POST` | `/clean` | Limpar chunks (`dry_run: true` por padrão) |

### Administração — `/api/admin`
| Método | Endpoint | Descrição |
|---|---|---|
| `GET` | `/players` | Listar jogadores |
| `POST` | `/players/ban` | Banir jogador (`steam_id`, `reason`) |
| `POST` | `/players/unban` | Remover ban |
| `GET` | `/seasons` | Listar temporadas |
| `GET` | `/seasons/current` | Temporada ativa |
| `POST` | `/seasons/end` | Encerrar temporada ativa |
| `POST` | `/system/restart` | Reiniciar aplicação via systemd |

---

## Formato de Dados para Kills

Cada entrada enviada ao endpoint `/consume` ou `/consume/jsonl`:

```json
{
  "steamIdHigh": 1,
  "steamIdLow": 234567890,
  "username": "Player1",
  "characterName": "John",
  "zombieKills": 42,
  "survivalHours": 10.5,
  "x": 13200.0,
  "y": 8700.0,
  "z": 0.0,
  "health": 0.85,
  "isInfected": false,
  "skills": {
    "Aiming": {"level": 3, "xp": 450.0},
    "Carpentry": {"level": 1, "xp": 120.0}
  }
}
```

Steam ID reconstruído como: `(steamIdHigh × 4.294.967.296) + steamIdLow`

---

## Banco de Dados

SQLite por padrão (`zomboid.db`), criado automaticamente na inicialização.

| Tabela | Descrição |
|---|---|
| `seasons` | Temporadas de jogo |
| `users` | Jogadores identificados por Steam ID |
| `characters` | Personagens por temporada |
| `character_skills` | Habilidades de cada personagem |
| `player_stats` | Moedas e kills totais por jogador |
| `soft_wipes` | Histórico de soft wipes |
