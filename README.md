# Project Zomboid Server Manager

Backend e serviço web idealizado para manuseio e integração do Project Zomboid em um sistema WEB de gestão.

## Descrição

O **Project Zomboid Server Manager** é uma aplicação Python/FastAPI desenvolvida para gerenciar e controlar aspectos da execução de um servidor **Project Zomboid** através de requisições HTTP. Esta aplicação atua como um intermediário entre interfaces web e o servidor de jogo, permitindo automatizar e integrar interações dos jogadores com o servidor de forma direta e indireta.

## Propósito

Este projeto visa integrar o servidor Project Zomboid com uma plataforma de gerenciamento centralizada, habilitando:

* **Interações Diretas de Jogadores**: Eventos disparados por doações, requisições especiais e ações comunitárias
* **Painel Administrativo**: Interface para moderadores e administradores gerenciarem o servidor remotamente
* **Integração Comunitária**: Conexão entre Discord, plataformas de doação e outras ferramentas de comunicação com o servidor
* **Automação de Eventos**: Acionamento automático de eventos no servidor baseado em ações externas
* **Extensibilidade**: Arquitetura preparada para futuras funcionalidades e integrações

## Funcionalidades

* ✅ Envio de comandos para o servidor Project Zomboid via REST API
* ✅ Execução de comandos bash no servidor Linux
* ✅ Suporte a RCON (opcional)
* ✅ Integração com Discord via Webhook
* ✅ Monitoramento de logs do servidor
* ✅ Verificação de status do servidor
* ✅ Tratamento de erros robusto

## Requisitos

* Python 3.12+
* Sistema operacional Linux Ubuntu (para o servidor Zomboid)
* (Opcional) Servidor RCON configurado

## Instalação e Configuração

### 1. Clonar o repositório

```bash
git clone <seu-repositorio>
cd z-manager
```

### 2. Instalar dependências

```bash
pip install -e .
```

Ou para desenvolvimento:

```bash
pip install -e ".[dev]"
```

### 3. Configurar a aplicação

Copie o arquivo `.env.example` para `.env` e ajuste as configurações:

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas configurações:

```env
# Arquivo de controle do servidor Zomboid
ZOMBOID_CONTROL_FILE=/opt/pzserver/zomboid.control

# RCON (opcional)
RCON_HOST=localhost
RCON_PORT=27015
RCON_PASSWORD=sua_senha_rcon

# Discord Webhook (opcional)
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...
DISCORD_USERNAME=PZ Manager

# Logs (opcional)
LOG_FILE_PATH=/opt/pzserver/logs/server-console.txt
```

### 4. Executar

```bash
python main.py
```

Ou usando uvicorn diretamente:

```bash
uvicorn zmanager.app.presentation.api:app --host 0.0.0.0 --port 8080
```

## Uso da API

### Enviar Comando (JSON)

**POST** `/api/server/command`

```bash
curl -X POST http://localhost:8080/api/server/command \
  -H "Content-Type: application/json" \
  -d '{"command":"say Olá servidor!"}'
```

### Enviar Comando (Query Parameter)

**POST** `/api/server/command/text?command=say%20Olá%20servidor!`

```bash
curl -X POST "http://localhost:8080/api/server/command/text?command=say%20Olá%20servidor!"
```

### Obter Status do Servidor

**GET** `/api/server/status`

```bash
curl http://localhost:8080/api/server/status
```

### Enviar Mensagem

**POST** `/api/server/message?message=Olá%20jogadores!`

```bash
curl -X POST "http://localhost:8080/api/server/message?message=Olá%20jogadores!"
```

### Health Check

**GET** `/health`

```bash
curl http://localhost:8080/health
```

## Arquitetura

O projeto segue o padrão **Hexagonal Architecture** (Ports & Adapters):

```
zmanager/
├── app/
│   ├── domain/              # Camada de domínio (lógica de negócio)
│   │   ├── entities.py     # Entidades do domínio
│   │   └── ports/          # Portas (interfaces)
│   ├── application/        # Camada de aplicação (casos de uso)
│   │   └── services/       # Serviços de aplicação
│   ├── infrastructure/     # Camada de infraestrutura (adaptadores)
│   │   └── adapters/       # Implementações concretas
│   └── presentation/       # Camada de apresentação (REST API)
│       └── api.py          # Rotas FastAPI
├── config.py               # Configurações
└── __init__.py
```

Esta arquitetura garante:

* Independência de frameworks
* Testabilidade
* Flexibilidade para mudanças futuras
* Separação clara de responsabilidades

## Exemplos de Uso

### Exemplo 1: Anúncio no Servidor

```bash
curl -X POST "http://localhost:8080/api/server/command/text?command=say%20Doação%20recebida%20de%20João!"
```

### Exemplo 2: Evento de Doação

```bash
curl -X POST http://localhost:8080/api/server/command \
  -H "Content-Type: application/json" \
  -d '{"command":"startworldsoundevent zvoid_start"}'
```

### Exemplo 3: Integração com Webhook

Seu sistema de doações pode fazer um POST para a API automaticamente:

```javascript
fetch('http://seu-servidor:8080/api/server/command', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({command: `say Jogador ${doador} fez uma doação!`})
});
```

## Segurança

⚠️ **IMPORTANTE**:

* Esta aplicação não implementa autenticação ou autorização por padrão
* Implemente mecanismos de segurança apropriados antes de usar em produção
* Restrinja o acesso à rede ou implemente autenticação (JWT, OAuth2, etc.)
* Valide e sanitize todos os comandos recebidos
* Não exponha a API publicamente sem proteção adequada

## Roadmap

* [ ] Autenticação e Autorização (JWT)
* [ ] Log persistente de comandos
* [ ] Histórico de execuções
* [ ] Fila de comandos com prioridade
* [ ] Dashboard Web
* [ ] Suporte a múltiplos servidores Zomboid
* [ ] API de estatísticas de jogadores
* [ ] Integração com banco de dados

## Licença e Aviso de Não Responsabilidade

**ESTE SOFTWARE É FORNECIDO "NO ESTADO EM QUE SE ENCONTRA", SEM QUALQUER GARANTIA DE QUALQUER TIPO, EXPRESSA OU IMPLÍCITA, INCLUINDO, MAS NÃO LIMITADO A, GARANTIAS DE COMERCIALIZAÇÃO, ADEQUAÇÃO A UM PROPÓSITO ESPECÍFICO E NÃO VIOLAÇÃO.**

Os desenvolvedores não são responsáveis por:

* Perda de dados
* Interrupção de serviço
* Danos causados pelo uso desta aplicação
* Problemas de segurança resultantes de má configuração

Use por sua conta e risco. Realize testes completos antes de usar em produção.

## Contribuições

Contribuições são bem-vindas! Por favor:

1. Faça um Fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

## Suporte

Para reportar bugs ou solicitar features, abra uma issue no repositório do GitHub.

---

**Desenvolvido com ❤️ para a comunidade Project Zomboid**
