
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const Login = () => {
    const { login } = useAuth();
    const navigate = useNavigate();

    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [submitting, setSubmitting] = useState(false);

    const handleSubmit = async (event) => {
        event.preventDefault();

        setError("");
        setSubmitting(true);

        try {
            const user = await login(email.trim(), password);

            if (user.role === "admin") {
                navigate("/admin", { replace: true });
            } else {
                navigate("/dashboard", { replace: true });
            }
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                err.message ||
                "Login failed. Please check your details."
            );
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <div className="auth-page">
            <form className="auth-card" onSubmit={handleSubmit}>
                <div className="auth-brand">RAG SYSTEM</div>

                <h1>Welcome back</h1>
                <p>Sign in to access your documents.</p>

                {error && (
                    <div className="auth-error">{error}</div>
                )}

                <label htmlFor="email">Email address</label>
                <input
                    id="email"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="Enter your email"
                    autoComplete="email"
                    required
                />

                <label htmlFor="password">Password</label>
                <input
                    id="password"
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
                    autoComplete="current-password"
                    required
                />

                <button
                    type="submit"
                    disabled={submitting}
                    className="auth-button"
                >
                    {submitting ? "Signing in..." : "Login"}
                </button>

                <div className="auth-footer">
                    Don't have an account?{" "}
                    <Link to="/register">Create account</Link>
                </div>
            </form>
        </div>
    );
};

export default Login;
