"use client";

import { useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { Button } from "./button";
import { clearToken } from "@/lib/api";

type HeaderProps = {
    showLogout?: boolean;
};

export function Header({ showLogout = false }: HeaderProps) {
    const router = useRouter();

    const handleLogout = useCallback(() => {
        clearToken();
        if (typeof window !== "undefined") {
            localStorage.removeItem("current_attempt");
        }
        router.push("/login");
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
                {showLogout && (
                    <Button
                        type="button"
                        onClick={handleLogout}
                        className="bg-white text-[#1F2937] hover:bg-slate-100 px-4 py-2 rounded-xl shadow-sm"
                    >
                        Выйти из аккаунта
                    </Button>
                )}
            </div>
        </header>
    );
}
