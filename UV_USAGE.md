# Guia de Uso do UV

Este projeto utiliza [uv](https://github.com/astral-sh/uv) como gerenciador de pacotes e ambiente Python.

## Instalação do UV

```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Ou via pip
pip install uv

# Ou via homebrew (macOS)
brew install uv
```

## Comandos Básicos

### Criar e ativar ambiente virtual

```bash
# Criar ambiente virtual (uv cria automaticamente em .venv)
uv venv

# Ativar ambiente (Linux/macOS)
source .venv/bin/activate

# Ativar ambiente (Windows)
.venv\Scripts\activate
```

### Instalar dependências

```bash
# Instalar todas as dependências do projeto
uv pip install -e .

# Instalar com dependências de desenvolvimento
uv pip install -e ".[dev]"

# Ou usar o comando sync do uv (recomendado)
uv sync

# Com dependências de desenvolvimento
uv sync --dev
```

### Adicionar novas dependências

```bash
# Adicionar dependência de produção
uv add nome-do-pacote

# Adicionar dependência de desenvolvimento
uv add --dev nome-do-pacote

# O uv atualiza automaticamente o pyproject.toml
```

### Remover dependências

```bash
# Remover dependência
uv remove nome-do-pacote
```

### Executar comandos no ambiente

```bash
# Executar script Python no ambiente gerenciado pelo uv
uv run python main.py

# Executar comando específico
uv run pytest

# Executar com variáveis de ambiente
uv run --env-file .env python main.py
```

### Atualizar dependências

```bash
# Atualizar todas as dependências
uv pip install --upgrade -e ".[dev]"

# Ou usar sync para garantir que está sincronizado
uv sync --upgrade
```

### Verificar dependências

```bash
# Listar pacotes instalados
uv pip list

# Verificar dependências desatualizadas
uv pip list --outdated
```

## Workflow Recomendado

1. **Primeira vez:**
   ```bash
   uv venv
   uv sync --dev
   ```

2. **Desenvolvimento diário:**
   ```bash
   # Ativar ambiente
   source .venv/bin/activate
   
   # Executar aplicação
   uv run python main.py
   ```

3. **Adicionar nova dependência:**
   ```bash
   uv add nome-do-pacote
   # O pyproject.toml é atualizado automaticamente
   ```

## Vantagens do UV

- ⚡ **Extremamente rápido** - até 10-100x mais rápido que pip
- 🔒 **Reproduzível** - gera lock files automaticamente
- 🎯 **Simples** - comandos intuitivos e similares ao pip
- 🔄 **Compatível** - funciona com pyproject.toml padrão PEP 621
- 🛡️ **Seguro** - verificação de integridade de pacotes

## Migração de pip para uv

Se você estava usando pip antes:

```bash
# Remover ambiente antigo (opcional)
rm -rf venv .venv

# Criar novo ambiente com uv
uv venv

# Instalar dependências
uv sync --dev
```

## Comandos Avançados

```bash
# Criar lock file explicitamente
uv lock

# Verificar se lock está atualizado
uv lock --check

# Instalar de lock file específico
uv sync --lock-file uv.lock

# Limpar cache do uv
uv cache clean
```
