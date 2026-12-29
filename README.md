# Movie Recommender

![Testes](https://github.com/PauloAndreBO/movie-recommender/actions/workflows/tests.yml/badge.svg)

API REST de recomendação personalizada de filmes, feita com FastAPI. Combina
recomendação por conteúdo, filtragem colaborativa e um sistema híbrido, avaliados
com dados reais do MovieLens, e tem recursos opcionais de IA generativa.

## Problema e objetivos
Com milhares de filmes disponíveis, encontrar o próximo filme é difícil. O projeto
recomenda filmes a partir do conteúdo deles e do comportamento de outros usuários,
explica cada recomendação e mede a qualidade do resultado, em vez de só afirmar que
funciona.

## Funcionalidades
- Catálogo com busca, filtros por gênero e ano, e paginação
- Cadastro, login (JWT) e perfil
- Gêneros favoritos, avaliações e histórico
- Filmes parecidos e recomendações personalizadas, com explicação
- Sistema híbrido (conteúdo + colaborativo) com modelo em cache
- Avaliação offline com métricas e comparação com um baseline de popularidade
- Busca em linguagem natural e explicações reescritas por IA (opcional)
- Testes automáticos e verificação de estilo no GitHub Actions
- Interface web em `/app` com busca de filmes e login
- Interface web em `/app` com cadastro, login, busca, avaliações e recomendações
- Interface web em `/app` com cadastro, login, busca (também por IA), avaliações e recomendações
- Pôsteres dos filmes pela API do TMDB (opcional)



## Tecnologias
Python, FastAPI, SQLite, SQLAlchemy 2, Pydantic, Pandas, Scikit-learn, PyJWT,
pwdlib (Argon2), HTTPX, Pytest, Ruff e GitHub Actions.

## Arquitetura
Monólito modular em camadas:

```
Rotas (HTTP) → Serviços (regras) → Repositórios (consultas) → SQLite
                     ↓
        Motores de recomendação e camada de provedores de IA
```

```
movie-recommender/
├── .github/workflows/tests.yml    # CI: ruff + pytest
├── app/
│   ├── api/                       # rotas HTTP e autenticação das requisições
│   ├── core/                      # configuração, banco, segurança, limites de uso
│   ├── llm/                       # provedores de IA (interface e cliente Gemini)
│   ├── models/                    # tabelas do banco
│   ├── recommendation/            # conteúdo, colaborativo, híbrido e avaliação
│   ├── repositories/              # consultas ao banco
│   ├── schemas/                   # formatos de entrada e saída
│   ├── services/                  # regras de negócio e importações
│   ├── static/                    # interface web (HTML, CSS e JavaScript)
│   └── main.py
├── docs/exemplos.md               # exemplos de uso da API
├── scripts/                       # importação, avaliação e diagnóstico
├── tests/                         # testes automatizados
├── .env.example
├── pyproject.toml                 # configuração do Ruff
└── requirements.txt / requirements-dev.txt
```

## Como as recomendações funcionam
- **Conteúdo:** cada filme vira um vetor TF-IDF com gênero, década e tags. O perfil
  do usuário combina os filmes que ele avaliou bem (peso pela nota) e os gêneros
  favoritos. Os filmes mais próximos, pela similaridade do cosseno, são recomendados.
- **Colaborativo:** cada filme vira um vetor com as notas das pessoas (centradas na
  média de cada uma). Filmes com vetores parecidos agradam aos mesmos usuários.
- **Híbrido:** mistura os dois rankings (20% conteúdo, 80% colaborativo). Se um dos
  métodos não tem resposta, o outro decide.
- **Explicações:** cada recomendação traz o motivo, por exemplo "Parecido com X, que
  você avaliou com 5". Com `explain=true`, a IA pode reescrever o texto.

Os modelos ficam em cache e são refeitos quando o catálogo ou as avaliações mudam.

## Avaliação do modelo
Avaliação offline com divisão temporal por usuário: as 80% avaliações mais antigas
formam o perfil e, nas 20% mais recentes, o filme é relevante quando a nota é 4 ou
mais. O modelo colaborativo é treinado só com os dados de treino. 590 usuários,
top-10.

```powershell
python -m scripts.evaluate     # compara os quatro métodos
python -m scripts.tune_alpha   # testa pesos para o híbrido
```

**Primeira execução, com o híbrido em 50/50:**

| Método | Precisão | Revocação | Acerto | Cobertura |
|---|---|---|---|---|
| conteúdo | 0,006 | 0,008 | 0,056 | 0,150 |
| colaborativo | 0,047 | 0,046 | 0,308 | 0,087 |
| híbrido (0,5) | 0,021 | 0,021 | 0,175 | 0,146 |
| popularidade | 0,058 | 0,049 | 0,320 | 0,010 |

**Peso do conteúdo no híbrido (alpha):**

| Alpha | Precisão | Revocação | Acerto | Cobertura |
|---|---|---|---|---|
| 0,0 | 0,047 | 0,046 | 0,308 | 0,087 |
| 0,1 | 0,047 | 0,046 | 0,312 | 0,087 |
| 0,2 | 0,046 | 0,045 | 0,307 | 0,090 |
| 0,3 | 0,044 | 0,042 | 0,302 | 0,094 |
| 0,5 | 0,021 | 0,021 | 0,175 | 0,146 |

**Conclusões:**
- O baseline de popularidade tem a melhor precisão, mas recomenda só 1% do catálogo e
  igual para todos. O colaborativo chega perto, com cobertura quase 9 vezes maior e
  recomendações personalizadas.
- O conteúdo, que usa só gênero, década e tags, é fraco para prever notas futuras.
  O 50/50 inicial piorava o híbrido por causa disso.
- Adotei **alpha = 0,2**, o maior peso do conteúdo que ainda empata com o melhor
  resultado. O ajuste usou os mesmos dados da avaliação, então os números do híbrido
  são levemente otimistas, e diferenças pequenas podem ser ruído.

## Recursos de IA (opcionais)
Exigem `GEMINI_API_KEY` no `.env`. Sem a chave, a API funciona normalmente e estes
recursos respondem `503`.

- **Busca em linguagem natural** (`POST /recommendations/search`): o modelo só
  interpreta o pedido e o transforma em filtros. Os filmes vêm do nosso motor, a
  partir do catálogo, então a IA não inventa filmes.
- **Explicações personalizadas** (`GET /users/me/recommendations?explain=true`):
  reescreve o motivo de até 10 recomendações. Se a IA falhar, os motivos originais
  são mantidos.

Proteções: o pedido do usuário entra em um prompt delimitado e sem `<` ou `>`; toda
resposta do modelo é validada com Pydantic antes do uso; gêneros fora do catálogo são
descartados; limite de 10 chamadas por minuto por usuário; a chave vai em cabeçalho,
nunca na URL. O provedor é intercambiável (`app/llm`).

**Privacidade:** ao usar esses recursos, o texto da busca, os títulos e notas dos
filmes que você avaliou bem e seus gêneros favoritos são enviados ao Google. Nome e
e-mail nunca são enviados. Leia os termos do provedor antes de usar dados de terceiros.

**Estado da validação:** a chamada real ao Gemini foi validada com
`python -m scripts.check_gemini`. Os testes automáticos usam um modelo falso. O tempo de
resposta varia entre modelos; o cliente aceita um modelo reserva
(`GEMINI_FALLBACK_MODEL`).

## Como executar (Windows)
Requer Python 3.11 ou superior.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Abra o `.env`, cole a chave gerada em `SECRET_KEY` e, para ativar a IA, preencha
`GEMINI_API_KEY` (crie em https://aistudio.google.com/apikey). Depois:

```powershell
New-Item -ItemType Directory -Force data
Invoke-WebRequest https://files.grouplens.org/datasets/movielens/ml-latest-small.zip -OutFile data/ml.zip
Expand-Archive data/ml.zip -DestinationPath data -Force
python -m scripts.import_movies
python -m scripts.import_ratings
python -m uvicorn app.main:app --reload
```

`import_ratings` cria 610 usuários sintéticos (`movielens-N@movielens.invalid`) que não
conseguem fazer login. Eles alimentam o recomendador colaborativo.

A documentação interativa fica em http://127.0.0.1:8000/docs.

## Variáveis de ambiente
| Variável | Descrição |
|---|---|
| `APP_NAME` | Nome da aplicação |
| `APP_VERSION` | Versão da API |
| `DATABASE_URL` | Endereço do banco |
| `SECRET_KEY` | Chave do JWT, com 32 caracteres ou mais (obrigatória) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Validade do token |
| `CORS_ORIGINS` | Origens liberadas no CORS, separadas por vírgula (vazio desliga) |
| `GEMINI_API_KEY` | Chave da IA (opcional) |
| `GEMINI_MODEL` | Modelo do Gemini; confira o nome atual na documentação do Google |
| `GEMINI_FALLBACK_MODEL` | Modelo reserva para sobrecarga (opcional) |
| `GEMINI_THINKING_LEVEL` | Nível de raciocínio (`low` responde mais rápido) |
| `LLM_TIMEOUT_SECONDS` | Tempo máximo de espera pela IA |
| `TMDB_API_TOKEN` | Token do TMDB para os pôsteres (opcional) |

## Endpoints
Rotas com 🔒 exigem token. A raiz `/` redireciona para `/docs`.

| Método | Rota | Descrição |
|---|---|---|
| GET | `/health` | Estado da API e do banco |
| GET | `/movies` | Lista, busca e filtros (`search`, `genre`, `year`, `page`, `size`) |
| GET | `/movies/{id}` | Detalhes do filme |
| GET | `/movies/{id}/similar` | Filmes parecidos |
| GET | `/movies/{id}/poster` | Redireciona para o pôster no TMDB |
| GET | `/genres` | Gêneros |
| POST | `/auth/register` | Cadastro |
| POST | `/auth/login` | Login |
| GET, PATCH, DELETE | `/users/me` 🔒 | Perfil |
| GET, PUT | `/users/me/genres` 🔒 | Gêneros favoritos |
| GET | `/users/me/ratings` 🔒 | Histórico de avaliações |
| PUT, DELETE | `/users/me/ratings/{movie_id}` 🔒 | Avaliação |
| GET | `/users/me/recommendations` 🔒 | Recomendações (`explain=true` usa IA) |
| POST | `/recommendations/search` 🔒 | Busca em linguagem natural (IA) |


Exemplos prontos em [docs/exemplos.md](docs/exemplos.md).

## Segurança
- Senhas com hash Argon2, nunca armazenadas nem devolvidas.
- Tokens JWT com expiração obrigatória; segredo exigido pela configuração.
- Mensagem de login genérica e tempo de resposta parecido para e-mail inexistente.
- Limites de uso: 5 erros de login por e-mail e IP, 20 por IP, 10 cadastros por IP por
  hora e 10 chamadas de IA por minuto por usuário (`429` com `Retry-After`).
- Cada usuário só acessa os próprios dados (`/users/me`).
- Entradas validadas com Pydantic; segredos fora do repositório (`.env` ignorado).

**Limitações conhecidas:**
- Os limites ficam na memória do processo, valem para uma instância e usam o IP que o
  servidor enxerga (atrás de proxy, é preciso ajustar).
- Não há renovação nem revogação de tokens.
- O cadastro responde `409` para e-mail repetido, o que revela que o e-mail existe.
- Sem HTTPS: para publicar, use um proxy com TLS. O CORS vem desligado (`CORS_ORIGINS`).
- Tabelas criadas direto pelo SQLAlchemy, sem migrações.

## Testes
```powershell
python -m ruff check .
python -m pytest -v
```
Os dois comandos rodam no GitHub Actions a cada push. Os testes de IA usam um modelo
falso, sem rede e sem custo.

## Roadmap
- Interface web
- PostgreSQL e migrações com Alembic
- Limitador de uso compartilhado entre instâncias
- Renovação de tokens
- Recomendação com embeddings de texto

## Créditos
- Dados do [MovieLens](https://grouplens.org/datasets/movielens/), do GroupLens, não
  distribuídos neste repositório. F. Maxwell Harper e Joseph A. Konstan. 2015. The
  MovieLens Datasets: History and Context. ACM TiiS 5, 4, Article 19. 
- Os ids do TMDB vêm do arquivo `links.csv` do MovieLens. Os pôsteres vêm da API do TMDB.
  This product uses the TMDB API but is not endorsed or certified by TMDB.
- Recursos de IA opcionais usam a API Gemini, do Google.


## Licença
Código sob a licença [MIT](LICENSE). Os dados do MovieLens seguem os termos do GroupLens.