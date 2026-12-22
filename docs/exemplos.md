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

Cada recomendação traz o filme, a similaridade e o motivo (`reason`).