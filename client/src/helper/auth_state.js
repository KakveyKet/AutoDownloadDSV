import { authApi } from "../services/auth";
let cachedUser = null;
let checkedOnce = false;

export async function requireAuth() {
  // quick cache (avoid calling /me on every navigation)
  if (checkedOnce && cachedUser) return cachedUser;

  try {
    const res = await authApi.me(); // GET auth/me/
    cachedUser = res.data;
    checkedOnce = true;

    localStorage.setItem("user", JSON.stringify(res.data));
    localStorage.setItem("isLoggedIn", "true");

    return cachedUser;
  } catch (e) {
    cachedUser = null;
    checkedOnce = true;

    localStorage.removeItem("user");
    localStorage.removeItem("isLoggedIn");

    throw e;
  }
}

export function clearAuthCache() {
  cachedUser = null;
  checkedOnce = false;
}
