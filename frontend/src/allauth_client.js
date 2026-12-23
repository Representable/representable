/* Signs people in and out through django-allauth's API. */
import { ApiError, requestJson } from "./api_client.js";

const API_ROOT = "/_allauth/browser/v1";

export const requestAuth = (path, options) => requestJson(`${API_ROOT}${path}`, options);

/** What allauth says was wrong, by field name; "" holds what belongs to no field. */
export function authErrorsByField(error) {
  if (!(error instanceof ApiError)) throw error;
  const errorsByField = {};
  for (const { param = "", message } of error.responseBody?.errors ?? []) {
    (errorsByField[param] ??= []).push(message);
  }
  return errorsByField;
}
