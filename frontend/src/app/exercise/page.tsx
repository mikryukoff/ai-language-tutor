"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";
import {
    AttemptWithExercises,
    EssayResultResponse,
    ReadingAnswer,
    ReadingResultResponse,
    endAttempt,
    getAttempt,
    getToken,
    sendEssayResult,
    sendReadingResult,
    startAttempt,
} from "@/lib/api";

type PersistedAttempt = AttemptWithExercises;

function loadPersistedAttempt(): PersistedAttempt | null {
    if (typeof window === "undefined") return null;
    const raw = localStorage.getItem("current_attempt");
    if (!raw) return null;
    try {
        return JSON.parse(raw) as PersistedAttempt;
    } catch {
        return null;
    }
}

function persistAttempt(data: PersistedAttempt) {
    if (typeof window === "undefined") return;
    localStorage.setItem("current_attempt", JSON.stringify(data));
}

export default function ExercisePage() {
    const router = useRouter();
    const searchParams = useSearchParams();
    const attemptParam = searchParams?.get("attempt");

    const [token, setToken] = useState<string | null>(null);
    const [checkedAuth, setCheckedAuth] = useState(false);
    const [attempt, setAttempt] = useState<AttemptWithExercises | null>(null);
    const [isLoadingAttempt, setIsLoadingAttempt] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [info, setInfo] = useState<string | null>(null);

    const [readingAnswers, setReadingAnswers] = useState<Record<string, string>>({});
    const [readingResult, setReadingResult] = useState<ReadingResultResponse | null>(null);
    const [isSendingReading, setIsSendingReading] = useState(false);
    const [readingDictatingKey, setReadingDictatingKey] = useState<string | null>(null);

    const [essayText, setEssayText] = useState("");
    const [essayResult, setEssayResult] = useState<EssayResultResponse | null>(null);
    const [isSendingEssay, setIsSendingEssay] = useState(false);
    const [isDictating, setIsDictating] = useState(false);
    const dictationTextRef = useRef<string>("");
    const recognitionRef = useRef<SpeechRecognition | null>(null);

    const [isEnding, setIsEnding] = useState(false);

    useEffect(() => {
        setToken(getToken());
        setCheckedAuth(true);
    }, []);

    const initAnswers = useCallback((data: AttemptWithExercises) => {
        const initial: Record<string, string> = {};
        const qs = data.reading_exercise?.questions ?? {};
        Object.keys(qs).forEach((key) => {
            initial[key] = "";
        });
        setReadingAnswers(initial);
    }, []);

    const loadAttempt = useCallback(async () => {
        if (!token) {
            setError("Сначала войдите в аккаунт.");
            return;
        }

        setIsLoadingAttempt(true);
        setError(null);
        setInfo(null);
        setReadingResult(null);
        setEssayResult(null);

        try {
            const persisted = loadPersistedAttempt();
            let data: AttemptWithExercises | null = null;

            if (persisted && (!attemptParam || persisted.attempt_num === Number(attemptParam))) {
                data = persisted;
            }

            if (!data) {
                if (attemptParam) {
                    data = await getAttempt(Number(attemptParam), token);
                    persistAttempt(data);
                } else {
                    data = await startAttempt(token);
                    persistAttempt(data);
                    if (data.attempt_num && data.attempt_num !== Number(attemptParam)) {
                        router.replace(`/exercise?attempt=${data.attempt_num}`);
                    }
                }
            }

            setAttempt(data);
            initAnswers(data);
            setEssayText("");
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Не удалось загрузить попытку. Попробуйте снова."
            );
        } finally {
            setIsLoadingAttempt(false);
        }
    }, [attemptParam, initAnswers, router, token]);

    useEffect(() => {
        loadAttempt();
    }, [loadAttempt]);

    useEffect(() => {
        if (checkedAuth && !token) {
            router.push("/login");
        }
    }, [checkedAuth, token, router]);

    useEffect(() => {
        return () => {
            recognitionRef.current?.stop();
        };
    }, []);

    const readingQuestions = useMemo(
        () => attempt?.reading_exercise?.questions ?? {},
        [attempt]
    );

    const countWords = (text: string) => {
        const words = text.trim().match(/\b[\p{L}\p{N}'-]+\b/giu);
        return words ? words.length : 0;
    };
    const localWordCount = useMemo(() => countWords(essayText), [essayText]);
    const targetWords = 100;

    const errorTypeColor = (type?: string) => {
        if (!type) return "text-slate-600";
        const t = type.toLowerCase();
        if (t.includes("grammar")) return "text-red-700";
        if (t.includes("punct")) return "text-blue-700";
        if (t.includes("style")) return "text-orange-700";
        if (t.includes("struct")) return "text-purple-700";
        return "text-slate-600";
    };

    const handleSendReading = async () => {
        if (!attempt || !token) return;
        if (readingDictatingKey) {
            setError("Сначала остановите запись ответа, затем отправьте результат.");
            return;
        }
        setIsSendingReading(true);
        setError(null);
        setInfo(null);

        try {
            const answers: ReadingAnswer[] = Object.entries(readingQuestions).map(
                ([key, question]) => ({
                    question,
                    user_answer: readingAnswers[key] ?? "",
                })
            );
            const result = await sendReadingResult(
                attempt.attempt_num,
                answers,
                token
            );
            setReadingResult(result);
            setInfo("Ответы проверены. Смотрите комментарии ниже.");
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Не удалось отправить ответы на чтение."
            );
        } finally {
            setIsSendingReading(false);
        }
    };

    const handleSendEssay = async () => {
        if (!attempt || !token) return;
        if (!essayText.trim()) {
            setError("Пустой текст. Наберите или продиктуйте эссе перед отправкой.");
            return;
        }
        setIsSendingEssay(true);
        setError(null);
        setInfo(null);

        try {
            const result = await sendEssayResult(
                attempt.attempt_num,
                essayText,
                token
            );
            setEssayResult(result);
            setInfo("Эссе проверено. Смотрите фидбек ниже.");
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Не удалось отправить эссе. Попробуйте ещё раз."
            );
        } finally {
            setIsSendingEssay(false);
        }
    };

    const handleResetEssay = () => {
        recognitionRef.current?.stop();
        dictationTextRef.current = "";
        setEssayText("");
        setEssayResult(null);
        setIsDictating(false);
        setReadingDictatingKey(null);
        setInfo(null);
        setError(null);
    };

    const startDictation = useCallback(() => {
        setError(null);
        setReadingDictatingKey(null);
        setInfo("Запись запущена. Говорите, паузы можно делать свободно.");

        const SpeechRecognition =
            (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
        if (!SpeechRecognition) {
            setError("SpeechRecognition не поддерживается. Попробуйте Chrome.");
            setInfo(null);
            return;
        }

        recognitionRef.current?.stop();

        const recognition: SpeechRecognition = new SpeechRecognition();
        recognition.lang = "en-US";
        recognition.interimResults = true;
        recognition.continuous = true;

        dictationTextRef.current = essayText ? `${essayText} ` : "";

        recognition.onresult = (event: SpeechRecognitionEvent) => {
            let interim = "";
            for (let i = event.resultIndex; i < event.results.length; i++) {
                const res = event.results[i];
                const chunk = res[0].transcript;
                if (res.isFinal) {
                    dictationTextRef.current = `${dictationTextRef.current}${chunk} `;
                } else {
                    interim += chunk;
                }
            }
            setEssayText(`${dictationTextRef.current}${interim}`.trim());
        };

        recognition.onerror = () => {
            setError("Ошибка распознавания. Попробуйте снова.");
            setIsDictating(false);
            setInfo(null);
        };

        recognition.onend = () => {
            setIsDictating(false);
            setEssayText(dictationTextRef.current.trim());
            setInfo("Запись остановлена. Можно отправлять эссе.");
        };

        recognition.start();
        recognitionRef.current = recognition;
        setIsDictating(true);
    }, [essayText]);

    const stopDictation = useCallback(() => {
        recognitionRef.current?.stop();
    }, []);

    const clearReadingAnswer = useCallback((questionKey: string) => {
        recognitionRef.current?.stop();
        setReadingDictatingKey(null);
        setReadingAnswers((prev) => ({ ...prev, [questionKey]: "" }));
    }, []);

    const startReadingDictation = useCallback(
        (questionKey: string) => {
            setError(null);
            setInfo("Слушаем ответ. Говорите в микрофон.");

            const SpeechRecognition =
                (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
            if (!SpeechRecognition) {
                setError("SpeechRecognition недоступен. Попробуйте Chrome.");
                setInfo(null);
                return;
            }

            recognitionRef.current?.stop();
            const recognition: SpeechRecognition = new SpeechRecognition();
            recognition.lang = "en-US";
            recognition.interimResults = true;
            recognition.continuous = true;

            dictationTextRef.current = readingAnswers[questionKey]
                ? `${readingAnswers[questionKey]} `
                : "";

            recognition.onresult = (event: SpeechRecognitionEvent) => {
                let interim = "";
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    const res = event.results[i];
                    const chunk = res[0].transcript;
                    if (res.isFinal) {
                        dictationTextRef.current = `${dictationTextRef.current}${chunk} `;
                    } else {
                        interim += chunk;
                    }
                }
                const text = `${dictationTextRef.current}${interim}`.trim();
                setReadingAnswers((prev) => ({ ...prev, [questionKey]: text }));
            };

            recognition.onerror = () => {
                setError("Не удалось распознать речь. Попробуйте ещё раз.");
                setReadingDictatingKey(null);
                setInfo(null);
            };

            recognition.onend = () => {
                setReadingDictatingKey(null);
                setInfo("Запись остановлена. Ответ сохранен.");
            };

            recognition.start();
            recognitionRef.current = recognition;
            setReadingDictatingKey(questionKey);
            setIsDictating(false);
        },
        [readingAnswers]
    );

    const handleEndAttempt = async () => {
        if (!attempt || !token) return;
        setIsEnding(true);
        setError(null);
        setInfo(null);
        try {
            await endAttempt(attempt.attempt_num, token);
            if (typeof window !== "undefined") {
                localStorage.removeItem("current_attempt");
            }
            setInfo("Попытка завершена.");
            setAttempt(null);
            setReadingAnswers({});
            setEssayText("");
            setEssayResult(null);
            setReadingResult(null);
            router.push("/");
        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Не удалось завершить попытку."
            );
        } finally {
            setIsEnding(false);
        }
    };

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto w-full py-10 space-y-10 px-4 md:px-12 lg:px-20 xl:px-[180px] 2xl:px-[240px]">
                <div className="flex items-center justify-between">
                    <div>
                        <p className="text-sm text-slate-600">Текущая попытка</p>
                        <h1 className="text-2xl font-semibold">
                            {attempt ? `Попытка ${attempt.attempt_num}` : "..."}
                        </h1>
                    </div>
                </div>

                {info && (
                    <div className="rounded-md border border-green-300 bg-green-50 px-4 py-3 text-sm text-green-700">
                        {info}
                    </div>
                )}
                {error && (
                    <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                        {error}
                    </div>
                )}

                {attempt && (
                    <div className="space-y-8">
                        <div className="space-y-4">
                            <h2 className="text-xl font-semibold">Чтение</h2>
                            <div className="rounded-lg border border-[#2e3b4f] bg-white px-4 py-4 text-base leading-relaxed shadow-sm">
                                {attempt.reading_exercise?.content ?? "Упражнение по чтению недоступно."}
                            </div>

                            <div className="space-y-6">
                                {Object.entries(readingQuestions).map(([key, question]) => (
                                    <div key={key} className="space-y-2">
                                        <p className="font-medium">
                                            Вопрос {key}: {question}
                                        </p>
                                        <textarea
                                            value={readingAnswers[key] ?? ""}
                                            rows={2}
                                            readOnly
                                            className="w-full rounded-md border border-[#c3d2f1] bg-slate-50 px-3 py-2 text-base text-slate-800 shadow-sm"
                                            placeholder="Нажмите «Добавить ответ голосом» и произнесите ответ"
                                        />
                                        <div className="flex flex-wrap items-center gap-3">
                                            <Button
                                                type="button"
                                                onClick={() =>
                                                    readingDictatingKey === key
                                                        ? stopDictation()
                                                        : startReadingDictation(key)
                                                }
                                                className={
                                                    readingDictatingKey === key
                                                        ? "bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg shadow"
                                                        : "bg-[#4c87ff] hover:bg-[#3a6fde] text-white px-4 py-2 rounded-lg shadow"
                                                }
                                            >
                                                {readingDictatingKey === key
                                                    ? "Остановить запись"
                                                    : "Добавить ответ голосом"}
                                            </Button>
                                            <Button
                                                type="button"
                                                variant="outline"
                                                onClick={() => clearReadingAnswer(key)}
                                                className="px-4 py-2 rounded-lg shadow-sm border border-slate-300 bg-white hover:bg-slate-100 text-slate-800"
                                            >
                                                Сбросить ответ
                                            </Button>
                                        </div>
                                    </div>
                                ))}
                            </div>

                            <Button
                                type="button"
                                onClick={handleSendReading}
                                disabled={isSendingReading || isLoadingAttempt}
                                className="bg-[#4c87ff] hover:bg-[#3a6fde] text-white px-5 py-2 rounded-lg shadow"
                            >
                                {isSendingReading ? "Отправляем..." : "Проверить ответы"}
                            </Button>

                            {readingResult && (
                                <div className="rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3">
                                    <h3 className="text-lg font-semibold">Результаты по чтению</h3>
                                    <ul className="space-y-3 text-sm">
                                        {readingResult.answers_result.map((item, idx) => (
                                            <li key={idx} className="space-y-1">
                                                <p className="font-medium text-slate-900">
                                                    {item.question}
                                                </p>
                                                <p className="text-slate-700">
                                                    Ваш ответ: {item.user_answer || "—"}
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
                            )}
                        </div>

                        <div className="space-y-4 border-t border-slate-200 pt-6">
                            <h2 className="text-xl font-semibold">Эссе</h2>
                            <div className="rounded-lg border border-[#2e3b4f] bg-white px-4 py-4 text-base shadow-sm space-y-2">
                                <p className="font-semibold">
                                    Тема: {attempt.essay_exercise?.essay_theme ?? "—"}
                                </p>
                                <p className="text-slate-700">
                                    {attempt.essay_exercise?.essay_rules ?? "Правила недоступны."}
                                </p>
                            </div>

                            <textarea
                                value={essayText}
                                rows={10}
                                readOnly
                                className="w-full rounded-lg border border-[#2e3b4f] bg-white px-4 py-3 text-base text-slate-800 shadow-sm"
                                placeholder="Запишите эссе через диктовку"
                            />
                            <p className="text-sm text-slate-700">
                                Слов: {localWordCount} из {targetWords}
                            </p>

                            <div className="flex flex-wrap items-center gap-3">
                                <Button
                                    type="button"
                                    onClick={isDictating ? stopDictation : startDictation}
                                    className={
                                        isDictating
                                            ? "bg-red-500 hover:bg-red-600 text-white px-5 py-2 rounded-xl shadow"
                                            : "bg-[#4c87ff] hover:bg-[#3a6fde] text-white px-5 py-2 rounded-xl shadow"
                                    }
                                >
                                    {isDictating ? "Остановить запись" : "Записать эссе микрофоном"}
                                </Button>
                                <Button
                                    type="button"
                                    onClick={handleResetEssay}
                                    disabled={isSendingEssay || isLoadingAttempt}
                                    className="bg-white text-slate-800 border border-slate-300 px-5 py-2 rounded-xl shadow hover:bg-slate-100"
                                >
                                    Сбросить
                                </Button>
                                <Button
                                    type="button"
                                    onClick={handleSendEssay}
                                    disabled={isSendingEssay || isLoadingAttempt}
                                    className="bg-[#4c87ff] hover:bg-[#3a6fde] text-white px-5 py-2 rounded-xl shadow"
                                >
                                    {isSendingEssay ? "Отправляем..." : "Сдать эссе"}
                                </Button>
                            </div>

                            {essayResult && (
                                <div className="rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-4">
                                    <h3 className="text-lg font-semibold">Результаты по эссе</h3>
                                    <p className="text-sm text-slate-700">
                                        Слов: {essayResult.word_count ?? 0} из {essayResult.target_words ?? 100}
                                    </p>
                                    {essayResult.essay_result.length === 0 ? (
                                        <p className="text-sm text-slate-700">Ошибок не найдено.</p>
                                    ) : (
                                        <div className="space-y-3 text-sm text-slate-800">
                                            {essayResult.essay_result.map((item, idx) => (
                                                <div
                                                    key={`${item.error_fragment}-${idx}`}
                                                    className="rounded-md border border-slate-200 bg-slate-50 px-3 py-2"
                                                >
                                                    <p className="font-medium underline">{item.error_fragment}</p>
                                                    <p className={`text-xs font-semibold ${errorTypeColor(item.error_type)}`}>
                                                        Тип: {item.error_type || "unknown"}
                                                    </p>
                                                    <p>{item.explanation}</p>
                                                    {item.correction && (
                                                        <p className="text-green-700">Исправление: {item.correction}</p>
                                                    )}
                                                </div>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>

                        <div className="flex justify-end gap-3">
                            <Button
                                className="bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800"
                                onClick={handleEndAttempt}
                                disabled={isEnding || isLoadingAttempt}
                            >
                                {isEnding ? "Завершаем..." : "Завершить попытку"}
                            </Button>
                        </div>
                    </div>
                )}
            </section>
        </main>
    );
}
