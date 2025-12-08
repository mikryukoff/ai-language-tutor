"use client";

export const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export function getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
}

export function saveToken(token: string) {
    if (typeof window === "undefined") return;
    localStorage.setItem("access_token", token);
}

export function clearToken() {
    if (typeof window === "undefined") return;
    localStorage.removeItem("access_token");
}

export function buildAuthHeaders(token: string | null) {
    return token ? { Authorization: `Bearer ${token}` } : undefined;
}
