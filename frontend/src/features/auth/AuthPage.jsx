import { useState } from "react";

import {
  login,
  signup,
} from "../../api/authApi";


export default function AuthPage({
  onAuthenticated,
}) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] =
    useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] =
    useState(false);

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setIsLoading(true);

    try {
      const user =
        mode === "login"
          ? await login(email, password)
          : await signup(email, password);

      onAuthenticated(user);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }

  function changeMode(nextMode) {
    setMode(nextMode);
    setError("");
  }

  return (
    <main className="auth-page">
      <section className="auth-card">
        <p className="eyebrow">
          UTCP travel assistant
        </p>

        <h1>
          {mode === "login"
            ? "Welcome back"
            : "Create account"}
        </h1>

        <p>
          {mode === "login"
            ? "Sign in to continue planning your trips."
            : "Create an account to save your conversations."}
        </p>

        <div className="auth-tabs">
          <button
            type="button"
            className={
              mode === "login" ? "active" : ""
            }
            onClick={() => changeMode("login")}
          >
            Login
          </button>

          <button
            type="button"
            className={
              mode === "signup" ? "active" : ""
            }
            onClick={() => changeMode("signup")}
          >
            Sign up
          </button>
        </div>

        <form
          className="auth-form"
          onSubmit={handleSubmit}
        >
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(event) =>
                setEmail(event.target.value)
              }
              autoComplete="email"
              required
            />
          </label>

          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(event) =>
                setPassword(event.target.value)
              }
              autoComplete={
                mode === "login"
                  ? "current-password"
                  : "new-password"
              }
              minLength={
                mode === "signup" ? 10 : 1
              }
              required
            />
          </label>

          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}

          <button disabled={isLoading}>
            {isLoading
              ? "Please wait…"
              : mode === "login"
                ? "Login"
                : "Create account"}
          </button>
        </form>
      </section>
    </main>
  );
}