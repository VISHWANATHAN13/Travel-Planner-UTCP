import {
  useEffect,
  useState,
} from "react";

import {
  createAdminUser,
  deleteAdminUser,
  getAdminStatistics,
  getAdminUsers,
} from "../../api/adminApi";


function formatDate(value) {
  if (!value) {
    return "Never";
  }

  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}


export default function AdminDashboard({
  user,
  onLogout,
}) {
  const [statistics, setStatistics] =
    useState(null);
  const [users, setUsers] = useState([]);
  const [email, setEmail] = useState("");
  const [password, setPassword] =
    useState("");
  const [isLoading, setIsLoading] =
    useState(true);
  const [error, setError] = useState("");


  async function loadDashboard() {
    setIsLoading(true);
    setError("");

    try {
      const [
        statisticsResult,
        usersResult,
      ] = await Promise.all([
        getAdminStatistics(),
        getAdminUsers(),
      ]);

      setStatistics(statisticsResult);
      setUsers(usersResult);
    } catch (requestError) {
      if (requestError.status === 401) {
        await onLogout();
        return;
      }

      setError(requestError.message);
    } finally {
      setIsLoading(false);
    }
  }


  useEffect(() => {
    loadDashboard();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);


  async function handleCreateUser(event) {
    event.preventDefault();
    setError("");

    try {
      await createAdminUser(
        email.trim(),
        password,
      );

      setEmail("");
      setPassword("");

      await loadDashboard();
    } catch (requestError) {
      setError(requestError.message);
    }
  }


  async function handleDeleteUser(targetUser) {
    const confirmed = window.confirm(
      `Remove ${targetUser.email}? Their saved trips will also be deleted.`,
    );

    if (!confirmed) {
      return;
    }

    setError("");

    try {
      await deleteAdminUser(targetUser.id);
      await loadDashboard();
    } catch (requestError) {
      setError(requestError.message);
    }
  }


  return (
    <main className="admin-page">
      <section className="admin-container">
        <header className="admin-header">
          <div>
            <p className="eyebrow">
              Administration
            </p>

            <h1>User console</h1>

            <p>{user.email}</p>

            <code>
              Admin ID: {user.id}
            </code>
          </div>

          <button
            type="button"
            className="logout-button"
            onClick={onLogout}
          >
            Logout
          </button>
        </header>

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        {statistics && (
          <section className="admin-statistics">
            <article>
              <strong>
                {statistics.registered_users}
              </strong>
              <span>Registered users</span>
            </article>

            <article>
              <strong>
                {statistics.active_users}
              </strong>
              <span>Active users</span>
            </article>

            <article>
              <strong>
                {statistics.users_who_logged_in}
              </strong>
              <span>Users logged in</span>
            </article>

            <article>
              <strong>
                {statistics.total_logins}
              </strong>
              <span>Total logins</span>
            </article>
          </section>
        )}

        <section className="admin-panel">
          <h2>Add user</h2>

          <form
            className="admin-user-form"
            onSubmit={handleCreateUser}
          >
            <input
              type="email"
              placeholder="Email address"
              value={email}
              onChange={(event) =>
                setEmail(event.target.value)
              }
              required
            />

            <input
              type="password"
              placeholder="Password (minimum 10 characters)"
              value={password}
              onChange={(event) =>
                setPassword(event.target.value)
              }
              minLength="10"
              required
            />

            <button type="submit">
              Add user
            </button>
          </form>
        </section>

        <section className="admin-panel">
          <div className="admin-panel-heading">
            <h2>Signed-up users</h2>

            <button
              type="button"
              onClick={loadDashboard}
              disabled={isLoading}
            >
              Refresh
            </button>
          </div>

          {isLoading ? (
            <p>Loading users…</p>
          ) : users.length === 0 ? (
            <p>No users have signed up yet.</p>
          ) : (
            <div className="admin-table-wrapper">
              <table className="admin-table">
                <thead>
                  <tr>
                    <th>Email</th>
                    <th>User ID</th>
                    <th>Logins</th>
                    <th>Last login</th>
                    <th>Created</th>
                    <th />
                  </tr>
                </thead>

                <tbody>
                  {users.map((listedUser) => (
                    <tr key={listedUser.id}>
                      <td>{listedUser.email}</td>

                      <td>
                        <code>
                          {listedUser.id}
                        </code>
                      </td>

                      <td>
                        {listedUser.login_count}
                      </td>

                      <td>
                        {formatDate(
                          listedUser.last_login_at,
                        )}
                      </td>

                      <td>
                        {formatDate(
                          listedUser.created_at,
                        )}
                      </td>

                      <td>
                        <button
                          type="button"
                          className="danger-button"
                          onClick={() =>
                            handleDeleteUser(
                              listedUser,
                            )
                          }
                        >
                          Remove
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </section>
    </main>
  );
}