
import { useAuth } from "../context/AuthContext";
import RAGWorkspace from "../RAGWorkspace";
import { useTheme } from "../context/ThemeContext";

const UserDashboard = () => {
    const { user, logout } = useAuth();
    const { theme, toggleTheme } = useTheme();

    return (
        <div className="dashboard-page">
            <header className="dashboard-header">
                <div>
                    <div className="dashboard-brand">RAG SYSTEM</div>
                    <span className="dashboard-subtitle">
                        Personal Document Workspace
                    </span>
                </div>

                <div className="dashboard-user">
                    <div className="dashboard-user-info">
                        <strong>{user?.name}</strong>
                        <span>{user?.email}</span>
                        <small className="role-user">USER</small>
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
                    <h1>My Dashboard</h1>
                    <p>
                        Upload your PDFs and ask questions about
                        your own documents.
                    </p>
                </div>

                <RAGWorkspace />
            </main>
        </div>
    );
};

export default UserDashboard;
