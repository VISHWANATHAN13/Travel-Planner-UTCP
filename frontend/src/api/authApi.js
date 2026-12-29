import { apiRequest } from "./client";


export function signup(email, password) {
  return apiRequest("/auth/signup", {
    method: "POST",
    body: JSON.stringify({
      email,
      password,
    }),
  });
}


export function login(email, password) {
  return apiRequest("/auth/login", {
    method: "POST",
    body: JSON.stringify({
      email,
      password,
    }),
  });
}


export function logout() {
  return apiRequest("/auth/logout", {
    method: "POST",
  });
}


export function getCurrentUser() {
  return apiRequest("/auth/me");
}