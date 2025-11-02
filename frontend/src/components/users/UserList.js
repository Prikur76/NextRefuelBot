import React, { useState, useMemo } from 'react';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TableContainer,
  Paper,
  IconButton,
  CircularProgress,
  Typography,
  Tooltip,
  TextField,
  Box,
  TablePagination,
} from '@mui/material';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import SearchIcon from '@mui/icons-material/Search';
import { useApi } from '../../hooks/useApi';
import { fetchUsers, deleteUser } from '../../services/api';
import ConfirmDialog from '../common/ConfirmDialog';

export default React.memo(function UserList({ onEdit, showSnackbar }) {
  const [searchTerm, setSearchTerm] = useState('');
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);
  const [deleteConfirm, setDeleteConfirm] = useState({ open: false, user: null });

  const { data: usersData, loading, error, execute: loadUsers } = useApi(fetchUsers);

  const users = usersData || [];

  const filteredUsers = useMemo(() => {
    if (!searchTerm) return users;

    const term = searchTerm.toLowerCase();
    return users.filter(user =>
      user.full_name?.toLowerCase().includes(term) ||
      user.username?.toLowerCase().includes(term) ||
      user.role?.toLowerCase().includes(term) ||
      user.telegram_id?.toString().includes(term)
    );
  }, [users, searchTerm]);

  const paginatedUsers = useMemo(() => {
    const startIndex = page * rowsPerPage;
    return filteredUsers.slice(startIndex, startIndex + rowsPerPage);
  }, [filteredUsers, page, rowsPerPage]);

  const handleDeleteClick = (user) => {
    setDeleteConfirm({ open: true, user });
  };

  const handleDeleteConfirm = async () => {
    try {
      await deleteUser(deleteConfirm.user.id);
      await loadUsers();
      showSnackbar('Пользователь удален', 'success');
    } catch (err) {
      console.error(err);
      showSnackbar('Ошибка удаления пользователя', 'error');
    } finally {
      setDeleteConfirm({ open: false, user: null });
    }
  };

  const handleChangePage = (event, newPage) => {
    setPage(newPage);
  };

  const handleChangeRowsPerPage = (event) => {
    setRowsPerPage(parseInt(event.target.value, 10));
    setPage(0);
  };

  if (loading && !usersData) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight={200}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Typography color="error" align="center">
        Ошибка загрузки пользователей
      </Typography>
    );
  }

  return (
    <>
      <Box sx={{ mb: 3 }}>
        <TextField
          fullWidth
          label="Поиск пользователей"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          InputProps={{
            startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />,
          }}
          placeholder="Поиск по имени, username, роли или Telegram ID..."
        />
      </Box>

      <TableContainer component={Paper} elevation={2}>
        <Table>
          <TableHead>
            <TableRow sx={{ backgroundColor: 'primary.light', '& th': { color: 'white', fontWeight: 'bold' } }}>
              <TableCell>ID</TableCell>
              <TableCell>Telegram ID</TableCell>
              <TableCell>Имя</TableCell>
              <TableCell>Роль</TableCell>
              <TableCell>Email</TableCell>
              <TableCell align="center">Действия</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {paginatedUsers.map((user) => (
              <TableRow key={user.id} hover>
                <TableCell>{user.id}</TableCell>
                <TableCell>{user.telegram_id}</TableCell>
                <TableCell>
                  <Box>
                    <Typography variant="subtitle2">{user.full_name}</Typography>
                    <Typography variant="body2" color="text.secondary">
                      @{user.username}
                    </Typography>
                  </Box>
                </TableCell>
                <TableCell>
                  <Typography
                    variant="body2"
                    sx={{
                      px: 1,
                      py: 0.5,
                      borderRadius: 1,
                      backgroundColor: 'primary.light',
                      color: 'white',
                      display: 'inline-block'
                    }}
                  >
                    {user.role}
                  </Typography>
                </TableCell>
                <TableCell>{user.email || '—'}</TableCell>
                <TableCell align="center">
                  <Tooltip title="Редактировать">
                    <IconButton onClick={() => onEdit(user)} color="primary">
                      <EditIcon />
                    </IconButton>
                  </Tooltip>
                  <Tooltip title="Удалить">
                    <IconButton onClick={() => handleDeleteClick(user)} color="error">
                      <DeleteIcon />
                    </IconButton>
                  </Tooltip>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>

        {filteredUsers.length === 0 && (
          <Box sx={{ p: 4, textAlign: 'center' }}>
            <Typography color="text.secondary">
              {searchTerm ? 'Пользователи не найдены' : 'Нет пользователей'}
            </Typography>
          </Box>
        )}
      </TableContainer>

      <TablePagination
        rowsPerPageOptions={[5, 10, 25, 50]}
        component="div"
        count={filteredUsers.length}
        rowsPerPage={rowsPerPage}
        page={page}
        onPageChange={handleChangePage}
        onRowsPerPageChange={handleChangeRowsPerPage}
        labelRowsPerPage="Строк на странице:"
        labelDisplayedRows={({ from, to, count }) =>
          `${from}-${to} из ${count !== -1 ? count : `больше чем ${to}`}`
        }
      />

      <ConfirmDialog
        open={deleteConfirm.open}
        title="Удаление пользователя"
        message={`Вы уверены, что хотите удалить пользователя "${deleteConfirm.user?.full_name}"?`}
        onConfirm={handleDeleteConfirm}
        onCancel={() => setDeleteConfirm({ open: false, user: null })}
      />
    </>
  );
});
