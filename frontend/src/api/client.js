const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL;

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export async function apiRequest(
  path,
  options = {},
) {
  let response;

  try {
    response = await fetch(
      `${API_BASE_URL}${path}`,
      {
        ...options,
        credentials: "include",
        headers: {
          "Content-Type": "application/json",
          ...options.headers,
        },
      },
    );
  } catch {
    throw new ApiError(
      "Cannot reach the backend.",
      0,
    );
  }

  if (!response.ok) {
    let message =
      `Request failed with status ${response.status}`;

    try {
      const body = await response.json();

      if (typeof body.detail === "string") {
        message = body.detail;
      } else if (body.detail) {
        message = JSON.stringify(body.detail);
      }
    } catch {
      // Retain the status message.
    }

    throw new ApiError(
      message,
      response.status,
    );
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}