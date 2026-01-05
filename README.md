# Meta Offers Miner 🎯

Sistema de mineração e ranqueamento de ofertas low ticket escaladas no Meta Ads (Facebook/Instagram).

## 📋 Sobre o Projeto

O Meta Offers Miner é uma ferramenta que coleta, analisa e rankeia anúncios de ofertas low ticket no Meta Ads, identificando quais estão escalando com base em sinais indiretos como:

- **Longevidade**: dias em veiculação
- **Volume**: quantidade de anúncios ativos
- **Variações**: testes A/B de copies
- **Multiplataforma**: presença em FB e IG
- **Recorrência**: reaparição de criativos

## 🚀 Stack Tecnológica

- **Backend**: FastAPI
- **Banco de Dados**: PostgreSQL
- **Cache/Queue**: Redis + RQ
- **Worker**: Python + Schedule
- **Containerização**: Docker Compose

## 📦 Instalação

### 1. Clonar o repositório
```bash
git clone <seu-repo>
cd spy-ads
```

### 2. Instalar dependências
```bash
make install
```

### 3. Configurar ambiente
```bash
make setup
```

Edite o arquivo `.env` e adicione seu `META_ACCESS_TOKEN`.

### 4. Subir containers
```bash
make db-up
```

## ▶️ Como Usar

### Rodar a API
```bash
make run
```

Acesse: http://localhost:8000/docs

### Rodar o Worker
```bash
make worker
```

### Rodar o Scheduler
```bash
make scheduler
```

## 📊 Endpoints Principais

- `GET /offers` - Lista ofertas ranqueadas
- `GET /offers/{id}` - Detalhe de uma oferta
- `GET /pages` - Lista páginas anunciantes
- `GET /exports/offers/csv` - Exporta CSV
- `GET /exports/offers/json` - Exporta JSON

## 🗂️ Estrutura do Projeto
```
spy-ads/
├── app/               # Backend FastAPI
│   ├── api/          # Rotas
│   ├── services/     # Lógica de negócio
│   ├── db/           # Models e sessão
│   └── utils/        # Helpers
├── worker/           # Tasks e scheduler
├── tests/            # Testes
└── docker-compose.yml
```

## ⚙️ Configuração

Edite o arquivo `.env` com suas credenciais:
```env
META_ACCESS_TOKEN=seu_token_aqui
DATABASE_URL=postgresql://meta_user:meta_password@localhost:5432/meta_offers
REDIS_URL=redis://localhost:6379/0
```

## 🧪 Testes
```bash
make test
```

## 📝 Comandos Úteis
```bash
make help          # Ver todos os comandos
make db-reset      # Resetar banco
make clean         # Limpar cache
```

## 📄 Licença

Projeto privado - Todos os direitos reservados.

## 👨‍💻 Autor

Álefe Lins - 2026