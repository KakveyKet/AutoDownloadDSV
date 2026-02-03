import api from "../helper/api";

export const authApi = {
  login(data) {
    return api.post("auth/login/", data);
  },
  logout() {
    return api.post("auth/logout/");
  },
  me() {
    return api.get("auth/me/");
  },
  updateProfile(data) {
    // data: { username, email }
    return api.put("auth/me/", data);
  },
  changePassword(data) {
    // data: { old_password, new_password }
    return api.post("auth/change-password/", data);
  },
};

