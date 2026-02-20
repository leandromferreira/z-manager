#!/usr/bin/env bash
set -euo pipefail

# Script de reinício do servidor Project Zomboid.
# Este script pode ser chamado diretamente ou via API Python.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Configurações (podem ser sobrescritas por variáveis de ambiente)
ZOMBOID_CONTROL_FILE="${ZOMBOID_CONTROL_FILE:-/opt/pzserver/zomboid.control}"
PZ_SERVER_DIR="${PZ_SERVER_DIR:-/opt/pzserver}"

# Função para enviar comando ao servidor
send_command() {
    local command="$1"
    echo "$command" >> "$ZOMBOID_CONTROL_FILE"
    echo "Comando enviado: $command"
}

# Função para reiniciar o servidor
restart_server() {
    local reason="${1:-Reinício manual}"
    
    echo "Iniciando reinício do servidor..."
    echo "Motivo: $reason"
    
    # Envia aviso aos jogadores (se servidor estiver rodando)
    send_command 'say "Servidor será reiniciado em breve. Salve seu progresso!"'
    sleep 5
    
    # Envia comando de quit/save
    send_command "quit"
    
    echo "Aguardando servidor encerrar..."
    sleep 10
    
    # Aqui você pode adicionar lógica para iniciar o servidor novamente
    # Por exemplo, se usar systemd: systemctl restart pzserver
    # Ou executar o script de inicialização do servidor
    
    echo "Reinício concluído. Verifique se o servidor foi reiniciado corretamente."
}

# Executa função se chamado diretamente
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    restart_server "${@:-}"
fi

