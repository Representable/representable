/* Calls the Django REST API with the visitor's session. */

export class ApiError extends Error {
  constructor(status, responseBody) {
    super(`The server answered with status ${status}`);
    this.status = status;
    this.responseBody = responseBody;
  }
}

/** Django's CSRF token, which every request that changes something must send back. */
export function csrfToken() {
  const cookie = document.cookie.split("; ").find((entry) => entry.startsWith("csrftoken="));
  return cookie ? decodeURIComponent(cookie.slice("csrftoken=".length)) : "";
}

/** Sends JSON, or a FormData when there are files. Throws ApiError unless the answer is 2xx. */
export async function requestJson(url, { method = "GET", body } = {}) {
  const isFormData = body instanceof FormData;
  const response = await fetch(url, {
    method,
    headers: {
      Accept: "application/json",
      ...(method !== "GET" && { "X-CSRFToken": csrfToken() }),
      ...(body && !isFormData && { "Content-Type": "application/json" }),
    },
    body: body && !isFormData ? JSON.stringify(body) : body,
  });
  const responseBody = response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(response.status, responseBody);
  return responseBody;
}
