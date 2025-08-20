# Guia de Instalação - Software de Views TikTok/Kwai

## Pré-requisitos do Sistema

### Sistema Operacional
- Ubuntu 20.04+ (recomendado)
- Windows 10+ (com WSL2)
- macOS 10.15+

### Software Necessário
- Python 3.11 ou superior
- Git
- Navegador Chromium (instalado automaticamente pelo Playwright)

## Instalação Passo a Passo

### 1. Preparação do Ambiente

#### Ubuntu/Debian
```bash
# Atualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar dependências
sudo apt install -y python3.11 python3.11-venv python3-pip git curl

# Instalar dependências do Playwright
sudo apt install -y libnss3-dev libatk-bridge2.0-dev libdrm-dev libxcomposite-dev libxdamage-dev libxrandr-dev libgbm-dev libxss-dev libasound2-dev
```

#### CentOS/RHEL
```bash
# Instalar dependências
sudo yum install -y python3.11 python3-pip git curl

# Para Playwright
sudo yum install -y nss atk at-spi2-atk libdrm libxcomposite libxdamage libxrandr libgbm libxss alsa-lib
```

### 2. Download do Projeto

```bash
# Clone o repositório (substitua pela URL real)
git clone https://github.com/seu-usuario/tiktok-views-software.git
cd tiktok-views-software

# Ou copie os arquivos manualmente se não estiver em um repositório
```

### 3. Configuração do Ambiente Virtual

```bash
# Criar ambiente virtual
python3.11 -m venv venv

# Ativar ambiente virtual
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

### 4. Instalação de Dependências

```bash
# Instalar dependências Python
pip install -r requirements.txt

# Instalar navegadores do Playwright
playwright install chromium

# Instalar dependências do sistema para Playwright (se necessário)
playwright install-deps
```

### 5. Configuração do Banco de Dados

O banco de dados SQLite será criado automaticamente na primeira execução. Para inicializar manualmente:

```bash
python -c "
from src.main import app
from src.models.user import db
with app.app_context():
    db.create_all()
    print('Banco de dados inicializado com sucesso!')
"
```

### 6. Teste da Instalação

```bash
# Executar o servidor de desenvolvimento
python src/main.py
```

Acesse `http://localhost:5000` no navegador. Você deve ver a interface do software.

## Configuração de Produção

### 1. Usando Gunicorn (Recomendado)

```bash
# Instalar Gunicorn
pip install gunicorn

# Executar com Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

### 2. Configuração com Nginx (Opcional)

Arquivo `/etc/nginx/sites-available/tiktok-views`:

```nginx
server {
    listen 80;
    server_name seu-dominio.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Ativar o site:
```bash
sudo ln -s /etc/nginx/sites-available/tiktok-views /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 3. Serviço Systemd

Arquivo `/etc/systemd/system/tiktok-views.service`:

```ini
[Unit]
Description=TikTok Views Software
After=network.target

[Service]
User=ubuntu
Group=ubuntu
WorkingDirectory=/home/ubuntu/tiktok-views-software
Environment=PATH=/home/ubuntu/tiktok-views-software/venv/bin
ExecStart=/home/ubuntu/tiktok-views-software/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 src.main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Ativar o serviço:
```bash
sudo systemctl daemon-reload
sudo systemctl enable tiktok-views
sudo systemctl start tiktok-views
```

## Configuração de Proxies

### 1. Proxies Gratuitos (Não Recomendado)

Para testes básicos, você pode usar proxies públicos:

```python
# Exemplo de proxies gratuitos (baixa qualidade)
proxies = [
    {"ip": "8.8.8.8", "port": 3128, "type": "http"},
    {"ip": "1.1.1.1", "port": 8080, "type": "http"}
]
```

### 2. Proxies Pagos (Recomendado)

Para uso profissional, recomenda-se usar serviços como:

- **Bright Data** (ex-Luminati)
- **Oxylabs**
- **Smartproxy**
- **ProxyMesh**

Exemplo de configuração:
```python
proxy_config = {
    "ip": "rotating-residential.brightdata.com",
    "port": 22225,
    "username": "seu-usuario",
    "password": "sua-senha",
    "type": "http"
}
```

## Otimização de Performance

### 1. Configurações do Sistema

```bash
# Aumentar limites de arquivos abertos
echo "* soft nofile 65536" >> /etc/security/limits.conf
echo "* hard nofile 65536" >> /etc/security/limits.conf

# Otimizar TCP
echo "net.core.somaxconn = 65536" >> /etc/sysctl.conf
echo "net.ipv4.tcp_max_syn_backlog = 65536" >> /etc/sysctl.conf
sysctl -p
```

### 2. Configurações do Playwright

No arquivo `src/automation/browser_manager.py`, ajuste:

```python
# Para melhor performance
browser_args = {
    'headless': True,
    'args': [
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-gpu',
        '--disable-features=TranslateUI',
        '--disable-ipc-flooding-protection',
        '--memory-pressure-off'
    ]
}
```

## Monitoramento

### 1. Logs

Os logs são salvos automaticamente. Para monitoramento em tempo real:

```bash
# Monitorar logs da aplicação
tail -f logs/app.log

# Monitorar logs do sistema
journalctl -u tiktok-views -f
```

### 2. Métricas de Sistema

```bash
# Monitorar uso de CPU e memória
htop

# Monitorar conexões de rede
netstat -an | grep :5000

# Monitorar processos do Chromium
ps aux | grep chromium
```

## Troubleshooting

### Problemas Comuns

#### 1. Erro "Permission denied" ao executar Chromium

```bash
# Solução: Ajustar permissões
chmod +x venv/lib/python3.11/site-packages/playwright/driver/chromium-*/chrome-linux/chrome
```

#### 2. Erro de memória insuficiente

```bash
# Aumentar swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

#### 3. Erro de conexão com proxy

- Verifique credenciais
- Teste conectividade: `curl --proxy http://user:pass@proxy:port http://httpbin.org/ip`
- Verifique firewall

#### 4. Taxa de detecção alta

- Use proxies residenciais
- Reduza frequência de requisições
- Varie user-agents e viewports
- Implemente delays aleatórios maiores

### Logs de Debug

Para habilitar logs detalhados:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Backup e Restauração

### Backup do Banco de Dados

```bash
# Backup
cp src/database/app.db backup/app_$(date +%Y%m%d_%H%M%S).db

# Restauração
cp backup/app_20240820_120000.db src/database/app.db
```

### Backup Completo

```bash
# Criar backup completo
tar -czf tiktok_views_backup_$(date +%Y%m%d).tar.gz \
    --exclude=venv \
    --exclude=__pycache__ \
    --exclude=*.pyc \
    tiktok-views-software/
```

## Atualizações

### Atualizar Dependências

```bash
# Ativar ambiente virtual
source venv/bin/activate

# Atualizar pip
pip install --upgrade pip

# Atualizar dependências
pip install --upgrade -r requirements.txt

# Atualizar Playwright
playwright install chromium
```

### Migração de Banco de Dados

Para futuras versões com mudanças no schema:

```bash
# Backup antes da migração
cp src/database/app.db src/database/app_backup.db

# Executar migração (se disponível)
python migrate.py
```

## Suporte

Para problemas de instalação:

1. Verifique os logs de erro
2. Consulte a seção de troubleshooting
3. Abra uma issue no repositório
4. Inclua informações do sistema e logs relevantes

---

**Última atualização**: Agosto 2025

