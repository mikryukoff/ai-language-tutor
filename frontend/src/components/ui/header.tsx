"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Button } from "./button";
import { clearToken, getToken } from "@/lib/api";

export function Header() {
    const router = useRouter();
    const [token, setToken] = useState<string | null>(null);

    useEffect(() => {
        const updateToken = () => setToken(getToken());
        updateToken();
        window.addEventListener("storage", updateToken);
        return () => window.removeEventListener("storage", updateToken);
    }, []);

    const handleLogout = useCallback(() => {
        clearToken();
        if (typeof window !== "undefined") {
            localStorage.removeItem("current_attempt");
        }
        setToken(null);
        router.push("/");
    }, [router]);

    return (
        <header className="w-full bg-[#4c87ff] text-[#1F2937] shadow-sm h-20">
            <div className="mx-auto w-full h-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] flex items-center justify-between gap-4">
                <Link
                    href="/"
                    className="text-center text-[36px] font-medium leading-none hover:underline"
                >
                    Главная страница
                </Link>
                {token ? (
                    <Button
                        type="button"
                        onClick={handleLogout}
                        className="bg-white text-[#1F2937] hover:bg-slate-100 px-4 py-2 rounded-xl shadow-sm"
                    >
                        Выйти из аккаунта
                    </Button>
                ) : (
                    <div className="flex items-center gap-3">
                        <Button
                            type="button"
                            onClick={() => router.push("/login")}
                            className="bg-white text-[#1F2937] border border-white/60 hover:bg-slate-100 px-4 py-2 rounded-xl shadow-sm"
                        >
                            Войти
                        </Button>
                        <Button
                            type="button"
                            onClick={() => router.push("/register")}
                            className="bg-[#1F2937] text-white hover:bg-[#162033] px-4 py-2 rounded-xl shadow-sm"
                        >
                            Зарегистрироваться
                        </Button>
                    </div>
                )}
            </div>
        </header>
    );
}
