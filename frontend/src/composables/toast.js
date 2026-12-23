/* Short messages that say an action worked, or did not. AppToast.vue shows them. */
import { ref } from "vue";

const NEXT_PAGE_STORAGE_KEY = "toast-for-next-page";

export const toastQueue = ref([]);

export function showToast(text, color = "success") {
  toastQueue.value.push({ text, color });
}

/** For an action that ends by loading another page, which would take the toast with it. */
export function showToastOnNextPage(text) {
  sessionStorage.setItem(NEXT_PAGE_STORAGE_KEY, text);
}

export function showToastFromPreviousPage() {
  const text = sessionStorage.getItem(NEXT_PAGE_STORAGE_KEY);
  if (!text) return;
  sessionStorage.removeItem(NEXT_PAGE_STORAGE_KEY);
  showToast(text);
}
