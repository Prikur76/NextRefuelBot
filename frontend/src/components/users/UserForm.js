import React, { useEffect, useState } from 'react';
import {
  TextField,
  MenuItem,
  Button,
  Stack,
  Paper,
  Typography,
  CircularProgress,
  Alert,
} from '@mui/material';
import SaveIcon from '@mui/icons-material/Save';
import CancelIcon from '@mui/icons-material/Cancel';
import ConfirmDialog from '../common/ConfirmDialog'; // Общий компонент
import { createUser, updateUser, fetchZones, fetchRegions } from '../../services/api';
import { useApi } from '../../hooks/useApi';
import { validateForm as validateFormData } from '../../utils/validators';

const roles = [
  { value: 'main', label: 'Главный администратор' },
  { value: 'zonal', label: 'Зональный администратор' },
  { value: 'regional', label: 'Региональный администратор' },
  { value: 'staff', label: 'Сотрудник' },
];

export default React.memo(function UserForm({ initial, onSaved, onCancel, showSnackbar }) {
  const [form, setForm] = useState({
    telegram_id: '',
    username: '',
    full_name: '',
    role: 'staff',
    zone_id: '',
    region_id: '',
    email: '',
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const { data: zonesData, execute: loadZones } = useApi(fetchZones);
  const { data: regionsData, execute: loadRegions } = useApi(fetchRegions);

  const zones = zonesData || [];
  const regions = regionsData || [];

  useEffect(() => {
    if (initial) {
      setForm((prev) => ({ ...prev, ...initial }));
    }
  }, [initial]);

  useEffect(() => {
    loadZones();
    loadRegions();
  }, [loadZones, loadRegions]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
    // Очищаем ошибку при изменении поля
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const validationErrors = validateFormData(form);
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      showSnackbar('Исправьте ошибки в форме', 'error');
      return;
    }

    setLoading(true);
    try {
      if (initial?.id) {
        await updateUser(initial.id, form);
      } else {
        await createUser(form);
      }
      onSaved();
    } catch (err) {
      console.error(err);
      const errorMessage = err.response?.data?.detail || 'Ошибка сохранения';
      showSnackbar(errorMessage, 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" sx={{ mb: 2 }}>
        {initial?.id ? 'Редактировать пользователя' : 'Создать пользователя'}
      </Typography>

      {Object.keys(errors).length > 0 && (
        <Alert severity="error" sx={{ mb: 2 }}>
          Проверьте правильность заполнения формы
        </Alert>
      )}

      <form onSubmit={handleSubmit}>
        <Stack spacing={3}>
          <TextField
            label="Telegram ID *"
            name="telegram_id"
            value={form.telegram_id}
            onChange={handleChange}
            error={!!errors.telegram_id}
            helperText={errors.telegram_id || "Только цифры, без @"}
            required
            disabled={loading}
          />

          <TextField
            label="Полное имя *"
            name="full_name"
            value={form.full_name}
            onChange={handleChange}
            error={!!errors.full_name}
            helperText={errors.full_name}
            required
            disabled={loading}
          />

          <TextField
            label="Username"
            name="username"
            value={form.username}
            onChange={handleChange}
            placeholder="Без @"
            disabled={loading}
          />

          <TextField
            select
            label="Роль"
            name="role"
            value={form.role}
            onChange={handleChange}
            disabled={loading}
          >
            {roles.map((role) => (
              <MenuItem key={role.value} value={role.value}>
                {role.label}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            select
            label="Зона"
            name="zone_id"
            value={form.zone_id}
            onChange={handleChange}
            disabled={loading}
          >
            <MenuItem value="">— Не выбрано —</MenuItem>
            {zones.map((zone) => (
              <MenuItem key={zone.id} value={zone.id}>
                {zone.name}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            select
            label="Регион"
            name="region_id"
            value={form.region_id}
            onChange={handleChange}
            disabled={loading}
          >
            <MenuItem value="">— Не выбрано —</MenuItem>
            {regions.map((region) => (
              <MenuItem key={region.id} value={region.id}>
                {region.name}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            label="Email"
            name="email"
            type="email"
            value={form.email}
            onChange={handleChange}
            error={!!errors.email}
            helperText={errors.email}
            disabled={loading}
          />

          <Stack direction="row" spacing={2} justifyContent="flex-end">
            <Button
              type="submit"
              variant="contained"
              startIcon={loading ? <CircularProgress size={20} /> : <SaveIcon />}
              disabled={loading}
            >
              {loading ? 'Сохранение...' : 'Сохранить'}
            </Button>
            <Button
              variant="outlined"
              startIcon={<CancelIcon />}
              onClick={onCancel}
              disabled={loading}
            >
              Отмена
            </Button>
          </Stack>
        </Stack>
      </form>
    </Paper>
  );
});
