import {
  useEffect,
  useState,
} from "react";

import {
  getCurrentUser,
  logout,
} from "./api/authApi";

import AdminDashboard from "./features/admin/AdminDashboard";
import AuthPage from "./features/auth/AuthPage";
import ChatPage from "./features/chat/ChatPage";


export default function App() {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] =
    useState(true);

  useEffect(() => {
    let cancelled = false;

    async function restoreLogin() {
      try {
        const currentUser =
          await getCurrentUser();

        if (!cancelled) {
          setUser(currentUser);
        }
      } catch (error) {
        if (
          !cancelled &&
          error.status !== 401
        ) {
          console.error(error);
        }
      } finally {
        if (!cancelled) {
          setIsLoading(false);
        }
      }
    }

    restoreLogin();

    return () => {
      cancelled = true;
    };
  }, []);


  async function handleLogout() {
    try {
      await logout();
    } finally {
      setUser(null);
    }
  }


  if (isLoading) {
    return (
      <main className="auth-page">
        <p>Restoring your login…</p>
      </main>
    );
  }


  if (!user) {
    return (
      <AuthPage
        onAuthenticated={setUser}
      />
    );
  }


  if (user.role === "admin") {
    return (
      <AdminDashboard
        user={user}
        onLogout={handleLogout}
      />
    );
  }


  return (
    <ChatPage
      user={user}
      onLogout={handleLogout}
    />
  );
}