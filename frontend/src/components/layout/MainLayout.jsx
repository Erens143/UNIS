import React, { useState } from 'react';
import {
  Box,
  Drawer,
  AppBar,
  Toolbar,
  List,
  Typography,
  Divider,
  IconButton,
  Badge,
  Avatar,
  Menu,
  MenuItem,
  useTheme,
  useMediaQuery,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Dashboard,
  CloudUpload,
  Analytics,
  TrendingUp,
  ModelTraining,
  Assessment,
  Settings,
  Help,
  Notifications,
  Search,
  AccountCircle,
  ChevronLeft,
} from '@mui/icons-material';
import { styled } from '@mui/material/styles';
import { useNavigate, useLocation } from 'react-router-dom';

// Styled components
const drawerWidth = 280;

const Main = styled('main', { shouldForwardProp: (prop) => prop !== 'open' })(
  ({ theme, open }) => ({
    flexGrow: 1,
    padding: theme.spacing(3),
    transition: theme.transitions.create('margin', {
      easing: theme.transitions.easing.sharp,
      duration: theme.transitions.duration.leavingScreen,
    }),
    marginLeft: `-${drawerWidth}px`,
    ...(open && {
      transition: theme.transitions.create('margin', {
        easing: theme.transitions.easing.easeOut,
        duration: theme.transitions.duration.enteringScreen,
      }),
      marginLeft: 0,
    }),
  }),
);

const DrawerHeader = styled('div')(({ theme }) => ({
  display: 'flex',
  alignItems: 'center',
  padding: theme.spacing(0, 1),
  ...theme.mixins.toolbar,
  justifyContent: 'flex-end',
}));

// Navigation items
const navigationItems = [
  {
    title: 'Dashboard',
    path: '/dashboard',
    icon: <Dashboard />,
    description: 'Tổng quan hệ thống',
  },
  {
    title: 'Quản lý dữ liệu',
    path: '/data-management',
    icon: <CloudUpload />,
    description: 'Tải và quản lý dữ liệu',
  },
  {
    title: 'Phân tích dữ liệu',
    path: '/data-analysis',
    icon: <Analytics />,
    description: 'Thống kê và biểu đồ',
  },
  {
    title: 'Dự báo nhu cầu',
    path: '/demand-forecasting',
    icon: <TrendingUp />,
    description: 'Chạy mô hình dự báo',
  },
  {
    title: 'Quản lý mô hình',
    path: '/model-management',
    icon: <ModelTraining />,
    description: 'Quản lý và triển khai mô hình',
  },
  {
    title: 'Báo cáo & Xuất dữ liệu',
    path: '/reports',
    icon: <Assessment />,
    description: 'Tạo báo cáo và xuất dữ liệu',
  },
  {
    title: 'Quản trị hệ thống',
    path: '/admin',
    icon: <Settings />,
    description: 'Cấu hình và quản lý hệ thống',
  },
  {
    title: 'Trợ giúp',
    path: '/help',
    icon: <Help />,
    description: 'Hướng dẫn và hỗ trợ',
  },
];

const MainLayout = ({ children }) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('md'));
  const [open, setOpen] = useState(!isMobile);
  const [anchorEl, setAnchorEl] = useState(null);
  const navigate = useNavigate();
  const location = useLocation();

  const handleDrawerToggle = () => {
    setOpen(!open);
  };

  const handleProfileMenuOpen = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleProfileMenuClose = () => {
    setAnchorEl(null);
  };

  const handleNavigation = (path) => {
    navigate(path);
    if (isMobile) {
      setOpen(false);
    }
  };

  const isActiveRoute = (path) => {
    return location.pathname === path || location.pathname.startsWith(path + '/');
  };

  return (
    <Box sx={{ display: 'flex' }}>
      {/* App Bar */}
      <AppBar
        position="fixed"
        sx={{
          width: { md: `calc(100% - ${drawerWidth}px)` },
          ml: { md: `${drawerWidth}px` },
          backgroundColor: 'background.paper',
          color: 'text.primary',
          boxShadow: '0 1px 3px 0 rgba(0, 0, 0, 0.1)',
          zIndex: theme.zIndex.drawer + 1,
        }}
      >
        <Toolbar>
          <IconButton
            color="inherit"
            aria-label="open drawer"
            edge="start"
            onClick={handleDrawerToggle}
            sx={{ mr: 2, display: { md: 'none' } }}
          >
            <MenuIcon />
          </IconButton>

          {/* Search Bar */}
          <Box sx={{ flexGrow: 1, display: 'flex', alignItems: 'center' }}>
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                backgroundColor: 'grey.100',
                borderRadius: 2,
                px: 2,
                py: 1,
                maxWidth: 400,
                width: '100%',
              }}
            >
              <Search sx={{ color: 'grey.500', mr: 1 }} />
              <Typography variant="body2" color="text.secondary">
                Tìm kiếm dữ liệu, mô hình, báo cáo...
              </Typography>
            </Box>
          </Box>

          {/* Right side actions */}
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            {/* Notifications */}
            <IconButton color="inherit">
              <Badge badgeContent={4} color="error">
                <Notifications />
              </Badge>
            </IconButton>

            {/* User Profile */}
            <IconButton
              onClick={handleProfileMenuOpen}
              sx={{ ml: 1 }}
            >
              <Avatar sx={{ width: 32, height: 32 }}>
                <AccountCircle />
              </Avatar>
            </IconButton>
          </Box>
        </Toolbar>
      </AppBar>

      {/* Sidebar */}
      <Drawer
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: drawerWidth,
            boxSizing: 'border-box',
            backgroundColor: 'background.sidebar',
            color: 'text.inverse',
            overflow: 'hidden',
          },
        }}
        variant={isMobile ? 'temporary' : 'persistent'}
        anchor="left"
        open={open}
        onClose={handleDrawerToggle}
      >
        <DrawerHeader>
          <Box sx={{ display: 'flex', alignItems: 'center', width: '100%' }}>
                         <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 700 }}>
               DEFO
             </Typography>
            <IconButton onClick={handleDrawerToggle} sx={{ color: 'inherit' }}>
              <ChevronLeft />
            </IconButton>
          </Box>
        </DrawerHeader>

        <Divider sx={{ backgroundColor: 'grey.700' }} />

        {/* Navigation List */}
        <List sx={{ pt: 1 }}>
          {navigationItems.map((item) => (
            <Box key={item.path}>
              <Box
                onClick={() => handleNavigation(item.path)}
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  px: 3,
                  py: 2,
                  cursor: 'pointer',
                  backgroundColor: isActiveRoute(item.path) ? 'primary.main' : 'transparent',
                  color: isActiveRoute(item.path) ? 'primary.contrastText' : 'inherit',
                  '&:hover': {
                    backgroundColor: isActiveRoute(item.path) 
                      ? 'primary.dark' 
                      : 'rgba(255, 255, 255, 0.08)',
                  },
                  transition: 'all 0.2s ease-in-out',
                }}
              >
                <Box sx={{ mr: 2, opacity: 0.8 }}>
                  {item.icon}
                </Box>
                <Box sx={{ flexGrow: 1 }}>
                                     <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                     {item.title}
                   </Typography>
                </Box>
              </Box>
            </Box>
          ))}
        </List>

        {/* Footer */}
        <Box sx={{ mt: 'auto', p: 2 }}>
          <Divider sx={{ backgroundColor: 'grey.700', mb: 2 }} />
          <Typography variant="caption" sx={{ opacity: 0.6 }}>
            Version 1.0.0
          </Typography>
        </Box>
      </Drawer>

      {/* Main Content */}
      <Main open={open}>
        <DrawerHeader />
        <Box sx={{ minHeight: 'calc(100vh - 64px)' }}>
          {children}
        </Box>
      </Main>

      {/* Profile Menu */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleProfileMenuClose}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'right',
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'right',
        }}
      >
        <MenuItem onClick={handleProfileMenuClose}>
          <AccountCircle sx={{ mr: 1 }} />
          Hồ sơ cá nhân
        </MenuItem>
        <MenuItem onClick={handleProfileMenuClose}>
          Cài đặt
        </MenuItem>
        <Divider />
        <MenuItem onClick={handleProfileMenuClose}>
          Đăng xuất
        </MenuItem>
      </Menu>
    </Box>
  );
};

export default MainLayout;

