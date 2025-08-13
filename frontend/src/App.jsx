import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from '@mui/material/styles';
import { CssBaseline } from '@mui/material';
import { QueryClient, QueryClientProvider } from 'react-query';
import { SnackbarProvider } from 'notistack';

import { theme } from './theme/theme';
import MainLayout from './components/layout/MainLayout';
import Dashboard from './pages/Dashboard/Dashboard';
import DataManagement from './pages/DataManagement/DataManagement';
import DemandForecasting from './pages/DemandForecasting/DemandForecasting';

// Create a client for React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

const App = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <SnackbarProvider
          maxSnack={3}
          anchorOrigin={{
            vertical: 'top',
            horizontal: 'right',
          }}
        >
          <Router>
            <MainLayout>
              <Routes>
                <Route path="/" element={<Navigate to="/dashboard" replace />} />
                <Route path="/dashboard" element={<Dashboard />} />
                <Route path="/data-management" element={<DataManagement />} />
                <Route path="/demand-forecasting" element={<DemandForecasting />} />
                
                {/* Placeholder routes for other modules */}
                <Route path="/data-analysis" element={<div>Phân tích dữ liệu</div>} />
                <Route path="/forecasting" element={<div>Dự báo nhu cầu</div>} />
                <Route path="/model-management" element={<div>Quản lý mô hình</div>} />
                <Route path="/reports" element={<div>Báo cáo & Xuất dữ liệu</div>} />
                <Route path="/admin" element={<div>Quản trị hệ thống</div>} />
                <Route path="/help" element={<div>Trợ giúp</div>} />
                
                {/* 404 route */}
                <Route path="*" element={<div>404 - Không tìm thấy trang</div>} />
              </Routes>
            </MainLayout>
          </Router>
        </SnackbarProvider>
      </ThemeProvider>
    </QueryClientProvider>
  );
};

export default App;

