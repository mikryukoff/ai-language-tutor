"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { Header } from "@/components/ui/header";

type ReadingAnswer = {
    question: string;
    user_answer: string;
    is_correct: boolean;
};

type EssayError = {
    error_fragment: string;
    error_type: string;
    explanation: string;
    correction: string;
};

const READING_CONTENT =
    "My Weekend\nLast Saturday I went to the zoo with my family. We saw lions, monkeys and a big elephant. My favourite animal was the monkey because it was very funny. After the zoo, we ate ice cream and walked in the park. It was a great day!";

const READING_ANSWERS: ReadingAnswer[] = [
    { question: "Where did the girl go on Saturday?", user_answer: "to the park", is_correct: false },
    { question: "Which animal was her favourite?", user_answer: "the monkey", is_correct: true },
    { question: "What did the family eat after the zoo?", user_answer: "ice cream", is_correct: true },
];

const ESSAY_TEXT =
    "Hi Alex! My name is Anna and I study at a language school. I really like art and museums. I didn’t went to the museum last weekend, however I am loving the paintings there. Also yesterday I visited a new exibition with my classmates, and it was very interesting. We saw many pictures, but one of them was extremly beautiful, it really impresseded me. The guide told us about artists, but some facts were pretty boring, so we didn’t listened carefully. Next month I plan to visit another museum, because I want to learn more about modern art.";

const ESSAY_FEEDBACK: {
    title: string;
    color: string;
    items: EssayError[];
}[] = [
    {
        title: "Грамматические ошибки",
        color: "text-purple-600",
        items: [
            {
                error_fragment: "didn’t went",
                error_type: "Grammar",
                explanation: "После didn’t используем базовую форму глагола.",
                correction: "didn’t go",
            },
            {
                error_fragment: "I am loving",
                error_type: "Grammar",
                explanation: "Стативные глаголы обычно не ставим в Continuous.",
                correction: "I love the paintings there",
            },
            {
                error_fragment: "didn’t listened",
                error_type: "Grammar",
                explanation: "С did используем базовую форму без -ed.",
                correction: "didn’t listen",
            },
        ],
    },
    {
        title: "Лексические ошибки",
        color: "text-orange-500",
        items: [
            {
                error_fragment: "interessing",
                error_type: "Lexical",
                explanation: "Правильное написание слова — interesting.",
                correction: "interesting",
            },
            {
                error_fragment: "boringful",
                error_type: "Lexical",
                explanation: "Слова boringful нет, используй boring.",
                correction: "boring",
            },
        ],
    },
    {
        title: "Орфографические ошибки",
        color: "text-red-500",
        items: [
            {
                error_fragment: "exibition",
                error_type: "Spelling",
                explanation: "Пропущена буква h после x.",
                correction: "exhibition",
            },
            {
                error_fragment: "extremly",
                error_type: "Spelling",
                explanation: "Нужна буква e перед окончанием -ly.",
                correction: "extremely",
            },
        ],
    },
];

export default function AttemptDetails() {
    const params = useParams();
    const attemptId =
        typeof params?.id === "string"
            ? params.id
            : Array.isArray(params?.id)
            ? params?.id[0]
            : "—";

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto w-full py-10 space-y-8 px-4 md:px-12 lg:px-20 xl:px-[180px] 2xl:px-[240px]">
                <div className="flex items-center justify-between">
                    <h1 className="text-2xl font-semibold">Попытка {attemptId}</h1>
                    <Link
                        href="/attempts"
                        className="rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-800 shadow-sm hover:bg-slate-100"
                    >
                        Назад к историям
                    </Link>
                </div>

                <div className="space-y-6">
                    <div className="space-y-3">
                        <h2 className="text-xl font-semibold">Чтение</h2>
                        <div className="rounded-lg border border-[#2e3b4f] bg-white px-4 py-4 text-base leading-relaxed shadow-sm whitespace-pre-line">
                            {READING_CONTENT}
                        </div>

                        <div className="rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3">
                            <h3 className="text-lg font-semibold">Результаты чтения (заглушка)</h3>
                            <div className="space-y-3">
                                {READING_ANSWERS.map((item, idx) => (
                                    <div key={idx} className="space-y-1 rounded-lg border border-[#d9e2f7] bg-white px-4 py-3 shadow-sm">
                                        <p className="font-medium text-slate-900">{item.question}</p>
                                        <div
                                            className={`inline-flex items-center gap-2 rounded-md px-3 py-1 text-white text-sm font-semibold shadow-sm ${
                                                item.is_correct ? "bg-[#4caf50]" : "bg-[#e57373]"
                                            }`}
                                        >
                                            <span>{item.user_answer}</span>
                                            <span className="text-lg leading-none">{item.is_correct ? "✔" : "✕"}</span>
                                        </div>
                                        {!item.is_correct && (
                                            <p className="text-sm text-red-700">Ответ отмечен как неверный.</p>
                                        )}
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>

                    <div className="space-y-3 border-t border-slate-200 pt-6">
                        <h2 className="text-xl font-semibold">Эссе</h2>
                        <div className="rounded-lg border border-[#2e3b4f] bg-white px-4 py-4 text-base shadow-sm space-y-2">
                            <p className="font-semibold">Тема: Моя любимая поездка</p>
                            <p className="text-slate-700">
                                Правила: расскажи, куда ездил в последний раз, что понравилось и почему.
                            </p>
                        </div>

                        <textarea
                            value={ESSAY_TEXT}
                            readOnly
                            rows={8}
                            className="w-full rounded-lg border border-[#2e3b4f] bg-white px-4 py-3 text-base text-slate-800 shadow-sm"
                        />

                        <div className="rounded-lg border border-slate-200 bg-white px-4 py-4 shadow-sm space-y-3">
                            <h3 className="text-lg font-semibold">Результаты эссе</h3>
                            <div className="space-y-4 text-sm text-slate-800">
                                {ESSAY_FEEDBACK.map((block, idx) => (
                                    <div key={`${block.title}-${idx}`} className="space-y-2">
                                        <h4 className={`text-base font-semibold ${block.color}`}>
                                            {block.title}
                                        </h4>
                                        <div className="space-y-3">
                                            {block.items.map((item, innerIdx) => (
                                                <div
                                                    key={`${item.error_fragment}-${innerIdx}`}
                                                    className="rounded-md border border-slate-200 bg-slate-50 px-3 py-2"
                                                >
                                                    <p className="font-medium underline">
                                                        {item.error_fragment}
                                                    </p>
                                                    <p>{item.explanation}</p>
                                                    <p className="text-green-700">
                                                        Правильно: {item.correction}
                                                    </p>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                </div>
            </section>
        </main>
    );
}
