import { apiRequest } from "./client";

export function getCurrentWeather(city) {
  return apiRequest(
    `/weather/current?city=${encodeURIComponent(city.trim())}`,
  );
}