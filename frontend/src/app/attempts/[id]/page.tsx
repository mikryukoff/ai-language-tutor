"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";
import { AttemptWithExercises, getAttempt, getToken } from "@/lib/api";

export default function AttemptDetailPage() {
    const params = useParams<{ id: string }>();
    const router = useRouter();
    const attemptIdRaw = params?.id;
    const attemptId = Number(Array.isArray(attemptIdRaw) ? attemptIdRaw[0] : attemptIdRaw);

    const [token, setToken] = useState<string | null>(null);
    const [checkedAuth, setCheckedAuth] = useState(false);
    const [attempt, setAttempt] = useState<AttemptWithExercises | null>(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        setToken(getToken());
        setCheckedAuth(true);
    }, []);

    useEffect(() => {
        if (!token || Number.isNaN(attemptId)) return;

        let cancelled = false;
        setIsLoading(true);
        setError(null);

        getAttempt(attemptId, token)
            .then((data) => {
                if (!cancelled) setAttempt(data);
            })
            .catch((err) => {
                if (!cancelled) {
                    setError(
                        err instanceof Error
                            ? err.message
                            : "Не удалось загрузить попытку."
                    );
                }
            })
            .finally(() => {
                if (!cancelled) setIsLoading(false);
            });

        return () => {
            cancelled = true;
        };
    }, [attemptId, token]);

    useEffect(() => {
        if (checkedAuth && !token) {
            router.push("/login");
        }
    }, [checkedAuth, token, router]);

    const goToExercise = () => {
        if (typeof window !== "undefined") {
            localStorage.removeItem("current_attempt");
        }
        router.push(`/exercise?attempt=${attemptId}`);
    };

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto w-full py-10 space-y-6 px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px]">
                <div className="flex items-center justify-between">
                    <div>
                        <p className="text-sm text-slate-600">
                            Попытка #{Number.isNaN(attemptId) ? "—" : attemptId}
                        </p>
                        <h1 className="text-2xl font-semibold">Детали попытки</h1>
                    </div>
                    <div className="flex gap-2">
                        <Button
                            onClick={() => router.push("/attempts")}
                            className="bg-white text-slate-800 border border-slate-300 shadow-sm hover:bg-slate-100"
                        >
                            К списку попыток
                        </Button>
                        <Button
                            onClick={goToExercise}
                            className="bg-[#4c87ff] hover:bg-[#3a6fde] text-white shadow"
                        >
                            Повторить попытку
                        </Button>
                    </div>
                </div>

                {error && (
                    <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                        {error}
                    </div>
                )}

                <div className="rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3">
                    {isLoading && <p>Загрузка...</p>}
                    {!isLoading && attempt && (
                        <>
                            <p className="text-lg font-semibold">
                                Попытка {attempt.attempt_num}
                            </p>
                            <p className="text-sm text-slate-700">
                                Статус: {attempt.completed_at ? "Завершена" : "В процессе"}
                            </p>
                            {attempt.completed_at && (
                                <p className="text-sm text-slate-700">
                                    Завершено: {attempt.completed_at}
                                </p>
                            )}
                        </>
                    )}
                    {!isLoading && !attempt && !error && (
                        <p className="text-sm text-slate-700">
                            Попытка не найдена или нет доступа.
                        </p>
                    )}
                </div>

                {attempt && (
                    <div className="space-y-6">
                        <div className="space-y-3 rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm">
                            <h2 className="text-lg font-semibold">Чтение</h2>
                            <div className="rounded-md border border-slate-200 bg-slate-50 px-3 py-3 text-sm leading-relaxed">
                                {attempt.reading_exercise.content}
                            </div>
                            <div className="space-y-2 text-sm">
                                {Object.entries(attempt.reading_exercise.questions).map(
                                    ([key, question]) => (
                                        <div key={key}>
                                            <p className="font-medium">
                                                Вопрос {key}: {question}
                                            </p>
                                            <p className="text-slate-600">
                                                Ответ пользователя: не хранится (отправляется на проверку сразу).
                                            </p>
                                        </div>
                                    )
                                )}
                            </div>
                        </div>

                        <div className="space-y-3 rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm">
                            <h2 className="text-lg font-semibold">Эссе</h2>
                            <p className="font-medium">Тема: {attempt.essay_exercise.essay_theme}</p>
                            <p className="text-slate-700">{attempt.essay_exercise.essay_rules}</p>
                            <p className="text-sm text-slate-600">
                                Текст пользователя здесь не хранится; для проверки используйте страницу упражнений.
                            </p>
                        </div>

                        <div className="flex gap-2">
                            <Link
                                href="/attempts"
                                className="rounded-md bg-white text-slate-800 border border-slate-300 px-4 py-2 text-sm font-semibold shadow hover:bg-slate-100"
                            >
                                Назад к списку
                            </Link>
                            <Button
                                onClick={goToExercise}
                                className="bg-[#4c87ff] hover:bg-[#3a6fde] text-white px-4 py-2 text-sm font-semibold shadow"
                            >
                                Перейти к попытке
                            </Button>
                        </div>
                    </div>
                )}
            </section>
        </main>
    );
}
