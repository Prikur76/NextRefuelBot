// src/App.js

import React, { useState, useCallback } from 'react';
import {
  AppBar,
  Toolbar,
  Typography,
  Container,
  Button,
  Box,
  Paper,
  Divider,
  IconButton,
  Tooltip,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import DarkModeIcon from '@mui/icons-material/DarkMode';
import LightModeIcon from '@mui/icons-material/LightMode';
import ExitToAppIcon from '@mui/icons-material/ExitToApp';

// ✅ Исправленные пути:
import UserList from './components/users/UserList';              // Было: ./components/UserList
import UserForm from './components/users/UserForm';              // Было: ./components/UserForm
import LoginPage from './components/common/LoginPage';           // Было: ./components/LoginPage
import ZoneRegionList from './components/zones/ZoneRegionList';  // Было: ./components/ZoneRegionList
import CustomSnackbar from './components/common/Snackbar';       // Было: ./components/Snackbar

import { useAuth } from './hooks/useAuth';

export default function App({ toggleTheme, currentTheme }) {
  const [editing, setEditing] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [snackbar, setSnackbar] = useState({
    open: false,
    message: '',
    severity: 'info'
  });

  const { isAuthenticated } = useAuth();

  const showSnackbar = useCallback((message, severity = 'info') => {
    setSnackbar({ open: true, message, severity });
  }, []);

  const handleCloseSnackbar = useCallback(() => {
    setSnackbar(prev => ({ ...prev, open: false }));
  }, []);

  const handleSaved = useCallback(() => {
    setEditing(null);
    setRefreshKey((k) => k + 1);
    showSnackbar(
      editing?.id ? 'Пользователь обновлен' : 'Пользователь создан',
      'success'
    );
  }, [editing, showSnackbar]);

  const handleLogout = useCallback(() => {
    localStorage.removeItem('access_token');
    showSnackbar('Вы вышли из системы', 'info');
    setTimeout(() => window.location.reload(), 1000);
  }, [showSnackbar]);

  if (!isAuthenticated) {
    return <LoginPage onLogin={() => window.location.reload()} />;
  }

  return (
    <>
      <AppBar position="static" sx={{ mb: 4 }}>
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            NextRefuel — Панель управления
          </Typography>
          <Tooltip title="Сменить тему">
            <IconButton color="inherit" onClick={toggleTheme}>
              {currentTheme === 'light' ? <DarkModeIcon /> : <LightModeIcon />}
            </IconButton>
          </Tooltip>
          <Tooltip title="Выйти">
            <IconButton color="inherit" onClick={handleLogout}>
              <ExitToAppIcon />
            </IconButton>
          </Tooltip>
          <Button
            color="inherit"
            startIcon={<AddIcon />}
            sx={{ ml: 2 }}
            onClick={() => setEditing({})}
          >
            Создать
          </Button>
        </Toolbar>
      </AppBar>

      <Container maxWidth="lg">
        <Paper sx={{ p: 3, mb: 3 }}>
          <UserList
            onEdit={setEditing}
            key={refreshKey}
            showSnackbar={showSnackbar}
          />
        </Paper>

        {editing && (
          <Box sx={{ mt: 4 }}>
            <Divider sx={{ mb: 2 }} />
            <UserForm
              initial={editing}
              onSaved={handleSaved}
              onCancel={() => setEditing(null)}
              showSnackbar={showSnackbar}
            />
          </Box>
        )}

        <Paper sx={{ p: 3, mt: 4 }}>
          <ZoneRegionList showSnackbar={showSnackbar} />
        </Paper>
      </Container>

      <CustomSnackbar
        open={snackbar.open}
        message={snackbar.message}
        severity={snackbar.severity}
        onClose={handleCloseSnackbar}
      />
    </>
  );
}
