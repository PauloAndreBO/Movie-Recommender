const TOKEN_KEY = "token";
const element = (id) => document.getElementById(id);

function showSession() {
  const logged = Boolean(sessionStorage.getItem(TOKEN_KEY));
  element("login-area").hidden = logged;
  element("app-area").hidden = !logged;
  element("logout").hidden = !logged;
  element("auth-status").textContent = logged ? "Você está conectado." : "";
}

async function signIn(email, password) {
    const body = new URLSearchParams({ username: email, password });
    const response = await fetch("/auth/login", { method: "POST", body });
    if (response.status === 401) throw new Error("E-mail ou senha incorretos.");
    if (response.status === 429) throw new Error("Muitas tentativas. Aguarde.");
    if (!response.ok) throw new Error(`Erro ${response.status}`);
    const data = await response.json();
    sessionStorage.setItem(TOKEN_KEY, data.access_token);
    showSession();
}

async function login(event) {
    event.preventDefault();
    try {
        await signIn(element("email").value, element("password").value);
        element("login").reset();
    } catch (error) {
        element("auth-status").textContent = error.message;
    }
}

async function register(event) {
    event.preventDefault();
    const user = {
        name: element("new-name").value,
        email: element("new-email").value,
        password: element("new-password").value,
    };
    try {
        const response = await fetch("/auth/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(user),
        });
        if (response.status === 409) throw new Error("E-mail já cadastrado.");
        if (response.status === 422) throw new Error("Confira os dados informados.");
        if (response.status === 429) throw new Error("Muitos cadastros. Aguarde.");
        if (!response.ok) throw new Error(`Erro ${response.status}`);
        await signIn(user.email, user.password);
        element("register").reset();
    } catch (error) {
        element("auth-status").textContent = error.message;
    }
}

element("login").addEventListener("submit", login);
element("register").addEventListener("submit", register);
element("logout").addEventListener("click", () => {
    sessionStorage.removeItem(TOKEN_KEY);
    showSession();
});
showSession();