# Frontend - Hệ thống Dự báo Nhu cầu

Giao diện người dùng hiện đại cho hệ thống dự báo nhu cầu, được xây dựng với React, Material-UI và các công nghệ frontend tiên tiến.

## 🚀 Tính năng chính

### 📊 Dashboard
- KPI tổng quan với biểu đồ trực quan
- Xu hướng dự báo vs thực tế
- Phân bố mô hình theo loại
- Hoạt động gần đây và cảnh báo

### 📁 Quản lý dữ liệu
- Upload file CSV/Excel với drag & drop
- Xem trước dữ liệu trước khi tải lên
- Lịch sử tải dữ liệu
- Quản lý và xóa dữ liệu

### 📈 Phân tích dữ liệu
- Thống kê mô tả chi tiết
- Biểu đồ phân tích xu hướng
- Phân tích mùa vụ và tương quan
- Phân khúc sản phẩm

### 🔮 Dự báo nhu cầu
- Chọn và cấu hình mô hình
- Chạy dự báo với tham số tùy chỉnh
- Xem kết quả dự báo trực quan
- So sánh hiệu suất mô hình

### 🤖 Quản lý mô hình
- Danh sách mô hình với trạng thái
- Hiệu suất và metrics chi tiết
- Triển khai real-time
- Version control và lịch sử

### 📋 Báo cáo & Xuất dữ liệu
- Tạo báo cáo tùy chỉnh
- Xuất PDF/Excel
- Dashboard tùy chỉnh
- Gửi báo cáo định kỳ

## 🛠️ Công nghệ sử dụng

- **React 18** - UI Framework
- **Material-UI 5** - Component Library
- **React Router 6** - Routing
- **React Query** - Data Fetching & Caching
- **Recharts** - Chart Library
- **React Dropzone** - File Upload
- **React Hook Form** - Form Management
- **Framer Motion** - Animations
- **Notistack** - Notifications

## 📦 Cài đặt

### Yêu cầu hệ thống
- Node.js 16+ 
- npm hoặc yarn

### Cài đặt dependencies
```bash
cd frontend
npm install
```

### Chạy development server
```bash
npm start
```

Ứng dụng sẽ chạy tại `http://localhost:3000`

### Build production
```bash
npm run build
```

## 🏗️ Cấu trúc dự án

```
frontend/
├── public/
│   ├── index.html
│   └── favicon.ico
├── src/
│   ├── components/
│   │   ├── layout/
│   │   │   ├── MainLayout.jsx
│   │   │   └── Sidebar.jsx
│   │   ├── common/
│   │   │   ├── KPICard.jsx
│   │   │   ├── DataTable.jsx
│   │   │   └── Chart.jsx
│   │   └── forms/
│   │       ├── ModelConfig.jsx
│   │       └── DataUpload.jsx
│   ├── pages/
│   │   ├── Dashboard/
│   │   ├── DataManagement/
│   │   ├── DataAnalysis/
│   │   ├── Forecasting/
│   │   ├── ModelManagement/
│   │   ├── Reports/
│   │   ├── Admin/
│   │   └── Help/
│   ├── hooks/
│   │   ├── useApi.js
│   │   └── useLocalStorage.js
│   ├── services/
│   │   ├── api.js
│   │   └── auth.js
│   ├── utils/
│   │   ├── formatters.js
│   │   └── validators.js
│   ├── theme/
│   │   └── theme.js
│   ├── App.jsx
│   └── index.js
├── package.json
└── README.md
```

## 🎨 Design System

### Màu sắc
- **Primary**: #2196F3 (Xanh dương chuyên nghiệp)
- **Secondary**: #FF9800 (Cam năng động)
- **Success**: #4CAF50 (Xanh lá)
- **Warning**: #FFC107 (Vàng)
- **Error**: #F44336 (Đỏ)

### Typography
- **Font**: Inter, Roboto, Helvetica, Arial
- **Headings**: 700 weight cho h1-h3, 600 cho h4-h6
- **Body**: 400 weight, 1.6 line height

### Spacing
- **xs**: 4px
- **sm**: 8px
- **md**: 16px
- **lg**: 24px
- **xl**: 32px

## 📱 Responsive Design

Ứng dụng được thiết kế responsive với các breakpoints:
- **xs**: 0px - 600px (Mobile)
- **sm**: 600px - 960px (Tablet)
- **md**: 960px - 1280px (Desktop)
- **lg**: 1280px - 1920px (Large Desktop)
- **xl**: 1920px+ (Extra Large)

## ♿ Accessibility

- ARIA labels cho tất cả interactive elements
- Keyboard navigation support
- High contrast mode
- Screen reader compatibility
- Focus indicators rõ ràng

## 🧪 Testing

### Unit Tests
```bash
npm test
```

### E2E Tests
```bash
npm run test:e2e
```

### Coverage
```bash
npm run test:coverage
```

## 🚀 Deployment

### Build Production
```bash
npm run build
```

### Docker
```bash
docker build -t demand-forecast-frontend .
docker run -p 3000:3000 demand-forecast-frontend
```

### Environment Variables
```bash
REACT_APP_API_URL=http://localhost:8000
REACT_APP_ENVIRONMENT=development
```

## 📊 Performance

### Optimization Features
- Code splitting với React.lazy()
- React Query cho caching
- Virtual scrolling cho large tables
- Lazy loading cho images
- Bundle optimization

### Monitoring
- Core Web Vitals tracking
- Error tracking với Sentry
- Performance monitoring

## 🔒 Security

- Input validation
- XSS prevention
- CSRF protection
- Secure file upload
- JWT token management

## 🤝 Contributing

1. Fork dự án
2. Tạo feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Mở Pull Request

## 📝 Scripts

```bash
# Development
npm start          # Chạy development server
npm run build      # Build production
npm test           # Chạy tests
npm run eject      # Eject từ Create React App

# Linting
npm run lint       # ESLint
npm run lint:fix   # ESLint với auto-fix

# Testing
npm test           # Unit tests
npm run test:watch # Tests với watch mode
npm run test:coverage # Tests với coverage
```

## 🐛 Troubleshooting

### Common Issues

**Port 3000 đã được sử dụng**
```bash
# Sử dụng port khác
PORT=3001 npm start
```

**Node modules issues**
```bash
# Xóa node_modules và cài lại
rm -rf node_modules package-lock.json
npm install
```

**Build errors**
```bash
# Clear cache
npm run build -- --reset-cache
```

## 📞 Support

- **Email**: support@demandforecast.com
- **Documentation**: [docs.demandforecast.com](https://docs.demandforecast.com)
- **Issues**: [GitHub Issues](https://github.com/demandforecast/frontend/issues)

## 📄 License

Dự án này được cấp phép theo MIT License - xem file [LICENSE](LICENSE) để biết thêm chi tiết.

## 🙏 Acknowledgments

- Material-UI team cho component library tuyệt vời
- React team cho framework mạnh mẽ
- Cộng đồng open source cho các thư viện hỗ trợ
