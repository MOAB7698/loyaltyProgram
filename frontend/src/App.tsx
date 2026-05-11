import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/auth'
import { useUIStore } from './stores/ui'
import { useEffect } from 'react'

// Components
import LoginPage from './pages/auth/LoginPage'
import AdminLayout from './components/layouts/AdminLayout'
import CustomerLayout from './components/layouts/CustomerLayout'

// Admin pages
import DashboardPage from './pages/admin/DashboardPage'
import CustomersPage from './pages/admin/CustomersPage'
import CustomerDetailPage from './pages/admin/CustomerDetailPage'
import PurchasesPage from './pages/admin/PurchasesPage'
import LoyaltyRulesPage from './pages/admin/LoyaltyRulesPage'

// Customer pages
import CustomerDashboard from './pages/customer/Dashboard'
import ProfilePage from './pages/customer/ProfilePage'



function App() {
  const { user, token } = useAuthStore()
  const { darkMode, rtl } = useUIStore()
  const isAuthenticated = !!token

  useEffect(() => {
    // Apply dark mode
    if (darkMode) {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }

    // Apply RTL
    if (rtl) {
      document.documentElement.setAttribute('dir', 'rtl')
      document.documentElement.classList.add('rtl')
    } else {
      document.documentElement.removeAttribute('dir')
      document.documentElement.classList.remove('rtl')
    }
  }, [darkMode, rtl])

  const isAdmin = user?.role === 'super_admin' || user?.role === 'business_owner' || user?.role === 'staff'

  return (
    <Routes>
      {/* Public routes */}
      <Route
        path="/login"
        element={
          isAuthenticated ? (
            <Navigate to={isAdmin ? '/admin' : '/customer'} replace />
          ) : (
            <LoginPage />
          )
        }
      />

      {/* Admin routes */}
      <Route
        path="/admin/*"
        element={
          isAuthenticated && isAdmin ? (
            <AdminLayout />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      >
        <Route index element={<Navigate to="/admin/dashboard" replace />} />
        <Route path="dashboard" element={<DashboardPage />} />
        <Route path="customers" element={<CustomersPage />} />
        <Route path="customers/:id" element={<CustomerDetailPage />} />
        <Route path="purchases" element={<PurchasesPage />} />
        <Route path="loyalty-rules" element={<LoyaltyRulesPage />} />
      </Route>

      {/* Customer routes */}
      <Route
        path="/customer/*"
        element={
          isAuthenticated && !isAdmin ? (
            <CustomerLayout />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      >
        <Route index element={<Navigate to="/customer/dashboard" replace />} />
        <Route path="dashboard" element={<CustomerDashboard />} />
        <Route path="profile" element={<ProfilePage />} />
      </Route>

      {/* Default redirects */}
      <Route
        path="/"
        element={
          <Navigate
            to={
              isAuthenticated
                ? isAdmin
                  ? '/admin/dashboard'
                  : '/customer/dashboard'
                : '/login'
            }
            replace
          />
        }
      />

      {/* Catch all */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App