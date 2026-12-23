/* Sends a form to the API and keeps what the server said was wrong with it. */
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { ApiError } from "../api_client.js";

export function useApiForm() {
  const { t } = useI18n();
  const isSending = ref(false);
  const fieldErrors = ref({});
  const generalError = ref("");

  /** Runs send(); returns true if it succeeded. */
  const submit = async (send) => {
    isSending.value = true;
    fieldErrors.value = {};
    generalError.value = "";
    try {
      await send();
      return true;
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      const { detail, non_field_errors: formErrors, ...errorsByField } = error.responseBody ?? {};
      fieldErrors.value = errorsByField;
      generalError.value = detail ?? formErrors?.join(" ") ?? "";
      if (!generalError.value && !Object.keys(errorsByField).length) generalError.value = t("request_failed");
      return false;
    } finally {
      isSending.value = false;
    }
  };

  return { isSending, fieldErrors, generalError, submit };
}
