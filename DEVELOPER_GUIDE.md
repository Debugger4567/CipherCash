# 🎯 CipherCash Dashboard - Developer Guide

## Quick Start

### Access the Dashboard
1. Ensure frontend is running: `cd frontend && npm run dev`
2. Ensure you're logged in (go to `/auth` first if needed)
3. Navigate to `/dashboard`

### File Locations
```
frontend/
├── src/components/
│   ├── effects/ (5 new effect components)
│   └── dashboard/ (8 new dashboard components)
├── src/pages/
│   └── Dashboard.jsx (main page)
├── tailwind.config.js (updated with animations)
└── package.json (new dependencies: recharts, gsap)
```

---

## 🔧 Component Reference

### Effect Components (`src/components/effects/`)

#### **Waves.jsx**
Interactive silver wave background that responds to mouse movement.

```jsx
<Waves
  lineColor="#C0C0C0"
  backgroundColor="rgba(192, 192, 192, 0.01)"
  waveSpeedX={0.004}
  waveSpeedY={0.002}
  waveAmpX={15}
  waveAmpY={10}
  friction={0.96}
  tension={0.006}
  maxCursorMove={60}
  xGap={18}
  yGap={45}
/>
```

**Props:**
- `lineColor` - Color of wave lines
- `waveSpeedX/Y` - Horizontal/vertical wave speed
- `waveAmpX/Y` - Wave amplitude
- `friction` - Damping factor (0.96 = 4% loss per frame)
- `tension` - Spring tension back to original position
- `maxCursorMove` - Distance cursor affects waves

#### **CountUp.jsx**
Animates numbers from one value to another.

```jsx
<CountUp
  from={0}
  to={10000}
  duration={2}
  decimals={2}
  separator=","
/>
```

**Props:**
- `from` - Starting number
- `to` - Ending number
- `duration` - Animation duration in seconds
- `decimals` - Decimal places to show
- `separator` - Thousand separator character

#### **GradientText.jsx**
Animated gradient text with shimmer effect.

```jsx
<GradientText
  colors={["#E8E8E8", "#C0C0C0", "#A0A0A0", "#C0C0C0", "#E8E8E8"]}
  animationSpeed={8}
  className="text-[120px] font-bold"
>
  Your Text Here
</GradientText>
```

**Props:**
- `colors` - Array of color hex values
- `animationSpeed` - Animation duration in seconds
- `showBorder` - Bottom border line (boolean)
- `className` - Tailwind classes

#### **ReflectiveCard.jsx**
Chrome/metallic card with shine and shadow effects.

```jsx
<ReflectiveCard
  metalness={1}
  roughness={0.5}
  color="#C0C0C0"
  grayscale={0.15}
>
  Content here
</ReflectiveCard>
```

**Props:**
- `metalness` - 0-1 intensity of metallic effect
- `roughness` - 0-1 surface roughness
- `color` - Base color of effect
- `grayscale` - 0-1 desaturation amount

#### **AnimatedList.jsx**
Staggered entrance animation for list items.

```jsx
<AnimatedList
  items={transactions}
  showGradients={true}
  enableArrowNavigation={true}
  displayScrollbar={true}
>
  {(item, index) => (
    <div key={index}>{item.name}</div>
  )}
</AnimatedList>
```

**Props:**
- `items` - Array of items to render
- `showGradients` - Top/bottom fade gradient
- `enableArrowNavigation` - Keyboard navigation support
- `displayScrollbar` - Show scrollbar with max-height

---

### Dashboard Components (`src/components/dashboard/`)

#### **DashboardLayout.jsx**
Wrapper with background waves effect.

```jsx
<DashboardLayout>
  {/* All dashboard content */}
</DashboardLayout>
```

#### **Navbar.jsx**
Sticky navigation with user menu.

```jsx
<Navbar
  username="Alice"
  isAdmin={false}
  onLogout={() => navigate('/auth')}
/>
```

**Features:**
- DecryptedText logo animation
- ClickSpark on nav links
- Online status indicator
- User dropdown menu

#### **BalanceHero.jsx**
Large balance display section.

```jsx
<BalanceHero
  balance={10000.00}
  balanceChange={250.00}
  onSend={() => setSendModalOpen(true)}
  onReceive={() => showQRCode()}
/>
```

**Features:**
- GradientText shimmer on balance
- CountUp animation
- ElectricBorder + ClickSpark buttons

#### **AddressBar.jsx**
Wallet address display with copy.

```jsx
<AddressBar
  walletAddress="CC_9AABF9AB..."
  onQR={() => showQRModal()}
/>
```

**Features:**
- Copy button with visual feedback
- Truncated address display
- QR code placeholder

#### **StatsGrid.jsx**
4-card statistics grid.

```jsx
<StatsGrid
  stats={{
    totalTx: 156,
    networkBlocks: 1042,
    confirmedTx: 156,
    networkHealth: '<1s'
  }}
/>
```

**Features:**
- ReflectiveCard + ElectricBorder
- CountUp animations
- Staggered entrance
- Responsive grid layout

#### **ActivityGraph.jsx**
30-day transaction chart using Recharts.

```jsx
<ActivityGraph
  chartData={[
    { date: '1', sent: 150, received: 200 },
    // ... 29 more days
  ]}
/>
```

**Features:**
- LineChart with dual series (sent/received)
- Time range buttons (7D, 30D, All)
- Interactive tooltip
- Total calculations

#### **RecentTransactions.jsx**
Animated transaction list.

```jsx
<RecentTransactions
  transactions={transactionArray}
  onViewAll={() => navigate('/wallet')}
  onRowClick={(tx) => console.log(tx)}
/>
```

**Features:**
- AnimatedList with staggered entrance
- Color-coded rows (green/red)
- CountUp animation on amounts
- Time ago display

#### **ContactList.jsx**
Quick send contacts.

```jsx
<ContactList
  contacts={contactsArray}
  onAddContact={() => openAddModal()}
  onSend={(contact) => openSendModal(contact)}
/>
```

**Features:**
- ReflectiveCard + ElectricBorder
- Quick send buttons
- Last transaction display
- Staggered entrance

#### **SendCoinsModal.jsx**
Modal for sending cryptocurrency.

```jsx
<SendCoinsModal
  isOpen={sendModalOpen}
  onClose={() => setSendModalOpen(false)}
  recipientAddress=""
  recipientName=""
/>
```

**Features:**
- Form validation
- Password verification
- API integration
- Success/error feedback

---

## 📊 Data Flow

### Mock Data Structure
```javascript
{
  balance: 10000.00,
  balanceChange: 250.00,
  walletAddress: "CC_9AABF9AB...",
  stats: {
    totalTx: 156,
    networkBlocks: 1042,
    confirmedTx: 156,
    networkHealth: "<1s"
  },
  chartData: [
    { date: "1", sent: 150, received: 200 },
    // ... 29 more
  ],
  transactions: [
    {
      id: "1",
      type: "received", // or "sent"
      username: "Alice",
      amount: "50.00",
      timestamp: Date,
    },
    // ... more
  ],
  contacts: [
    {
      id: "1",
      name: "Alice",
      address: "CC_...",
      lastTransaction: {
        amount: "50.00",
        timestamp: Date
      }
    },
    // ... more
  ]
}
```

---

## 🔗 API Integration

### Replace Mock Data in Dashboard.jsx

Current:
```javascript
const [dashboardData] = useState({
  balance: 10000.00,
  // ... mock data
});
```

Replace with:
```javascript
const [dashboardData, setDashboardData] = useState(null);
const [loading, setLoading] = useState(true);

useEffect(() => {
  fetchDashboardData();
}, []);

const fetchDashboardData = async () => {
  try {
    const response = await fetch(
      `${import.meta.env.VITE_API_URL}/dashboard`,
      {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('authToken')}`
        }
      }
    );
    const data = await response.json();
    setDashboardData(data);
  } catch (error) {
    console.error('Failed to fetch dashboard data:', error);
  } finally {
    setLoading(false);
  }
};

if (loading) return <LoadingSpinner />;
if (!dashboardData) return <ErrorMessage />;
```

### Required API Endpoints

```bash
# Get all dashboard data
GET /dashboard
Authorization: Bearer {token}
Response: {
  balance, balanceChange, walletAddress,
  stats: { totalTx, networkBlocks, confirmedTx, networkHealth },
  chartData: [],
  transactions: [],
  contacts: []
}

# Send coins
POST /wallet/send
Body: { to_address, amount, password }
Response: { success, txHash, error? }

# Get transactions
GET /transactions/history?limit=10
Response: { transactions: [] }

# Get chart data
GET /transactions/chart?days=30
Response: { data: [] }

# Get contacts
GET /contacts
Response: { contacts: [] }

# Get wallet address
GET /wallet/address
Response: { address }
```

---

## 🎨 Customization

### Change Color Scheme
Edit `tailwind.config.js`:
```javascript
'cc-silver': {
  '300': '#C0C0C0',  // Change this
  // ... other values
}
```

### Adjust Wave Settings
In `DashboardLayout.jsx`:
```javascript
<Waves
  waveSpeedX={0.004}  // Faster = larger number
  waveAmpX={15}       // Larger = bigger waves
  maxCursorMove={60}  // Larger = wider cursor effect
/>
```

### Change Animation Duration
In `Dashboard.jsx`:
```javascript
timeline
  .from('.navbar', { y: -100, duration: 0.5 })  // Change duration
  // ... other animations
```

### Modify Chart Time Range
In `ActivityGraph.jsx`:
```javascript
const [timeRange, setTimeRange] = useState('30D');
// Add more options: '7D', '30D', '90D', 'All'
```

---

## 🐛 Common Issues & Solutions

### Issue: Waves animation not smooth
**Solution:** Reduce `xGap` and `yGap` values to increase mesh density, but watch performance.

### Issue: Text not animating properly
**Solution:** Ensure `GradientText` component has `shimmer` keyframe in Tailwind config.

### Issue: Modal doesn't appear
**Solution:** Check `SendCoinsModal` `isOpen` prop is true and z-index is set to `z-50`.

### Issue: Animations lag on mobile
**Solution:** Reduce `waveAmpX/Y` or disable Waves on mobile with conditional rendering.

### Issue: Charts not showing data
**Solution:** Ensure `chartData` array has at least 2 data points with `date` and `sent`/`received` keys.

---

## 🚀 Performance Tips

1. **Lazy load contacts** - Use pagination if > 100 contacts
2. **Debounce wave mouse events** - Consider for low-end devices
3. **Use React.memo** - Wrap expensive components
4. **Code split modals** - Use React.lazy() for SendCoinsModal
5. **Compress images** - Any uploaded avatars should be optimized

---

## 📚 Dependencies

```json
{
  "recharts": "^2.x.x",     // Charts library
  "gsap": "^3.x.x",         // Animation library
  "react-icons": "^4.x.x",  // Icon library
  "tailwindcss": "^3.x.x",  // Styling
  "react-router-dom": "^7.x.x" // Routing
}
```

---

## 📱 Responsive Testing

### Breakpoints
- Mobile: < 768px
- Tablet: 768px - 1023px
- Desktop: ≥ 1024px

### Test Checklist
- [ ] Balance font size readable on mobile
- [ ] Stats grid wraps to 2x2 on tablet
- [ ] Transactions/contacts stack on mobile
- [ ] Buttons are touch-friendly (min 44px)
- [ ] Modals fit on small screens
- [ ] Scroll bars appear on lists

---

## 🎬 Animation Debugging

### Check Animation Timing
```javascript
// Add to component:
const timeline = gsap.timeline();
timeline.to(...).set({ immediateRender: false });
```

### Visualize Animations
```javascript
// Use gsap.globalTimeline:
gsap.globalTimeline.timeScale(0.5); // Slow down 2x
```

### Test Performance
```javascript
// DevTools > Performance > Record
// Look for smooth 60fps line
```

---

## 🔐 Security Notes

- Never expose API keys in frontend code
- Always validate user input before sending to backend
- Use HTTPS for all API calls
- Don't store sensitive data in localStorage (currently storing token - add expiration)
- Sanitize transaction/contact data before display

---

## 📝 Future Enhancements

- [ ] Real-time balance updates via WebSocket
- [ ] Transaction notifications/toasts
- [ ] Export transaction history to CSV
- [ ] Dark/light mode toggle
- [ ] Profile customization
- [ ] 2-factor authentication
- [ ] Transaction filtering/search
- [ ] Scheduled transactions
- [ ] Multi-signature support
- [ ] Mobile app (React Native)

---

## 🆘 Support

For issues or questions:
1. Check the FEATURE_CHECKLIST.md for what's implemented
2. Review component documentation above
3. Check Console for error messages
4. Verify API responses match expected structure
5. Test with different screen sizes

---

**Happy Coding! 🚀**
The dashboard is production-ready and waiting for your backend magic!
