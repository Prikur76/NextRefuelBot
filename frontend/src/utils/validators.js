export const validateTelegramId = (value) => {
  if (!value) return 'Telegram ID обязателен';
  if (!/^\d+$/.test(value)) return 'Telegram ID должен содержать только цифры';
  return '';
};

export const validateEmail = (value) => {
  if (!value) return '';
  if (!/\S+@\S+\.\S+/.test(value)) return 'Некорректный email адрес';
  return '';
};

export const validateRequired = (value, fieldName) => {
  if (!value || value.toString().trim() === '') return `${fieldName} обязателен`;
  return '';
};

export const validateForm = (form) => {
  const errors = {};

  errors.telegram_id = validateTelegramId(form.telegram_id);
  errors.email = validateEmail(form.email);
  errors.full_name = validateRequired(form.full_name, 'Полное имя');

  return Object.fromEntries(
    Object.entries(errors).filter(([_, value]) => value !== '')
  );
};
