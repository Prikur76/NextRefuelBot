import React from 'react';
import { Snackbar, Alert } from '@mui/material';

export default function CustomSnackbar({ 
  open, 
  message, 
  severity = 'info', 
  onClose,
  autoHideDuration = 6000 
}) {
  return (
    <Snackbar
      open={open}
      autoHideDuration={autoHideDuration}
      onClose={onClose}
      anchorOrigin={{ vertical: 'bottom', horizontal: 'left' }}
    >
      <Alert onClose={onClose} severity={severity} sx={{ width: '100%' }}>
        {message}
      </Alert>
    </Snackbar>
  );
}
