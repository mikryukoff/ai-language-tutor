"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Image from "next/image";
import { Button } from "@/components/ui/button";
import { API_BASE_URL, saveToken } from "@/lib/api";

export default function RegisterPage() {
    const router = useRouter();
    const [login, setLogin] = useState("");
    const [password, setPassword] = useState("");
    const [grade, setGrade] = useState<number | "">("");
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (grade === "") {
            setError("Укажите класс (grade).");
            return;
        }

        setIsLoading(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE_URL}/users/registration`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ login, grade: Number(grade), password }),
            });

            if (!response.ok) {
                throw new Error("Не удалось зарегистрироваться. Попробуйте снова.");
            }

            const data = await response.json();
            saveToken(data.access_token);
            router.push("/exercise");
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Неизвестная ошибка при регистрации"
            );
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800">
            <header className="w-full bg-[#4c87ff] text-white shadow-sm">
                <div className="mx-auto w-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] py-4">
                    <div className="text-center text-lg font-medium">Главная страница</div>
                </div>
            </header>

            <section className="mx-auto w-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] py-12 flex flex-col lg:flex-row gap-12 items-center">
                <div className="flex-1 flex justify-center order-2 lg:order-1">
                    <Image
                        src="/register-hero.png"
                        alt="Иллюстрация регистрации"
                        width={603}
                        height={603}
                        className="max-w-full h-auto"
                        priority
                    />
                </div>

                <form
                    className="flex-1 space-y-8 order-1 lg:order-2"
                    onSubmit={handleSubmit}
                >
                    <div className="space-y-5">
                        <input
                            type="text"
                            value={login}
                            onChange={(e) => setLogin(e.target.value)}
                            placeholder="логин"
                            className="w-[534px] max-w-full rounded-[14px] border-[5px] border-[#c3d2f1] bg-white px-4 py-4 text-[20px] text-slate-700 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                            style={{ height: "67px" }}
                        />
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="пароль"
                            className="w-[534px] max-w-full rounded-[14px] border-[5px] border-[#c3d2f1] bg-white px-4 py-4 text-[20px] text-slate-700 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                            style={{ height: "67px" }}
                        />
                        <input
                            type="number"
                            value={grade}
                            onChange={(e) =>
                                setGrade(e.target.value === "" ? "" : Number(e.target.value))
                            }
                            placeholder="класс"
                            className="w-[534px] max-w-full rounded-[14px] border-[5px] border-[#c3d2f1] bg-white px-4 py-4 text-[20px] text-slate-700 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                            style={{ height: "67px" }}
                        />
                    </div>

                    {error && (
                        <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                            {error}
                        </div>
                    )}

                    <div className="flex flex-col gap-5">
                        <Button
                            type="button"
                            onClick={() => router.push("/")}
                            className="w-[300px] max-w-full h-[70px] bg-[#b0bec9] hover:bg-[#a4b2be] text-slate-800 text-[36px] font-medium rounded-2xl shadow"
                        >
                            Назад
                        </Button>
                        <Button
                            type="submit"
                            disabled={isLoading}
                            className="w-[637px] max-w-full h-[70px] bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800 text-[36px] font-medium rounded-2xl shadow"
                        >
                            {isLoading ? "Создаем..." : "Зарегистрироваться"}
                        </Button>
                    </div>
                </form>
            </section>
        </main>
    );
}
