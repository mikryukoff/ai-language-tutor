"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";
import { API_BASE_URL, buildAuthHeaders, getToken } from "@/lib/api";

type ReadingExercise = {
    content: string;
    questions: Record<string, string>;
};

type EssayExercise = {
    essay_theme: string;
    essay_rules: string;
};

type AttemptResponse = {
    attempt_num: number;
    reading_exercise: ReadingExercise;
    essay_exercise: EssayExercise;
};

type ReadingAnswerResult = {
    question: string;
    user_answer: string;
    is_correct?: boolean;
    ai_feedback?: string;
};

type ReadingResultResponse = {
    attempt_id: number;
    answers_result: ReadingAnswerResult[];
};

type EssayResultItem = {
    error_fragment: string;
    error_type: string;
    explanation: string;
    correction: string;
};

type EssayResultResponse = {
    essay_theme: string;
    essay_rules: string;
    attempt_id: number;
    user_essay: string;
    essay_result: EssayResultItem[];
};

const STUB_READING_EXERCISE: ReadingExercise = {
    content:
        "London is one of the most visited cities in the world. People come to see its museums, parks, and the famous River Thames. The weather is often rainy, so locals always carry an umbrella.",
    questions: {
        "1": "Почему люди приезжают в Лондон?",
        "2": "Что часто делают местные жители из-за погоды?",
        "3": "Как называется река в Лондоне?",
    },
};

const STUB_ESSAY_EXERCISE: EssayExercise = {
    essay_theme: "Моя любимая поездка",
    essay_rules: "Расскажи, куда ты ездил в последний раз, что понравилось и почему.",
};

const STUB_ATTEMPT: AttemptResponse = {
    attempt_num: 1,
    reading_exercise: STUB_READING_EXERCISE,
    essay_exercise: STUB_ESSAY_EXERCISE,
};

const DEFAULT_ESSAY_TEXT =
    "Hi Alex! My name is Anna and I study at a language school. I really like art and museums. I didn’t went to the museum last weekend, however I am loving the paintings there. Also yesterday I visited a new exhibition with my classmates, and it was very interesting. We saw many pictures, but one of them was extremely beautiful, it really impressed me. The guide told us about artists, but some facts were pretty boring, so we didn’t listen carefully. Next month I plan to visit another museum, because I want to learn more about modern art.";

export default function ExercisePage() {
    const [token, setToken] = useState<string | null>(null);
    const [attempt, setAttempt] = useState<AttemptResponse | null>(null);
    const [readingAnswers, setReadingAnswers] = useState<Record<string, string>>(
        {}
    );
    const [readingResult, setReadingResult] = useState<ReadingAnswerResult[] | null>(
        null
    );
    const [essayText, setEssayText] = useState("");
    const [essayResult, setEssayResult] = useState<EssayResultResponse | null>(null);
    const [isRecording, setIsRecording] = useState(false);
    const [recordError, setRecordError] = useState<string | null>(null);
    const [recordedAudioUrl, setRecordedAudioUrl] = useState<string | null>(null);
    const recorderRef = useRef<MediaRecorder | null>(null);
    const streamRef = useRef<MediaStream | null>(null);
    const [isLoadingAttempt, setIsLoadingAttempt] = useState(false);
    const [isEnding, setIsEnding] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [info, setInfo] = useState<string | null>(null);

    useEffect(() => {
        setToken(getToken());
    }, []);

    const authHeader = useMemo(() => buildAuthHeaders(token), [token]);

    const startAttempt = useCallback(async () => {
        setIsLoadingAttempt(true);
        setError(null);
        setInfo(null);
        setReadingResult(null);
        setEssayResult(null);

        try {
            const data: AttemptResponse = STUB_ATTEMPT;
            setAttempt(data);

            const initialAnswers: Record<string, string> = {};
            Object.keys(data.reading_exercise.questions).forEach((key) => {
                initialAnswers[key] = "";
            });
            setReadingAnswers(initialAnswers);
            setEssayText(DEFAULT_ESSAY_TEXT);
        } catch (err) {
            setError(
                err instanceof Error ? err.message : "Не удалось начать попытку"
            );
        } finally {
            setIsLoadingAttempt(false);
        }
    }, [authHeader]);

    useEffect(() => {
        if (authHeader) {
            startAttempt();
        }
    }, [authHeader, startAttempt]);

    const stopRecording = useCallback(() => {
        if (recorderRef.current && recorderRef.current.state !== "inactive") {
            recorderRef.current.stop();
        }
    }, []);

    const startRecording = useCallback(async () => {
        setRecordError(null);
        setRecordedAudioUrl(null);

        if (
            typeof window === "undefined" ||
            !(window as any).MediaRecorder ||
            !navigator.mediaDevices?.getUserMedia
        ) {
            setRecordError("Браузер не поддерживает запись аудио");
            return;
        }

        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            streamRef.current = stream;

            const recorder = new MediaRecorder(stream);
            recorderRef.current = recorder;

            const chunks: BlobPart[] = [];
            recorder.ondataavailable = (e) => {
                if (e.data && e.data.size > 0) {
                    chunks.push(e.data);
                }
            };

            recorder.onstop = () => {
                const blob = new Blob(chunks, { type: "audio/webm" });
                const url = URL.createObjectURL(blob);
                setRecordedAudioUrl(url);
                setEssayText((prev) =>
                    prev
                        ? `${prev}\n\n[Распознанный текст из записи (заглушка)]`
                        : "[Распознанный текст из записи (заглушка)]"
                );
                stream.getTracks().forEach((t) => t.stop());
                recorderRef.current = null;
                streamRef.current = null;
                setIsRecording(false);
            };

            recorder.start();
            setIsRecording(true);
        } catch (err) {
            setRecordError(
                err instanceof Error ? err.message : "Не удалось начать запись"
            );
            setIsRecording(false);
        }
    }, []);

    useEffect(() => {
        return () => {
            stopRecording();
            streamRef.current?.getTracks().forEach((t) => t.stop());
        };
    }, [stopRecording]);

    const handleEndAttempt = async () => {
        if (!attempt) return;
        setIsEnding(true);
        setError(null);
        const readingResultsStub: ReadingAnswerResult[] = Object.entries(
            attempt.reading_exercise.questions
        ).map(([key, question], idx) => ({
            question,
            user_answer: readingAnswers[key] || "—",
            is_correct: idx % 2 === 0,
        }));
        setReadingResult(readingResultsStub);
        setInfo("Результаты проверки (заглушка): отмечено, что верно, а что нет.");
        setIsEnding(false);
    };

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto w-full py-10 space-y-10 px-4 md:px-12 lg:px-20 xl:px-[180px] 2xl:px-[240px]">
                <div className="flex items-center justify-between">
                    <h1 className="text-2xl font-semibold">
                        Попытка {attempt ? attempt.attempt_num : "..."}
                    </h1>
                    <Button
                        className="bg-white text-slate-800 border border-slate-300 shadow-sm hover:bg-slate-100"
                        onClick={startAttempt}
                        disabled={isLoadingAttempt}
                    >
                        {isLoadingAttempt ? "Загружаем..." : "Новая попытка"}
                    </Button>
                </div>

                {error && (
                    <div className="rounded-md border border-red-300 bg-red-50 px-4 py-3 text-sm text-red-700">
                        {error}
                    </div>
                )}
                {info && (
                    <div className="rounded-md border border-green-300 bg-green-50 px-4 py-3 text-sm text-green-700">
                        {info}
                    </div>
                )}

                <div className="space-y-8">
                    <div className="space-y-4">
                        <h2 className="text-xl font-semibold">Чтение</h2>
                        <div className="rounded-lg border border-[#2e3b4f] bg-white px-4 py-4 text-base leading-relaxed shadow-sm">
                            {attempt?.reading_exercise.content || "Текст загружается..."}
                        </div>

                        <div className="space-y-6">
                            {attempt &&
                                Object.entries(attempt.reading_exercise.questions).map(
                                    ([key, question]) => (
                                        <div key={key} className="space-y-2">
                                            <p className="font-medium">
                                                Вопрос {key}: {question}
                                            </p>
                                            <input
                                                type="text"
                                                value={readingAnswers[key] ?? ""}
                                                onChange={(e) =>
                                                    setReadingAnswers((prev) => ({
                                                        ...prev,
                                                        [key]: e.target.value,
                                                    }))
                                                }
                                                className="w-full rounded-md border border-[#c3d2f1] bg-white/80 px-3 py-2 text-base text-slate-800 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                                            />
                                        </div>
                                    )
                                )}
                        </div>

                        {readingResult && (
                            <div className="rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3">
                                <h3 className="text-lg font-semibold">Результаты чтения</h3>
                                <ul className="space-y-3 text-sm">
                                    {readingResult.map((item, idx) => (
                                        <li key={idx} className="space-y-1">
                                            <p className="font-medium text-slate-900">
                                                {item.question}
                                            </p>
                                            <p className="text-slate-700">
                                                Ваш ответ: {item.user_answer || "—"}
                                            </p>
                                            {item.is_correct !== undefined && (
                                                <p
                                                    className={
                                                        item.is_correct
                                                            ? "text-green-700"
                                                            : "text-red-700"
                                                    }
                                                >
                                                    {item.is_correct
                                                        ? "Ответ верный"
                                                        : "Ответ неверный"}
                                                </p>
                                            )}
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
                                Тема: {attempt?.essay_exercise.essay_theme || "Тема мини-сочинения (заглушка)"}
                            </p>
                            <p className="text-slate-700">
                                {attempt?.essay_exercise.essay_rules ||
                                    "Правила для упражнения (заглушка)"}
                            </p>
                            <p className="text-sm text-slate-600">
                                Можно ввести текст вручную или надиктовать через микрофон (заглушка).
                            </p>
                        </div>

                        <div className="flex flex-wrap items-center gap-3">
                            <Button
                                type="button"
                                onClick={isRecording ? stopRecording : startRecording}
                                className={
                                    isRecording
                                        ? "bg-red-500 hover:bg-red-600 text-white px-5 py-2 rounded-xl shadow"
                                        : "bg-[#4c87ff] hover:bg-[#3a6fde] text-white px-5 py-2 rounded-xl shadow"
                                }
                            >
                                {isRecording ? "Остановить запись" : "Записать с микрофона"}
                            </Button>
                            {recordedAudioUrl && (
                                <audio controls className="h-10">
                                    <source src={recordedAudioUrl} type="audio/webm" />
                                    Ваш браузер не поддерживает прослушивание аудио.
                                </audio>
                            )}
                            {recordError && (
                                <span className="text-sm text-red-600">{recordError}</span>
                            )}
                        </div>

                        <textarea
                            value={essayText}
                            rows={8}
                            onChange={(e) => setEssayText(e.target.value)}
                            className="w-full rounded-lg border border-[#2e3b4f] bg-white px-4 py-3 text-base text-slate-800 shadow-sm"
                        />

                        {essayResult && (
                            <div className="rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3">
                                <h3 className="text-lg font-semibold">Результаты эссе</h3>
                                <div className="space-y-2 text-sm text-slate-800">
                                    {essayResult.essay_result.length === 0 && (
                                        <p>Ошибок не найдено.</p>
                                    )}
                                    {essayResult.essay_result.map((item, idx) => (
                                        <div
                                            key={`${item.error_fragment}-${idx}`}
                                            className="rounded-md border border-slate-200 bg-slate-50 px-3 py-2"
                                        >
                                            <p className="font-medium text-red-700">
                                                Фрагмент: {item.error_fragment}
                                            </p>
                                            <p className="text-slate-700">
                                                Тип: {item.error_type}
                                            </p>
                                            <p className="text-slate-700">
                                                Объяснение: {item.explanation}
                                            </p>
                                            <p className="text-green-700">
                                                Правильно: {item.correction}
                                            </p>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}
                    </div>

                    <div className="flex justify-end">
                        <Button
                            className="bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800"
                            onClick={handleEndAttempt}
                            disabled={isEnding || !attempt}
                        >
                            {isEnding ? "Сохраняем..." : "Завершить"}
                        </Button>
                    </div>
                </div>
            </section>
        </main>
    );
}
