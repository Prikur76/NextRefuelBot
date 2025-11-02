import React, { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  TextField,
  Button,
  Stack,
  Divider,
  Box,
  CircularProgress,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import { fetchZones, fetchRegions, createZone, createRegion, deleteZone, deleteRegion } from '../../services/api';
import { useApi } from '../../hooks/useApi';
import ConfirmDialog from '../common/ConfirmDialog';

export default function ZoneRegionList({ showSnackbar }) {
  const [zoneName, setZoneName] = useState('');
  const [regionName, setRegionName] = useState('');
  const [selectedZoneId, setSelectedZoneId] = useState('');
  const [deleteConfirm, setDeleteConfirm] = useState({ open: false, type: '', item: null });

  const { data: zonesData, loading: zonesLoading, execute: loadZones } = useApi(fetchZones);
  const { data: regionsData, loading: regionsLoading, execute: loadRegions } = useApi(fetchRegions);

  const zones = zonesData || [];
  const regions = regionsData || [];

  useEffect(() => {
    loadZones();
    loadRegions();
  }, [loadZones, loadRegions]);

  const handleAddZone = async () => {
    if (!zoneName.trim()) {
      showSnackbar('Введите название зоны', 'warning');
      return;
    }

    try {
      await createZone({ name: zoneName.trim() });
      setZoneName('');
      await loadZones();
      showSnackbar('Зона успешно создана', 'success');
    } catch (err) {
      console.error(err);
      showSnackbar('Ошибка создания зоны', 'error');
    }
  };

  const handleAddRegion = async () => {
    if (!regionName.trim()) {
      showSnackbar('Введите название региона', 'warning');
      return;
    }

    try {
      await createRegion({
        name: regionName.trim(),
        zone_id: selectedZoneId || null
      });
      setRegionName('');
      setSelectedZoneId('');
      await loadRegions();
      showSnackbar('Регион успешно создан', 'success');
    } catch (err) {
      console.error(err);
      showSnackbar('Ошибка создания региона', 'error');
    }
  };

  const handleDeleteClick = (type, item) => {
    setDeleteConfirm({ open: true, type, item });
  };

  const handleDeleteConfirm = async () => {
    try {
      if (deleteConfirm.type === 'zone') {
        await deleteZone(deleteConfirm.item.id);
        showSnackbar('Зона удалена', 'success');
      } else {
        await deleteRegion(deleteConfirm.item.id);
        showSnackbar('Регион удален', 'success');
      }
      await loadZones();
      await loadRegions();
    } catch (err) {
      console.error(err);
      showSnackbar('Ошибка удаления', 'error');
    } finally {
      setDeleteConfirm({ open: false, type: '', item: null });
    }
  };

  const getZoneName = (zoneId) => {
    const zone = zones.find(z => z.id === zoneId);
    return zone ? zone.name : '—';
  };

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" gutterBottom>
        Управление зонами и регионами
      </Typography>

      {/* Форма добавления зоны */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="subtitle1" gutterBottom>
          Добавить зону
        </Typography>
        <Stack direction="row" spacing={2} alignItems="flex-start">
          <TextField
            label="Название зоны"
            value={zoneName}
            onChange={e => setZoneName(e.target.value)}
            sx={{ minWidth: 300 }}
            placeholder="Введите название зоны..."
          />
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={handleAddZone}
            disabled={!zoneName.trim()}
          >
            Добавить зону
          </Button>
        </Stack>
      </Box>

      {/* Форма добавления региона */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="subtitle1" gutterBottom>
          Добавить регион
        </Typography>
        <Stack direction="row" spacing={2} alignItems="flex-start">
          <TextField
            label="Название региона"
            value={regionName}
            onChange={e => setRegionName(e.target.value)}
            sx={{ minWidth: 300 }}
            placeholder="Введите название региона..."
          />
          <TextField
            select
            label="Привязать к зоне"
            value={selectedZoneId}
            onChange={e => setSelectedZoneId(e.target.value)}
            sx={{ minWidth: 200 }}
          >
            <MenuItem value="">— Не выбрано —</MenuItem>
            {zones.map(zone => (
              <MenuItem key={zone.id} value={zone.id}>
                {zone.name}
              </MenuItem>
            ))}
          </TextField>
          <Button
            variant="contained"
            color="secondary"
            startIcon={<AddIcon />}
            onClick={handleAddRegion}
            disabled={!regionName.trim()}
          >
            Добавить регион
          </Button>
        </Stack>
      </Box>

      <Divider sx={{ my: 3 }} />

      {/* Список зон */}
      <Box sx={{ mb: 4 }}>
        <Typography variant="subtitle1" gutterBottom>
          Список зон {zonesLoading && <CircularProgress size={16} sx={{ ml: 1 }} />}
        </Typography>
        <Table size="small" sx={{ minWidth: 400 }}>
          <TableHead>
            <TableRow>
              <TableCell><strong>ID</strong></TableCell>
              <TableCell><strong>Название</strong></TableCell>
              <TableCell><strong>Действия</strong></TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {zones.map(zone => (
              <TableRow key={zone.id} hover>
                <TableCell>{zone.id}</TableCell>
                <TableCell>
                  <Typography variant="body1" fontWeight="medium">
                    {zone.name}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Button
                    color="error"
                    size="small"
                    onClick={() => handleDeleteClick('zone', zone)}
                  >
                    Удалить
                  </Button>
                </TableCell>
              </TableRow>
            ))}
            {zones.length === 0 && !zonesLoading && (
              <TableRow>
                <TableCell colSpan={3} align="center" sx={{ py: 3 }}>
                  <Typography color="text.secondary">
                    Нет созданных зон
                  </Typography>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </Box>

      <Divider sx={{ my: 3 }} />

      {/* Список регионов */}
      <Box>
        <Typography variant="subtitle1" gutterBottom>
          Список регионов {regionsLoading && <CircularProgress size={16} sx={{ ml: 1 }} />}
        </Typography>
        <Table size="small" sx={{ minWidth: 600 }}>
          <TableHead>
            <TableRow>
              <TableCell><strong>ID</strong></TableCell>
              <TableCell><strong>Название</strong></TableCell>
              <TableCell><strong>Зона</strong></TableCell>
              <TableCell><strong>Действия</strong></TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {regions.map(region => (
              <TableRow key={region.id} hover>
                <TableCell>{region.id}</TableCell>
                <TableCell>
                  <Typography variant="body1" fontWeight="medium">
                    {region.name}
                  </Typography>
                </TableCell>
                <TableCell>{getZoneName(region.zone_id)}</TableCell>
                <TableCell>
                  <Button
                    color="error"
                    size="small"
                    onClick={() => handleDeleteClick('region', region)}
                  >
                    Удалить
                  </Button>
                </TableCell>
              </TableRow>
            ))}
            {regions.length === 0 && !regionsLoading && (
              <TableRow>
                <TableCell colSpan={4} align="center" sx={{ py: 3 }}>
                  <Typography color="text.secondary">
                    Нет созданных регионов
                  </Typography>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </Box>

      <ConfirmDialog
        open={deleteConfirm.open}
        title={`Удаление ${deleteConfirm.type === 'zone' ? 'зоны' : 'региона'}`}
        message={`Вы уверены, что хотите удалить ${deleteConfirm.type === 'zone' ? 'зону' : 'регион'} "${deleteConfirm.item?.name}"?`}
        onConfirm={handleDeleteConfirm}
        onCancel={() => setDeleteConfirm({ open: false, type: '', item: null })}
      />
    </Paper>
  );
}
