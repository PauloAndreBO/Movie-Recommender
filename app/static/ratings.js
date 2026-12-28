function ratingControl(movieId) {
    const select = document.createElement("select");
    select.setAttribute("aria-label", "Sua nota");
    select.append(new Option("Avaliar", ""));
    for (let score = 5; score >= 0.5; score -= 0.5) {
        select.append(new Option(`Nota ${score}`, score));
    }
    select.addEventListener("change", () => saveRating(movieId, select.value));
    return select;
}

async function saveRating(movieId, score) {
    const token = sessionStorage.getItem(TOKEN_KEY);
    const status = element("auth-status");
    if (!score) return;
    if (!token) {
        status.textContent = "Entre para avaliar.";
        return;
    }
    try {
        const response = await fetch(`/users/me/ratings/${movieId}`, {
            method: "PUT",
            headers: {
                Authorization: `Bearer ${token}`,
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ score: Number(score) }),
        });
        if (response.status === 401) throw new Error("Sessão expirada. Saia e entre de novo.");
        if (!response.ok) throw new Error(`Erro ${response.status}`);
        status.textContent = "Nota salva.";
    } catch (error) {
        status.textContent = error.message;
    }
}