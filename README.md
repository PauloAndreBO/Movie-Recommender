# Movie Recommender

API REST de recomendação personalizada de filmes.

## Problema e objetivo
Ajudar o usuário a encontrar filmes relevantes entre muitas opções,
com base no conteúdo dos filmes e nas preferências dele.

## Funcionalidades
- [x] Verificação de saúde da API e do banco
- [x] Catálogo com busca, filtros e paginação
- [ ] Usuários, preferências e avaliações
- [ ] Recomendações (conteúdo, personalizadas e híbridas)
- [ ] Explicações com IA generativa
- [ ] Interface web

## Tecnologias
Python, FastAPI, SQLite, SQLAlchemy, Pydantic, Pandas e Pytest.

## Arquitetura
Monólito modular em camadas.

- `app/api`: rotas HTTP
- `app/core`: configuração e banco de dados
- `app/models`: tabelas
- `app/schemas`: formatos de resposta
- `app/repositories`: consultas
- `app/services`: regras e importação
- `scripts`: tarefas de linha de comando
- `tests`: testes automatizados

## Como executar (Windows)
Requer Python 3.11 ou superior.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Baixe e importe o catálogo:

```powershell
New-Item -ItemType Directory -Force data
Invoke-WebRequest https://files.grouplens.org/datasets/movielens/ml-latest-small.zip -OutFile data/ml.zip
Expand-Archive data/ml.zip -DestinationPath data -Force
python -m scripts.import_movies
python -m uvicorn app.main:app --reload
```

## Variáveis de ambiente
| Variável | Descrição |
|---|---|
| `APP_NAME` | Nome da aplicação |
| `APP_VERSION` | Versão da API |
| `DATABASE_URL` | Endereço do banco de dados |

## Endpoints
| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | Estado da API e do banco |
| GET | `/movies` | Lista com `search`, `genre`, `year`, `page`, `size` |
| GET | `/movies/{movie_id}` | Detalhes de um filme |
| GET | `/genres` | Lista de gêneros |

Exemplo: `/movies?search=matrix&genre=Sci-Fi`

Documentação interativa: http://127.0.0.1:8000/docs

## Testes
```powershell
python -m pytest -v
```

## Roadmap
Fundação, catálogo, usuários, Machine Learning, qualidade, IA e finalização.

## Créditos
Dados do [MovieLens](https://grouplens.org/datasets/movielens/), do GroupLens.
O dataset não é distribuído neste repositório.

F. Maxwell Harper e Joseph A. Konstan. 2015. The MovieLens Datasets:
History and Context. ACM TiiS 5, 4, Article 19.