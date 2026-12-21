# Movie Recommender

API REST de recomendação personalizada de filmes.

## Problema e objetivo
Ajudar o usuário a encontrar filmes relevantes entre muitas opções,
com base no conteúdo dos filmes e nas preferências dele.

## Funcionalidades
- [x] Verificação de saúde da API e do banco
- [ ] Catálogo e busca de filmes
- [ ] Usuários, preferências e avaliações
- [ ] Recomendações (conteúdo, personalizadas e híbridas)
- [ ] Explicações com IA generativa
- [ ] Interface web

## Tecnologias
Python, FastAPI, SQLite, SQLAlchemy, Pydantic e Pytest.

## Arquitetura
Monólito modular em camadas.

- `app/api`: rotas HTTP
- `app/core`: configuração e banco de dados
- `tests`: testes automatizados

## Como executar (Windows)
Requer Python 3.11 ou superior.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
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

Exemplo de resposta: `{"status": "ok", "database": "ok"}`

Documentação interativa: http://127.0.0.1:8000/docs

## Testes
```powershell
python -m pytest -v
```

## Roadmap
Fundação, catálogo, usuários, Machine Learning, qualidade, IA e finalização.

## Créditos
Nenhuma API ou base de dados externa utilizada até o momento.