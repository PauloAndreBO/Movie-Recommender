# Movie Recommender

API REST de recomendação personalizada de filmes.

## Problema e objetivo
Ajudar o usuário a encontrar filmes relevantes entre muitas opções,
com base no conteúdo dos filmes e nas preferências dele.

## Funcionalidades
- [x] Catálogo com busca, filtros e paginação
- [x] Cadastro, login (JWT) e perfil
- [x] Gêneros favoritos, avaliações e histórico
- [x] Recomendações por conteúdo e personalizadas, com explicação
- [x] Modelo em cache e avaliação offline das recomendações
- [x] Testes automáticos no GitHub Actions
- [ ] Sistema híbrido e IA generativa
- [ ] Interface web

## Tecnologias
Python, FastAPI, SQLite, SQLAlchemy, Pydantic, Pandas, Scikit-learn,
PyJWT, pwdlib, Pytest e GitHub Actions.

## Arquitetura
Monólito modular em camadas.

- `app/api`: rotas e autenticação das requisições
- `app/core`: configuração, banco e segurança
- `app/models` e `app/schemas`: tabelas e formatos de dados
- `app/repositories`: consultas
- `app/services`: regras de negócio e importação
- `app/recommendation`: motor de recomendação e avaliação
- `scripts`: tarefas de linha de comando
- `tests`: testes automatizados
- `docs`: exemplos de uso

## Como executar (Windows)
Requer Python 3.11 ou superior.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Copie a chave gerada para `SECRET_KEY` no `.env`. Depois:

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
| `DATABASE_URL` | Endereço do banco |
| `SECRET_KEY` | Chave do JWT, com 32 caracteres ou mais |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Validade do token |

## Endpoints
Rotas com 🔒 exigem token. A raiz `/` redireciona para `/docs`.

| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | Estado da API |
| GET | `/movies` | Lista, busca e filtros |
| GET | `/movies/{id}` | Detalhes do filme |
| GET | `/movies/{id}/similar` | Filmes parecidos |
| GET | `/genres` | Gêneros |
| POST | `/auth/register` | Cadastro |
| POST | `/auth/login` | Login |
| GET, PATCH, DELETE | `/users/me` 🔒 | Perfil |
| GET, PUT | `/users/me/genres` 🔒 | Gêneros favoritos |
| GET | `/users/me/ratings` 🔒 | Histórico |
| PUT, DELETE | `/users/me/ratings/{movie_id}` 🔒 | Avaliação |
| GET | `/users/me/recommendations` 🔒 | Recomendações |

Mais exemplos em [docs/exemplos.md](docs/exemplos.md).
Documentação interativa: http://127.0.0.1:8000/docs

## Como as recomendações funcionam
Cada filme vira um vetor TF-IDF com gênero, década e tags. O perfil do usuário
combina os filmes que ele avaliou bem (peso pela nota) e os gêneros favoritos.
Os filmes mais próximos do perfil, pela similaridade do cosseno, são
recomendados, com uma explicação. O modelo fica em cache e é refeito quando o
catálogo muda.

## Avaliação do modelo
Compara o modelo com um baseline de popularidade, usando as avaliações reais
do MovieLens. As avaliações mais antigas de cada usuário (80%) formam o perfil.
Nas mais recentes, o filme é relevante quando a nota é 4 ou mais.

```powershell
python -m scripts.evaluate
```

Métricas: precisão, revocação, taxa de acerto e cobertura do catálogo (top-10).
Os resultados serão registrados aqui.

## Testes
```powershell
python -m pytest -v
```
Os testes também rodam no GitHub Actions a cada push.

## Roadmap
Sistema híbrido, IA generativa e interface web.

## Créditos
Dados do [MovieLens](https://grouplens.org/datasets/movielens/), do GroupLens,
não distribuídos neste repositório.

F. Maxwell Harper e Joseph A. Konstan. 2015. The MovieLens Datasets:
History and Context. ACM TiiS 5, 4, Article 19.