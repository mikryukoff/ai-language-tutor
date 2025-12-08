"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Image from "next/image";
import { Button } from "@/components/ui/button";
import { API_BASE_URL, saveToken } from "@/lib/api";

export default function LoginPage() {
    const router = useRouter();
    const [login, setLogin] = useState("");
    const [password, setPassword] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsLoading(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE_URL}/users/authorization`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ login, password }),
            });

            if (!response.ok) {
                throw new Error("Не удалось авторизоваться. Проверьте логин и пароль.");
            }

            const data = await response.json();
            saveToken(data.access_token);
            router.push("/exercise");
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Неизвестная ошибка при авторизации"
            );
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800">
            <header className="w-full bg-[#4c87ff] text-white shadow-sm">
                <div className="mx-auto w-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] py-4">
                    <div className="text-center text-lg font-medium">Вход</div>
                </div>
            </header>

            <section className="mx-auto w-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] py-12 flex flex-col lg:flex-row gap-10 items-start">
                <form
                    className="flex-1 space-y-6"
                    onSubmit={handleSubmit}
                >
                    <div className="space-y-4">
                        <input
                            type="text"
                            value={login}
                            onChange={(e) => setLogin(e.target.value)}
                            placeholder="Логин"
                            className="w-full rounded-xl border border-[#c3d2f1] bg-white/80 px-4 py-3 text-lg text-slate-700 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                        />
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="Пароль"
                            className="w-full rounded-xl border border-[#c3d2f1] bg-white/80 px-4 py-3 text-lg text-slate-700 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                        />
                    </div>

                    {error && (
                        <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                            {error}
                        </div>
                    )}

                    <div className="flex flex-col gap-4">
                        <Button
                            type="submit"
                            disabled={isLoading}
                            className="bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800 text-2xl font-medium px-8 py-3 rounded-2xl shadow"
                        >
                            {isLoading ? "Входим..." : "Войти"}
                        </Button>
                        <Button
                            type="button"
                            onClick={() => router.push("/register")}
                            className="bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800 text-2xl font-medium px-8 py-3 rounded-2xl shadow"
                        >
                            Зарегистрироваться
                        </Button>
                    </div>
                </form>

                <div className="flex-1 flex justify-center">
                    <Image
                        src="/login-hero.png"
                        alt="Иллюстрация авторизации"
                        width={360}
                        height={320}
                        className="max-w-full h-auto"
                        priority
                    />
                </div>
            </section>
        </main>
    );
}
