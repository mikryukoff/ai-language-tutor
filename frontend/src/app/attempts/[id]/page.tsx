"use client";

import { useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { Header } from "@/components/ui/header";
import { getAttemptResults, getToken, AttemptWithResults } from "@/lib/api";

export default function AttemptDetailsPage() {
    const params = useParams();
    const router = useRouter();
    const attemptId = useMemo(() => Number(params?.id), [params]);

    const [token, setToken] = useState<string | null>(null);
    const [checkedAuth, setCheckedAuth] = useState(false);
    const [attempt, setAttempt] = useState<AttemptWithResults | null>(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        setToken(getToken());
        setCheckedAuth(true);
    }, []);

    useEffect(() => {
        if (checkedAuth && !token) {
            router.push("/login");
        }
    }, [checkedAuth, token, router]);

    useEffect(() => {
        if (!token || Number.isNaN(attemptId)) return;
        let cancelled = false;

        const load = async () => {
            setIsLoading(true);
            setError(null);
            try {
                const data = await getAttemptResults(attemptId, token);
                if (!cancelled) setAttempt(data);
            } catch (err) {
                if (!cancelled) {
                    setError(
                        err instanceof Error
                            ? err.message
                            : "Не удалось загрузить результаты попытки."
                    );
                }
            } finally {
                if (!cancelled) setIsLoading(false);
            }
        };

        load();
        return () => {
            cancelled = true;
        };
    }, [attemptId, token]);

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />
            <section className="mx-auto w-full py-10 space-y-8 px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px]">
                <div className="flex items-center justify-between">
                    <div className="space-y-2">
                        <p className="text-sm text-slate-600">История попытки</p>
                        <h1 className="text-2xl font-semibold">
                            {Number.isNaN(attemptId) ? "..." : `Попытка ${attemptId}`}
                        </h1>
                    </div>
                    <button
                        type="button"
                        onClick={() => router.push("/attempts")}
                        className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-800 shadow-sm hover:bg-slate-100"
                    >
                        Вернуться к попыткам
                    </button>
                </div>

                {error && (
                    <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                        {error}
                    </div>
                )}
                {isLoading && (
                    <div className="rounded-md border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 shadow-sm">
                        Загружаем данные…
                    </div>
                )}

                {attempt && (
                    <div className="space-y-8">
                        <div className="space-y-4">
                            <h2 className="text-xl font-semibold">Чтение</h2>
                            {attempt.reading_results.length === 0 ? (
                                <div className="rounded-md border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 shadow-sm">
                                    Результатов по чтению нет.
                                </div>
                            ) : (
                                attempt.reading_results.map((res, idx) => (
                                    <div
                                        key={`${res.attempt_id}-${idx}`}
                                        className="rounded-md border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3"
                                    >
                                        <h3 className="text-lg font-semibold">Ответы</h3>
                                        <ul className="space-y-3 text-sm">
                                            {res.answers_result.map((item, i) => (
                                                <li key={`${item.question}-${i}`} className="space-y-1">
                                                    <p className="font-medium text-slate-900">
                                                        {item.question}
                                                    </p>
                                                    <p className="text-slate-700">
                                                        Ответ пользователя: {item.user_answer || "—"}
                                                    </p>
                                                    <p
                                                        className={
                                                            item.is_correct ? "text-green-700" : "text-red-700"
                                                        }
                                                    >
                                                        {item.is_correct ? "Верно" : "Есть ошибки"}
                                                    </p>
                                                    {item.ai_feedback && (
                                                        <p className="text-slate-700">
                                                            Комментарий: {item.ai_feedback}
                                                        </p>
                                                    )}
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                ))
                            )}
                        </div>

                        <div className="space-y-4">
                            <h2 className="text-xl font-semibold">Эссе</h2>
                            {attempt.essay_results.length === 0 ? (
                                <div className="rounded-md border border-slate-200 bg-white px-4 py-3 text-sm text-slate-700 shadow-sm">
                                    Результатов эссе нет.
                                </div>
                            ) : (
                                attempt.essay_results.map((res, idx) => (
                                    <div
                                        key={`${res.attempt_id}-${idx}`}
                                        className="rounded-md border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3"
                                    >
                                        <div className="space-y-1">
                                            <p className="text-sm text-slate-700">Тема: {res.essay_theme}</p>
                                            <p className="text-sm text-slate-700">Правила: {res.essay_rules}</p>
                                            <p className="font-semibold text-slate-900">Ответ пользователя:</p>
                                            <p className="whitespace-pre-line text-slate-800">{res.user_essay}</p>
                                            <p className="text-sm text-slate-700">
                                                Слов: {res.word_count ?? 0} из {res.target_words ?? 100}
                                            </p>
                                        </div>
                                        {res.essay_result.length === 0 ? (
                                            <p className="text-sm text-slate-700">Ошибки не найдены.</p>
                                        ) : (
                                            <div className="space-y-2 text-sm">
                                                {res.essay_result.map((item, i) => (
                                                    <div
                                                        key={`${item.error_fragment}-${i}`}
                                                        className="rounded-md border border-slate-200 bg-slate-50 px-3 py-2"
                                                    >
                                                        <p className="font-medium underline">
                                                            {item.error_fragment}
                                                        </p>
                                                        <p className="text-xs font-semibold text-slate-700">
                                                            Тип: {item.error_type}
                                                        </p>
                                                        <p className="text-slate-800">{item.explanation}</p>
                                                        {item.correction && (
                                                            <p className="text-green-700">
                                                                Исправление: {item.correction}
                                                            </p>
                                                        )}
                                                    </div>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                ))
                            )}
                        </div>
                    </div>
                )}
            </section>
        </main>
    );
}
