
import axios from "axios";
import { getToken, clearAuth } from "./auth";

const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        "Content-Type": "application/json",
    },
});

// Automatically attach JWT to protected requests
api.interceptors.request.use(
    (config) => {
        const token = getToken();

        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }

        return config;
    },
    (error) => Promise.reject(error)
);

// Handle expired or invalid access tokens
api.interceptors.response.use(
    (response) => response,
    (error) => {
        const status = error.response?.status;
        const requestUrl = error.config?.url || "";

        if (
            status === 401 &&
            !requestUrl.includes("/auth/login") &&
            !requestUrl.includes("/auth/register") &&
            getToken()
        ) {
            clearAuth();

            if (window.location.pathname !== "/login") {
                window.location.href = "/login";
            }
        }

        return Promise.reject(error);
    }
);

// ---------------- AUTHENTICATION ----------------

export const registerUser = async (userData) => {
    const response = await api.post("/auth/register", userData);
    return response.data;
};

export const loginUser = async (credentials) => {
    const response = await api.post("/auth/login", credentials);
    return response.data;
};

export const getMyProfile = async () => {
    const response = await api.get("/auth/me");
    return response.data;
};

export const logoutUser = async () => {
    const response = await api.post("/auth/logout");
    return response.data;
};

// ---------------- EXISTING RAG APIs ----------------

export const checkHealth = async () => {
    const response = await api.get("/health");
    return response.data;
};

export const uploadPDFs = async (files) => {
    const formData = new FormData();

    files.forEach((file) => {
        formData.append("files", file);
    });

    const response = await api.post(
        "/documents/upload",
        formData,
        {
            headers: {
                "Content-Type": "multipart/form-data",
            },
        }
    );

    return response.data;
};

export const getDocuments = async () => {
    const response = await api.get("/documents");
    return response.data;
};

export const getDocument = async (documentId) => {
    const response = await api.get(
        `/documents/${documentId}`
    );

    return response.data;
};

export const deleteDocument = async (documentId) => {
    const response = await api.delete(
        `/documents/${documentId}`
    );

    return response.data;
};

export const queryDocuments = async ({
    question,
    top_k = 5,
    document_id = null,
    similarity_threshold = 0.5,
}) => {
    const response = await api.post("/query", {
        question,
        top_k,
        document_id,
        similarity_threshold,
    });

    return response.data;
};

export default api;
