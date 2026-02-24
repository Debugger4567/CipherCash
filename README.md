# CipherCash - Advanced Crypto Dashboard

A modern, responsive cryptocurrency dashboard with cinema-quality animations and professional UI components.

## 🚀 Quick Start

### Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

**Access Points:**
- 🏠 Landing Page: `http://localhost:5174/`
- 🔐 Authentication: `http://localhost:5174/auth`
- 📊 Dashboard: `http://localhost:5174/dashboard` (after login)
- 🔊 Sound Test: `http://localhost:5174/sound-test`

## 📊 Dashboard Features

### ✨ Visual Components
- **Waves Background** - Interactive silver wave grid with mouse tracking
- **Balance Hero** - Large balance display with GradientText shimmer animation
- **Activity Graph** - 30-day transaction chart with Recharts
- **Transaction List** - Animated recent transactions with staggered entrance
- **Contact List** - Quick send contacts with last transaction info
- **Navigation** - Sticky navbar with user dropdown

### 🎬 Animations
- Staggered page load timeline (gsap)
- CountUp number animations
- GradientText shimmer effect
- AnimatedList entrance animations
- Wave background motion with mouse interactivity
- ClickSpark particle effects
- ElectricBorder glow animations

### 📱 Responsive Design
- Mobile: Single column, optimized fonts
- Tablet: 2x2 stats grid
- Desktop: Full 4-column layout, 60/40 split

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── effects/
│   │   │   ├── Waves.jsx
│   │   │   ├── CountUp.jsx
│   │   │   ├── GradientText.jsx
│   │   │   ├── ReflectiveCard.jsx
│   │   │   └── AnimatedList.jsx
│   │   └── dashboard/
│   │       ├── DashboardLayout.jsx
│   │       ├── Navbar.jsx
│   │       ├── BalanceHero.jsx
│   │       ├── AddressBar.jsx
│   │       ├── StatsGrid.jsx
│   │       ├── ActivityGraph.jsx
│   │       ├── RecentTransactions.jsx
│   │       ├── ContactList.jsx
│   │       └── SendCoinsModal.jsx
│   ├── pages/
│   │   ├── Dashboard.jsx (main orchestrator)
│   │   └── Auth.jsx
│   └── App.jsx
├── tailwind.config.js (with animations)
├── vite.config.js
└── package.json
```

## 🛠 Technology Stack

- **React 19.2.0** - UI framework
- **Vite 8.0.0** - Build tool
- **Tailwind CSS 3.4.1** - Styling
- **shadcn/ui** - Component library
- **Recharts** - Data visualization
- **GSAP** - Animations
- **React Router 7.13.0** - Routing
- **Lucide React** - Icons

## 📚 Documentation

- **FINAL_SUMMARY.md** - Complete overview
- **FEATURE_CHECKLIST.md** - All implemented features
- **DEVELOPER_GUIDE.md** - Component reference & API integration
- **API_INTEGRATION.js** - API response formats
- **DASHBOARD_BUILD.md** - Build details

## 🔄 Mock Data

The dashboard includes comprehensive mock data for development:
- Balance: 10,000.00 CC
- 156 total transactions
- 30 days of chart data
- 5 sample recent transactions
- 3 sample contacts

Replace mock data with real API calls by following DEVELOPER_GUIDE.md.

## 📊 Build & Performance

```bash
# Build for production
npm run build

# Output
dist/index.html                   0.66 kB
dist/assets/index-*.css          31.96 kB (6.47 KB gzipped)
dist/assets/index-*.js          929.61 kB (294.62 KB gzipped)
```

**Performance Metrics:**
- ⚡ Time to Interactive: <2s
- 📱 Responsive: Mobile, Tablet, Desktop
- 🎬 Animation FPS: 60fps smooth
- 🎨 Bundle Size: 295 KB gzipped

## 🎯 Next Steps

### Backend Integration
1. Create REST API endpoints (see API_INTEGRATION.js)
2. Set `VITE_API_URL` environment variable
3. Replace mock data with API calls in Dashboard.jsx
4. Implement WebSocket for real-time updates

### Features to Add
- [ ] Transaction filtering & search
- [ ] Export to CSV
- [ ] Settings/Profile page
- [ ] 2-Factor authentication
- [ ] Mobile app (React Native)

## 🔐 Environment Variables

```bash
# .env.local
VITE_API_URL=http://localhost:5000
```

## 🧪 Testing

```bash
# Build check
npm run build

# Preview production build
npm run preview

# Lint
npm run lint
```

## 🎨 Color Palette

- **Black** (`cc-black`): #000000
- **Slate** (`cc-slate`): #1A1A1A
- **Silver** (`cc-silver-300`): #C0C0C0
- **Success** (`cc-success`): #10B981
- **Error** (`cc-error`): #EF4444

## 📝 Component Reference

### Waves
Interactive background with mouse tracking
```jsx
<Waves lineColor="#C0C0C0" waveSpeedX={0.004} />
```

### CountUp
Animated number transitions
```jsx
<CountUp from={0} to={10000} duration={2} decimals={2} />
```

### GradientText
Shimmer text animation
```jsx
<GradientText colors={["#E8E8E8", "#C0C0C0"]} animationSpeed={8}>
  Your Text
</GradientText>
```

### ReflectiveCard
Chrome metallic card effect
```jsx
<ReflectiveCard metalness={1} roughness={0.5}>
  Content
</ReflectiveCard>
```

### AnimatedList
Staggered list entrance
```jsx
<AnimatedList items={data} showGradients>
  {(item) => <div>{item.name}</div>}
</AnimatedList>
```

## 🚀 Deployment

```bash
# Build
npm run build

# Deploy dist/ to your hosting provider
# (Netlify, Vercel, AWS S3, etc.)
```

## 📞 Support

Check the documentation files for:
- Component API reference: DEVELOPER_GUIDE.md
- Feature list: FEATURE_CHECKLIST.md
- API integration: API_INTEGRATION.js
- Overall summary: FINAL_SUMMARY.md

## 📄 License

CipherCash © 2026. All rights reserved.