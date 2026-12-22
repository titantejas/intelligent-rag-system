
const TOKEN_KEY = "rag_access_token";
const USER_KEY = "rag_user";

export const saveAuth = (accessToken, user) => {
    sessionStorage.setItem(TOKEN_KEY, accessToken);
    sessionStorage.setItem(USER_KEY, JSON.stringify(user));
};

export const getToken = () => {
    return sessionStorage.getItem(TOKEN_KEY);
};

export const getStoredUser = () => {
    const user = sessionStorage.getItem(USER_KEY);

    if (!user) {
        return null;
    }

    try {
        return JSON.parse(user);
    } catch {
        sessionStorage.removeItem(USER_KEY);
        return null;
    }
};

export const clearAuth = () => {
    sessionStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(USER_KEY);
};

export const isAuthenticated = () => {
    return Boolean(getToken());
};
