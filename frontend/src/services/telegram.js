export function tg() {
  return typeof window !== "undefined" ? window.Telegram?.WebApp : null;
}

export function getInitData() {
  const app = tg();
  return app?.initData || "";
}

export function initTelegram() {
  const app = tg();
  if (!app) return;
  try {
    app.ready();
    app.expand();
    app.setHeaderColor?.("#F2FAF4");
    app.setBackgroundColor?.("#F2FAF4");
    if (app.enableClosingConfirmation) {
      app.enableClosingConfirmation();
    }
  } catch {
    /* Telegram bo‘lmaganda jim o‘tadi */
  }
}

export function haptic(style = "light") {
  const app = tg();
  try {
    if (style === "success" || style === "error" || style === "warning") {
      app?.HapticFeedback?.notificationOccurred(style);
    } else {
      app?.HapticFeedback?.impactOccurred(style);
    }
  } catch {
    /* ixtiyoriy */
  }
}

export function isTelegram() {
  return Boolean(getInitData());
}

export function telegramUser() {
  const app = tg();
  return app?.initDataUnsafe?.user || null;
}
