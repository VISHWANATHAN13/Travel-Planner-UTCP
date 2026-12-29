import { apiRequest } from "./client";

export function startPlanning(trip) {
  return apiRequest("/planning/start", {
    method: "POST",
    body: JSON.stringify(trip),
  });
}