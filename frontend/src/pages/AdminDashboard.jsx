
import { useEffect, useState } from "react";

import { useAuth } from "../context/AuthContext";
import { getDocuments } from "../services/api";

import RAGWorkspace from "../RAGWorkspace";
import { useTheme } from "../context/ThemeContext";

const AdminDashboard = () => {
    const { user, logout } = useAuth();
    const { theme, toggleTheme } = useTheme();

    const [documents, setDocuments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        const loadDocuments = async () => {
            try {
                const result = await getDocuments();

                setDocuments(result.documents || []);
            } catch (err) {
                setError(
                    err.response?.data?.detail ||
                    "Unable to load documents."
                );
            } finally {
                setLoading(false);
            }
        };

        loadDocuments();
    }, []);

    const uniqueUsers = new Set(
        documents.map((document) => document.user_id)
    );

    return (
        <div className="dashboard-page">
            <header className="dashboard-header admin-header">
                <div>
                    <div className="dashboard-brand">RAG SYSTEM</div>
                    <span className="dashboard-subtitle">
                        Administration Panel
                    </span>
                </div>

                <div className="dashboard-user">
                    <div className="dashboard-user-info">
                        <strong>{user?.name}</strong>
                        <span>{user?.email}</span>
                        <small className="role-admin">ADMIN</small>
                    </div>

                    <button
                        type="button"
                        className="theme-toggle"
                        onClick={toggleTheme}
                        aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
                        title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
                    >
                        <span aria-hidden="true">{theme === "dark" ? "☀" : "☾"}</span>
                        <span>{theme === "dark" ? "Light mode" : "Dark mode"}</span>
                    </button>

                    <button
                        className="logout-button"
                        onClick={logout}
                    >
                        Logout
                    </button>
                </div>
            </header>

            <main className="dashboard-content">
                <div className="dashboard-welcome">
                    <h1>Admin Dashboard</h1>
                    <p>
                        Manage and access documents across all user accounts.
                    </p>
                </div>

                <section className="admin-stats">
                    <div className="admin-stat-card">
                        <span>Total Documents</span>
                        <strong>
                            {loading ? "..." : documents.length}
                        </strong>
                    </div>

                    <div className="admin-stat-card">
                        <span>Users with Documents</span>
                        <strong>
                            {loading ? "..." : uniqueUsers.size}
                        </strong>
                    </div>
                </section>

                {error && (
                    <div className="auth-error">{error}</div>
                )}

                <RAGWorkspace />
            </main>
        </div>
    );
};

export default AdminDashboard;
