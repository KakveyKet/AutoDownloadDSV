import axios from "axios";

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(";").shift();
  return null;
}

const api = axios.create({
  baseURL: "http://localhost:8080/api/", // use one host consistently
  withCredentials: true,
});

api.defaults.xsrfCookieName = "csrftoken";
api.defaults.xsrfHeaderName = "X-CSRFToken";

let csrfReady = false;

api.interceptors.request.use(async (config) => {
  const method = (config.method || "get").toLowerCase();
  const needsCsrf = ["post", "put", "patch", "delete"].includes(method);

  if (needsCsrf && !csrfReady) {
    // This will set csrftoken cookie
    await api.get("auth/csrf/");
    csrfReady = true;
  }

  // Ensure header exists (in case browser didn’t auto attach)
  if (needsCsrf) {
    const token = getCookie("csrftoken");
    if (token) config.headers["X-CSRFToken"] = token;
  }

  return config;
});

export default api;
