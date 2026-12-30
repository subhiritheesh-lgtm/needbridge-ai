const $ = id => document.getElementById(id);
const register = location.pathname === "/register";
document.querySelectorAll(register ? ".log" : ".reg").forEach(n => n.hidden = true);
if (register) {
  $("title").textContent = "Create your account";
  $("submit").textContent = "Register";
  $("switch").textContent = "Already have an account? Log in";
  $("switch").href = "/login";
}
if (location.search === "?new") $("msg").textContent = "Account created. Please log in.";
$("show").onchange = () => ["password", "confirm"].forEach(i => $(i).type = $("show").checked ? "text" : "password");
$("forgot").onclick = e => {
  e.preventDefault();
  $("msg").textContent = "Ask your administrator to run reset_password.py for your email.";
};
$("form").onsubmit = async e => {
  e.preventDefault();
  const body = {name: $("name").value, email: $("email").value, password: $("password").value,
                confirm: $("confirm").value, remember: $("remember").checked};
  $("submit").disabled = true;
  try {
    const res = await fetch(register ? "/api/register" : "/api/login",
      {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
    const data = await res.json();
    if (!res.ok) throw new Error(data.error);
    location.href = register ? "/login?new" : "/dashboard";
  } catch (err) {
    $("msg").textContent = err.message;
    $("submit").disabled = false;
  }
};
