"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import type { FormEvent } from "react";
import Image from "next/image";

type TaskStatus = "todo" | "in_progress" | "done";
type TaskPriority = "low" | "medium" | "high";
type AuthMode = "login" | "register";

type Task = {
  id: string;
  title: string;
  description: string | null;
  status: TaskStatus;
  priority: TaskPriority;
  created_at: string;
  updated_at: string;
};

async function errorMessage(response: Response): Promise<string> {
  try {
    const body: { detail?: unknown } = await response.json();
    if (typeof body.detail === "string") return body.detail;
    return `Request failed (${response.status})`;
  } catch {
    return `Request failed (${response.status})`;
  }
}

export default function Home() {
  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [token, setToken] = useState<string | null>(null);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState<TaskPriority>("medium");
  const [filter, setFilter] = useState<"all" | TaskStatus>("all");
  const [search, setSearch] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const visibleTasks = useMemo(() => {
    const query = search.trim().toLowerCase();

    return tasks.filter((task) => {
      const matchesFilter = filter === "all" || task.status === filter;
      const matchesSearch =
        query.length === 0 ||
        task.title.toLowerCase().includes(query) ||
        (task.description ?? "").toLowerCase().includes(query);

      return matchesFilter && matchesSearch;
    });
  }, [filter, search, tasks]);

  async function loadTasks(accessToken: string) {
    const response = await fetch("/api/v1/tasks", {
      headers: { Authorization: `Bearer ${accessToken}` },
    });

    if (!response.ok) throw new Error(await errorMessage(response));
    setTasks((await response.json()) as Task[]);
  }

  async function submitAuth(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");

    try {
      const endpoint = mode === "login" ? "login" : "register";
      const response = await fetch(`/api/v1/auth/${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) throw new Error(await errorMessage(response));

      const result = (await response.json()) as { access_token: string };
      await loadTasks(result.access_token);
      setToken(result.access_token);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not sign in.");
      setToken(null);
    } finally {
      setBusy(false);
    }
  }

  async function createTask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!token || !title.trim()) return;

    setBusy(true);
    setError("");

    try {
      const response = await fetch("/api/v1/tasks", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          title: title.trim(),
          description: description.trim() || null,
          priority,
        }),
      });

      if (!response.ok) throw new Error(await errorMessage(response));

      const task = (await response.json()) as Task;
      setTasks((current) => [task, ...current]);
      setTitle("");
      setDescription("");
      setPriority("medium");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not create task.");
    } finally {
      setBusy(false);
    }
  }

  async function updateTask(task: Task, changes: Partial<Task>) {
    if (!token) return;
    setError("");

    try {
      const response = await fetch(`/api/v1/tasks/${task.id}`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(changes),
      });

      if (!response.ok) throw new Error(await errorMessage(response));

      const updated = (await response.json()) as Task;
      setTasks((current) => current.map((item) => (item.id === updated.id ? updated : item)));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not update task.");
    }
  }

  async function deleteTask(task: Task) {
    if (!token) return;
    setError("");

    try {
      const response = await fetch(`/api/v1/tasks/${task.id}`, {
        method: "DELETE",
        headers: { Authorization: `Bearer ${token}` },
      });

      if (!response.ok) throw new Error(await errorMessage(response));
      setTasks((current) => current.filter((item) => item.id !== task.id));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not delete task.");
    }
  }

  async function signOut() {
    if (!token) return;

    setError("");

    try {
      const response = await fetch("/api/v1/auth/logout", {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
      });

      if (!response.ok) {
        throw new Error(await errorMessage(response));
      }

      setToken(null);
      setTasks([]);
      setPassword("");
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Could not sign out.");
    }
  }

  if (!token) {
    return (
      <main className="auth-page">
        <section className="auth-intro">
          <p className="eyebrow">SECURE TASK MANAGER · PORTFOLIO PROJECT</p>
          <h1>Make space for the work that matters.</h1>
          <p className="intro-copy">
            A focused task space built with a secure API, isolated accounts, tested workflows, and a
            deployment you can explain.
          </p>
          <div className="intro-points">
            <span>01 / Private by design</span>
            <span>02 / Clear next actions</span>
            <span>03 / Built to ship</span>
          </div>
          <p className="intro-note">A small product. A complete engineering journey.</p>
        </section>

        <section className="auth-panel">
          <Image className="brand-mark" src="/brand.svg" alt="" width={40} height={40} />
          <p className="eyebrow">YOUR WORKSPACE</p>
          <h2>{mode === "login" ? "Welcome back" : "Create your account"}</h2>
          <p className="muted">
            {mode === "login"
              ? "Sign in to pick up where you left off."
              : "Start with a private, personal task space."}
          </p>

          <form className="auth-form" onSubmit={submitAuth}>
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              autoComplete="email"
              required
              maxLength={254}
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />

            <label htmlFor="password">Password</label>
            <input
              id="password"
              type={showPassword ? "text" : "password"}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              required
              minLength={12}
              maxLength={128}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
            <button
              className="text-button password-toggle"
              type="button"
              aria-label={showPassword ? "Hide password" : "Show password"}
              aria-pressed={showPassword}
              onClick={() => setShowPassword((visible) => !visible)}
            >
              {showPassword ? "Hide" : "Show"}
            </button>

            {error && (
              <p className="error-message" role="alert">
                {error}
              </p>
            )}

            <button className="primary-button" disabled={busy}>
              {busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}
            </button>
          </form>

          <p className="auth-switch">
            {mode === "login" ? "New here?" : "Already have an account?"}{" "}
            <button
              className="text-button"
              type="button"
              onClick={() => {
                setMode(mode === "login" ? "register" : "login");
                setError("");
              }}
            >
              {mode === "login" ? "Create an account" : "Sign in"}
            </button>
          </p>

          <p className="secure-note">Passwords are protected with Argon2 hashing.</p>
        </section>
      </main>
    );
  }

  const completedCount = tasks.filter((task) => task.status === "done").length;
  const inProgressCount = tasks.filter((task) => task.status === "in_progress").length;

  return (
    <main className="workspace">
      <aside className="sidebar">
        <Link className="brand" href="/" aria-label="Secure Tasks home">
          <Image className="brand-mark" src="/brand.svg" alt="" width={40} height={40} />
          <span>
            secure<span className="brand-light">tasks</span>
          </span>
        </Link>

        <p className="side-label">WORKSPACE</p>
        <div className="side-link active">
          ◫ <span>My tasks</span>
        </div>

        <div className="sidebar-bottom">
          <div className="privacy-card">
            <span className="privacy-dot" />
            <div>
              <strong>Private workspace</strong>
              <small>Your tasks are yours alone.</small>
            </div>
          </div>
          <button className="side-link signout-button" onClick={signOut}>
            ↗ <span>Sign out</span>
          </button>
        </div>
      </aside>

      <section className="main-content">
        <header className="topbar">
          <span className="breadcrumb">
            Workspace <b>/</b> My tasks
          </span>
          <span className="live-status">
            <i /> API connected
          </span>
        </header>

        <div className="content-wrap">
          <div className="welcome-row">
            <div>
              <p className="eyebrow">YOUR PERSONAL WORKSPACE</p>
              <h1>Good work starts with focus.</h1>
              <p className="muted">Keep the important things moving, one task at a time.</p>
            </div>
          </div>

          {error && (
            <p className="error-banner" role="alert">
              {error}
            </p>
          )}

          <div className="stat-grid">
            <article className="stat-card">
              <span>Total tasks</span>
              <strong>{tasks.length}</strong>
              <small>In your workspace</small>
            </article>
            <article className="stat-card">
              <span>In progress</span>
              <strong>{inProgressCount}</strong>
              <small>Currently moving</small>
            </article>
            <article className="stat-card">
              <span>Completed</span>
              <strong>{completedCount}</strong>
              <small>{tasks.length - completedCount} still open</small>
            </article>
          </div>

          <section className="task-composer">
            <div className="section-heading">
              <div>
                <p className="eyebrow">CAPTURE A THOUGHT</p>
                <h2>Add a task</h2>
              </div>
              <span className="composer-icon">＋</span>
            </div>

            <form onSubmit={createTask} className="task-form">
              <input
                aria-label="Task title"
                placeholder="What needs to get done?"
                required
                maxLength={200}
                value={title}
                onChange={(event) => setTitle(event.target.value)}
              />
              <div className="form-bottom">
                <input
                  aria-label="Optional description"
                  placeholder="Add a little context (optional)"
                  maxLength={10_000}
                  value={description}
                  onChange={(event) => setDescription(event.target.value)}
                />
                <select
                  aria-label="Priority"
                  value={priority}
                  onChange={(event) => setPriority(event.target.value as TaskPriority)}
                >
                  <option value="low">Low priority</option>
                  <option value="medium">Medium priority</option>
                  <option value="high">High priority</option>
                </select>
                <button className="primary-button add-button" disabled={busy}>
                  Add task <span>＋</span>
                </button>
              </div>
            </form>
          </section>

          <section className="task-section">
            <div className="section-heading task-heading">
              <div>
                <p className="eyebrow">MAKE YOUR NEXT MOVE</p>
                <h2>
                  Your tasks <span className="count">{tasks.length}</span>
                </h2>
              </div>
              <input
                className="search-input"
                aria-label="Search tasks"
                placeholder="Search tasks…"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
            </div>

            <div className="filter-row" aria-label="Filter tasks">
              {(["all", "todo", "in_progress", "done"] as const).map((item) => (
                <button
                  key={item}
                  className={`filter-button ${filter === item ? "selected" : ""}`}
                  onClick={() => setFilter(item)}
                >
                  {item === "all" ? "All tasks" : item.replace("_", " ")}
                </button>
              ))}
            </div>

            <div className="task-list">
              {visibleTasks.length === 0 ? (
                <div className="empty-state">
                  <span className="empty-icon">○</span>
                  <h3>{tasks.length === 0 ? "A clear start." : "No matching tasks."}</h3>
                  <p>
                    {tasks.length === 0
                      ? "Add your first task above. It will be saved to your account."
                      : "Try another filter or search term."}
                  </p>
                </div>
              ) : (
                visibleTasks.map((task) => (
                  <article className="task-card" key={task.id}>
                    <button
                      className={`task-check ${task.status === "done" ? "checked" : ""}`}
                      aria-label={task.status === "done" ? "Reopen task" : "Complete task"}
                      onClick={() =>
                        updateTask(task, {
                          status: task.status === "done" ? "todo" : "done",
                        })
                      }
                    >
                      {task.status === "done" ? "✓" : ""}
                    </button>

                    <div className="task-copy">
                      <h3 className={task.status === "done" ? "completed-title" : ""}>
                        {task.title}
                      </h3>
                      {task.description && <p>{task.description}</p>}
                      <div className="task-meta">
                        <span className={`status-pill status-${task.status}`}>
                          {task.status.replace("_", " ")}
                        </span>
                        <span className={`priority-dot priority-${task.priority}`}>
                          {task.priority} priority
                        </span>
                      </div>
                    </div>

                    <button
                      className="delete-button"
                      aria-label={`Delete ${task.title}`}
                      onClick={() => deleteTask(task)}
                    >
                      Delete
                    </button>
                  </article>
                ))
              )}
            </div>
          </section>

          <footer className="page-footer">Built with care · Secure Task Manager</footer>
        </div>
      </section>
    </main>
  );
}
