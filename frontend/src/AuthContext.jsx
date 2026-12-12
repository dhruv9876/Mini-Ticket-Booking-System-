import { createContext, useContext, useEffect, useState } from "react";
import { api, setToken, setUnauthorizedHandler } from "./api";

const AuthContext = createContext(null);
// eslint-disable-next-line react-refresh/only-export-components
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() =>
    JSON.parse(localStorage.getItem("user") || "null")
  );

  function logout() {
    setToken(null);
    localStorage.removeItem("user");
    setUser(null);
  }

  async function login(username, password) {
    const data = await api.login({ username, password });
    setToken(data.access);
    const profile = { username: data.username, isStaff: data.is_staff };
    localStorage.setItem("user", JSON.stringify(profile));
    setUser(profile);
  }

  async function register(username, email, password) {
    await api.register({ username, email, password });
    await login(username, password);
  }

  // Log out automatically when the server says the token expired.
  useEffect(() => setUnauthorizedHandler(logout), []);

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}
