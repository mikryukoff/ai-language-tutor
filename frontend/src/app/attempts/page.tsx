"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Header } from "@/components/ui/header";

type Attempt = {
    attempt_num: number;
    completed_at: string | null;
};

const STUB_ATTEMPTS: Attempt[] = [
    { attempt_num: 3, completed_at: "2024-11-02 14:22" },
    { attempt_num: 2, completed_at: "2024-10-28 09:10" },
];

const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";
const MAX_HISTORY_TO_TRY = 50;

export default function AttemptsPage() {
    const router = useRouter();
    const [token, setToken] = useState<string | null>(null);
    const [attempts, setAttempts] = useState<Attempt[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [isStarting, setIsStarting] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        const savedToken =
            typeof window !== "undefined"
                ? localStorage.getItem("access_token")
                : null;
        setToken(savedToken);
    }, []);

    const authHeader = useMemo(() => {
        if (!token) return null;
        return { Authorization: `Bearer ${token}` };
    }, [token]);

    useEffect(() => {
        if (!authHeader) return;

        let cancelled = false;

        async function loadAttempts() {
            setIsLoading(true);
            setError(null);

            const collected: Attempt[] = [];

            for (let attemptNum = 1; attemptNum <= MAX_HISTORY_TO_TRY; attemptNum++) {
                const response = await fetch(
                    `${API_BASE_URL}/attempts/${attemptNum}`,
                    {
                        headers: authHeader,
                        cache: "no-store",
                    }
                );

                if (response.status === 404) {
                    break;
                }

                if (!response.ok) {
                    throw new Error(`Не удалось загрузить попытку №${attemptNum}`);
                }

                const data: Attempt = await response.json();
                collected.push(data);
            }

            if (!cancelled) {
                setAttempts(collected);
            }
        }

        loadAttempts()
            .catch((err) => {
                if (!cancelled) {
                    setError(err.message || "Не удалось получить историю попыток");
                }
            })
            .finally(() => {
                if (!cancelled) {
                    setIsLoading(false);
                }
            });

        return () => {
            cancelled = true;
        };
    }, [authHeader]);

    const handleStartAttempt = useCallback(async () => {
        if (!authHeader) {
            setError("Требуется авторизация. Войдите и попробуйте снова.");
            return;
        }

        setIsStarting(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE_URL}/attempts/start`, {
                method: "POST",
                headers: {
                    ...authHeader,
                    "Content-Type": "application/json",
                },
            });

            if (!response.ok) {
                throw new Error("Не удалось начать новую попытку");
            }

            const data: Attempt = await response.json();
            router.push(`/exercise?attempt=${data.attempt_num}`);
        } catch (err) {
            setError(
                err instanceof Error ? err.message : "Не удалось начать попытку"
            );
        } finally {
            setIsStarting(false);
        }
    }, [authHeader, router]);

    const hasRealData = attempts.length > 0;
    const displayAttempts = hasRealData ? attempts : STUB_ATTEMPTS;

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto w-full py-10 space-y-10 px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px]">
                <nav className="flex items-center justify-center gap-2">
                    <Link
                        href="/"
                        className="flex-1 text-center rounded-t-md bg-[#4c87ff] px-4 py-3 text-base font-semibold text-white shadow-sm transition hover:bg-[#3f73da]"
                    >
                        Главная страница
                    </Link>
                    <div className="flex-1 text-center rounded-t-md bg-[#6da0ff] px-4 py-3 text-base font-semibold text-white shadow-sm">
                        История попыток
                    </div>
                </nav>

                <div className="space-y-4">
                    <h1 className="text-2xl font-semibold">История попыток</h1>
                    <div className="rounded-md border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 shadow-sm">
                        Если сервер недоступен или вы не авторизованы, ниже показаны примеры
                        попыток (заглушка). После входа здесь появятся ваши реальные
                        попытки.
                    </div>
                    {error && (
                        <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                            {error}
                        </div>
                    )}
                    <div className="overflow-hidden rounded-md border border-slate-200 bg-white shadow-sm">
                        <div className="grid grid-cols-[2fr_1fr_1fr] bg-[#f3f7ff] px-6 py-3 text-base font-semibold text-slate-800">
                            <span>Попытка</span>
                            <span className="text-center">Повторить</span>
                            <span className="text-center">Статистика</span>
                        </div>

                        {isLoading ? (
                            <div className="px-6 py-4 text-slate-600">Загружаем историю...</div>
                        ) : (
                            displayAttempts.map((attempt, idx) => (
                                <div
                                    key={attempt.attempt_num}
                                    className={`grid grid-cols-[2fr_1fr_1fr] items-center px-6 py-4 text-base ${
                                        idx % 2 === 0 ? "bg-white" : "bg-[#eef4ff]"
                                    }`}
                                >
                                    <div className="font-medium text-slate-900">
                                        Попытка {attempt.attempt_num}
                                    </div>
                                    <div className="flex justify-center">
                                        <Button
                                            disabled={isStarting}
                                            onClick={handleStartAttempt}
                                            className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-800 shadow-none transition hover:bg-slate-100"
                                        >
                                            {isStarting ? "..." : "Повторить"}
                                        </Button>
                                    </div>
                                    <div className="flex justify-center">
                                        <Link
                                            href={`/attempts/${attempt.attempt_num}`}
                                            className="text-sm font-semibold text-slate-700 underline underline-offset-2 hover:text-slate-900"
                                        >
                                            Статистика
                                        </Link>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </section>
        </main>
    );
}
