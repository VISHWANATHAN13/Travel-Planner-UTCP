import { apiRequest } from "./client";


export function getAdminStatistics() {
  return apiRequest("/admin/stats");
}


export function getAdminUsers() {
  return apiRequest("/admin/users");
}


export function createAdminUser(
  email,
  password,
) {
  return apiRequest("/admin/users", {
    method: "POST",
    body: JSON.stringify({
      email,
      password,
    }),
  });
}


export function deleteAdminUser(userId) {
  return apiRequest(
    `/admin/users/${userId}`,
    {
      method: "DELETE",
    },
  );
}