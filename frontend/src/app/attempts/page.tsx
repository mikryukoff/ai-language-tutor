"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Header } from "@/components/ui/header";
import {
    Attempt,
    AttemptWithExercises,
    getToken,
    listAttempts,
    startAttempt,
} from "@/lib/api";

export default function AttemptsPage() {
    const router = useRouter();
    const [token, setToken] = useState<string | null>(null);
    const [checkedAuth, setCheckedAuth] = useState(false);
    const [attempts, setAttempts] = useState<Attempt[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [isStarting, setIsStarting] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        setToken(getToken());
        setCheckedAuth(true);
    }, []);

    useEffect(() => {
        if (!token) return;

        let cancelled = false;

        async function loadAttemptsSafe() {
            setIsLoading(true);
            setError(null);

            const collected: Attempt[] = await listAttempts(token);

            if (!cancelled) {
                setAttempts(collected);
            }
        }

        loadAttemptsSafe()
            .catch((err) => {
                if (!cancelled) {
                    setError(
                        err instanceof Error
                            ? err.message
                            : "Не удалось загрузить попытки. Попробуйте позже."
                    );
                }
            })
            .finally(() => {
                if (!cancelled) setIsLoading(false);
            });

        return () => {
            cancelled = true;
        };
    }, [token]);

    const handleStartAttempt = useCallback(async () => {
        if (!token) {
            setError("Сначала войдите в аккаунт.");
            router.push("/login");
            return;
        }

        setIsStarting(true);
        setError(null);

        try {
            const data: AttemptWithExercises = await startAttempt(token);
            if (typeof window !== "undefined") {
                localStorage.setItem("current_attempt", JSON.stringify(data));
            }
            router.push(`/exercise?attempt=${data.attempt_num}`);
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Не удалось начать попытку. Попробуйте снова."
            );
        } finally {
            setIsStarting(false);
        }
    }, [token, router]);

    const handleOpenAttempt = useCallback(
        (attemptNum: number) => {
            if (!token) {
                setError("Сначала войдите в аккаунт.");
                router.push("/login");
                return;
            }
            if (typeof window !== "undefined") {
                localStorage.removeItem("current_attempt");
            }
            router.push(`/exercise?attempt=${attemptNum}`);
        },
        [router, token]
    );

    useEffect(() => {
        if (checkedAuth && !token) {
            router.push("/login");
        }
    }, [checkedAuth, token, router]);

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto w-full py-10 space-y-10 px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px]">
                <nav className="flex items-center justify-center gap-2">
                    <Link
                        href="/"
                        className="flex-1 text-center rounded-t-md bg-[#4c87ff] px-4 py-3 text-base font-semibold text-white shadow-sm transition hover:bg-[#3f73da]"
                    >
                        Главная
                    </Link>
                    <div className="flex-1 text-center rounded-t-md bg-[#6da0ff] px-4 py-3 text-base font-semibold text-white shadow-sm">
                        Попытки
                    </div>
                </nav>

                <div className="space-y-4">
                    <h1 className="text-2xl font-semibold">История попыток</h1>
                    <div className="rounded-md border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 shadow-sm">
                        Начните новую попытку и переходите к упражнениям. Если вы перезайдете позже, незавершённые попытки можно увидеть здесь.
                    </div>
                    {error && (
                        <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                            {error}
                        </div>
                    )}

                    <div className="overflow-hidden rounded-md border border-slate-200 bg-white shadow-sm">
                        <div className="grid grid-cols-[2fr_1fr_1fr] bg-[#f3f7ff] px-6 py-3 text-base font-semibold text-slate-800">
                            <span>Попытка</span>
                            <span className="text-center">Статус</span>
                            <span className="text-center">Детали</span>
                        </div>

                        {isLoading ? (
                            <div className="px-6 py-4 text-slate-600">Загружаем попытки...</div>
                        ) : attempts.length === 0 ? (
                            <div className="px-6 py-6 text-sm text-slate-700">
                                <p className="mb-3">Попыток пока нет.</p>
                                <Button
                                    disabled={isStarting}
                                    onClick={handleStartAttempt}
                                    className="rounded-md bg-[#4c87ff] px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-[#3f73da]"
                                >
                                    {isStarting ? "..." : "Начать новую попытку"}
                                </Button>
                            </div>
                        ) : (
                            attempts.map((attempt, idx) => (
                                <div
                                    key={attempt.attempt_num}
                                    className={`grid grid-cols-[2fr_1fr_1fr] items-center px-6 py-4 text-base ${
                                        idx % 2 === 0 ? "bg-white" : "bg-[#eef4ff]"
                                    }`}
                                >
                                    <div className="font-medium text-slate-900">
                                        Попытка {attempt.attempt_num}
                                    </div>
                                    <div className="flex justify-center text-sm text-slate-700">
                                        {attempt.completed_at ? "Завершена" : "В процессе"}
                                    </div>
                                    <div className="flex justify-center gap-2">
                                        <Button
                                            disabled={isStarting}
                                            onClick={() => handleOpenAttempt(attempt.attempt_num)}
                                            className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-800 shadow-none transition hover:bg-slate-100"
                                        >
                                            {isStarting ? "..." : "Перейти к попытке"}
                                        </Button>
                                        <Link
                                            href={`/attempts/${attempt.attempt_num}`}
                                            className="text-sm font-semibold text-slate-700 underline underline-offset-2 hover:text-slate-900"
                                        >
                                            История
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
