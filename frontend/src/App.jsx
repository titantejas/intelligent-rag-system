
import {
    BrowserRouter,
    Routes,
    Route,
    Navigate,
} from "react-router-dom";

import { AuthProvider, useAuth } from "./context/AuthContext";

import ProtectedRoute from "./components/ProtectedRoute";
import AdminRoute from "./components/AdminRoute";

import Login from "./pages/Login";
import Register from "./pages/Register";
import UserDashboard from "./pages/UserDashboard";
import AdminDashboard from "./pages/AdminDashboard";
import { ThemeProvider } from "./context/ThemeContext";


const HomeRedirect = () => {
    const { user, loading } = useAuth();

    if (loading) {
        return <div className="auth-loading">Loading RAG System...</div>;
    }

    if (!user) {
        return <Navigate to="/login" replace />;
    }

    return (
        <Navigate
            to={user.role === "admin" ? "/admin" : "/dashboard"}
            replace
        />
    );
};


const PublicRoute = ({ children }) => {
    const { user, loading } = useAuth();

    if (loading) {
        return <div className="auth-loading">Loading...</div>;
    }

    if (user) {
        return (
            <Navigate
                to={user.role === "admin" ? "/admin" : "/dashboard"}
                replace
            />
        );
    }

    return children;
};


const AppRoutes = () => {
    return (
        <Routes>
            <Route path="/" element={<HomeRedirect />} />

            <Route
                path="/login"
                element={
                    <PublicRoute>
                        <Login />
                    </PublicRoute>
                }
            />

            <Route
                path="/register"
                element={
                    <PublicRoute>
                        <Register />
                    </PublicRoute>
                }
            />

            {/* Routes requiring authentication */}
            <Route element={<ProtectedRoute />}>
                <Route
                    path="/dashboard"
                    element={<UserDashboard />}
                />
            </Route>

            {/* Routes requiring Admin role */}
            <Route element={<AdminRoute />}>
                <Route
                    path="/admin"
                    element={<AdminDashboard />}
                />
            </Route>

            <Route
                path="*"
                element={<Navigate to="/" replace />}
            />
        </Routes>
    );
};


const App = () => {
    return (
        <ThemeProvider>
            <BrowserRouter>
                <AuthProvider>
                    <AppRoutes />
                </AuthProvider>
            </BrowserRouter>
        </ThemeProvider>
    );
};

export default App;
