import React from 'react';
import {
  Box,
  Typography,
  Grid,
  Card,
  CardContent
} from '@mui/material';
import {
  CloudUpload as CloudUploadIcon
} from '@mui/icons-material';

const DataManagement = () => {
  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom sx={{ mb: 3 }}>
        <CloudUploadIcon sx={{ mr: 1, verticalAlign: 'middle' }} />
        Quản lý dữ liệu
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Tải và quản lý dữ liệu
              </Typography>
              <Typography variant="body1" color="text.secondary">
                Tính năng quản lý dữ liệu sẽ được phát triển sau.
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  );
};

export default DataManagement;

