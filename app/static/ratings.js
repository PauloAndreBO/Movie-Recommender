const savedScores = new Map();

function ratingControl(movieId) {
  const select = document.createElement("select");
  select.setAttribute("aria-label", "Sua nota");
  select.dataset.movieId = movieId;
  select.append(new Option("Sem nota", ""));
  for (let score = 5; score >= 0.5; score -= 0.5) {
    select.append(new Option(`Nota ${score}`, score));
  }
  select.value = savedScores.get(movieId) ?? "";
  select.addEventListener("change", () => saveRating(movieId, select));
  return select;
}

function showScores() {
  for (const select of document.querySelectorAll("select[data-movie-id]")) {
    select.value = savedScores.get(Number(select.dataset.movieId)) ?? "";
  }
}

async function ratingRequest(url, options = {}) {
  const token = sessionStorage.getItem(TOKEN_KEY);
  const response = await fetch(url, {
    ...options,
    headers: { Authorization: `Bearer ${token}`, ...options.headers },
  });
  if (response.status === 401) throw new Error("Sessão expirada. Saia e entre de novo.");
  if (!response.ok) throw new Error(`Erro ${response.status}`);
  return response;
}

async function loadRatings() {
  savedScores.clear();
  showScores();
  if (!sessionStorage.getItem(TOKEN_KEY)) return;
  try {
    let page = 1;
    let data;
    do {
      const response = await ratingRequest(`/users/me/ratings?page=${page}`);
      data = await response.json();
      for (const { movie, score } of data.items) savedScores.set(movie.id, score);
      page += 1;
    } while (data.items.length && data.page * data.size < data.total);
    showScores();
  } catch (error) {
    element("auth-status").textContent = error.message;
  }
}

async function saveRating(movieId, select) {
  const status = element("auth-status");
  const score = select.value;
  if (!sessionStorage.getItem(TOKEN_KEY)) {
    status.textContent = "Entre para avaliar.";
    select.value = "";
    return;
  }
  try {
    const url = `/users/me/ratings/${movieId}`;
    if (score) {
      await ratingRequest(url, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ score: Number(score) }),
      });
      savedScores.set(movieId, Number(score));
      status.textContent = "Nota salva.";
    } else if (savedScores.has(movieId)) {
      await ratingRequest(url, { method: "DELETE" });
      savedScores.delete(movieId);
      status.textContent = "Nota removida.";
    }
  } catch (error) {
    status.textContent = error.message;
    showScores();
  }
}

// Recarrega as notas quando o usuário entra ou sai.
new MutationObserver(loadRatings).observe(element("logout"), {
  attributeFilter: ["hidden"],
});
loadRatings();