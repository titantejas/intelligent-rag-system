
import {
    createContext,
    useContext,
    useEffect,
    useState,
} from "react";

import {
    loginUser,
    registerUser,
    getMyProfile,
    logoutUser,
} from "../services/api";

import {
    saveAuth,
    getToken,
    getStoredUser,
    clearAuth,
} from "../services/auth";

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(getStoredUser());
    const [loading, setLoading] = useState(true);

    // Verify existing session when application starts
    useEffect(() => {
        const verifySession = async () => {
            if (!getToken()) {
                setUser(null);
                setLoading(false);
                return;
            }

            try {
                const profile = await getMyProfile();

                setUser(profile);

                saveAuth(
                    getToken(),
                    profile
                );
            } catch (error) {
                clearAuth();
                setUser(null);
            } finally {
                setLoading(false);
            }
        };

        verifySession();
    }, []);

    const login = async (email, password) => {
        const result = await loginUser({
            email,
            password,
        });

        if (!result.access_token || !result.user) {
            throw new Error(
                "Invalid login response from server."
            );
        }

        saveAuth(
            result.access_token,
            result.user
        );

        setUser(result.user);

        return result.user;
    };

    const register = async (name, email, password) => {
        return await registerUser({
            name,
            email,
            password,
        });
    };

    const logout = async () => {
        try {
            if (getToken()) {
                await logoutUser();
            }
        } catch (error) {
            console.error(
                "Logout API error:",
                error.response?.data || error.message
            );
        } finally {
            clearAuth();
            setUser(null);
            window.location.href = "/login";
        }
    };

    const value = {
        user,
        loading,
        login,
        register,
        logout,
        isAuthenticated: Boolean(user),
        isAdmin: user?.role === "admin",
    };

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => {
    const context = useContext(AuthContext);

    if (!context) {
        throw new Error(
            "useAuth must be used inside AuthProvider."
        );
    }

    return context;
};
