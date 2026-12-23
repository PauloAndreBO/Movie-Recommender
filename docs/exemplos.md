# Exemplos de uso (PowerShell)

Com o servidor rodando em `http://127.0.0.1:8000`.

## Catálogo (sem login)
```powershell
$base = "http://127.0.0.1:8000"
Invoke-RestMethod "$base/movies?search=matrix&genre=Sci-Fi" | ConvertTo-Json -Depth 5
Invoke-RestMethod "$base/movies/1/similar?limit=5" | ConvertTo-Json -Depth 5
```

## Cadastro e login
```powershell
$body = '{"name":"Ana","email":"ana@example.com","password":"senha-segura-123"}'
Invoke-RestMethod -Method Post "$base/auth/register" -ContentType "application/json" -Body $body

$login = @{ username = "ana@example.com"; password = "senha-segura-123" }
$token = (Invoke-RestMethod -Method Post "$base/auth/login" -Body $login).access_token
$headers = @{ Authorization = "Bearer $token" }
```

## Avaliar e receber recomendações
```powershell
Invoke-RestMethod -Method Put "$base/users/me/ratings/1" -Headers $headers `
  -ContentType "application/json" -Body '{"score": 5}'

Invoke-RestMethod "$base/users/me/recommendations?limit=5" -Headers $headers |
  ConvertTo-Json -Depth 5
```

Cada recomendação traz o filme, a pontuação (`similarity`), o motivo (`reason`)
e `ai_explained`, que indica se o motivo foi reescrito pela IA.

## Recursos de IA (exigem `GEMINI_API_KEY` no `.env`)
Sem a chave, estas chamadas respondem `503`.

Motivos reescritos pela IA (máximo de 10 filmes):
```powershell
Invoke-RestMethod "$base/users/me/recommendations?limit=5&explain=true" -Headers $headers |
  ConvertTo-Json -Depth 5
```

Busca em linguagem natural. Os bytes em UTF-8 preservam os acentos no
Windows PowerShell:
```powershell
$pedido = '{"query":"ficção científica sobre viagem no tempo, tipo De Volta para o Futuro","limit":5}'
Invoke-RestMethod -Method Post "$base/recommendations/search" -Headers $headers `
  -ContentType "application/json; charset=utf-8" `
  -Body ([System.Text.Encoding]::UTF8.GetBytes($pedido)) | ConvertTo-Json -Depth 6
```

A resposta traz `interpretation` (como a IA entendeu o pedido, já validado contra
o catálogo) e `results` (filmes escolhidos pelo motor de recomendação).