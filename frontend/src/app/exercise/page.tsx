import Image from "next/image";
import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";

type AnswerStatus = "neutral" | "error" | "success";
type EssayState = "empty" | "progress" | "rules" | "result";

const micIcon = <span aria-hidden className="text-lg text-slate-700">🎤</span>;

function AnswerBadge({
    status,
    text,
}: {
    status: AnswerStatus;
    text: string;
}) {
    if (status === "neutral") return null;
    const isError = status === "error";
    return (
        <span
            className={`inline-flex items-center gap-2 rounded-md px-3 py-1 text-sm font-medium ${
                isError ? "bg-[#dc6b6b] text-white" : "bg-[#62b883] text-white"
            }`}
        >
            {text}
            <span aria-hidden className="text-base">
                {isError ? "✕" : "✓"}
            </span>
        </span>
    );
}

function WordProgress({
    current,
    total,
}: {
    current: number;
    total: number;
}) {
    const percent = Math.min(100, Math.max(0, (current / total) * 100));
    return (
        <div className="space-y-2">
            <div className="h-2 w-full rounded-full bg-[#2e3b4f] overflow-hidden">
                <div
                    className="h-full bg-[#62b883]"
                    style={{ width: `${percent}%` }}
                />
            </div>
            <div className="flex items-center justify-between text-base text-slate-700">
                <span className="text-transparent">.</span>
                <span>
                    {current} / {total} слов набрано
                </span>
                <span>{micIcon}</span>
            </div>
        </div>
    );
}

function EssayRules() {
    return (
        <div className="rounded-lg border border-[#2e3b4f] bg-white/80 px-4 py-3 text-sm text-slate-800 max-w-lg">
            <p>Минимальное количество слов для упражнения: 100 слов</p>
            <div className="mt-3">
                <p>Структура мини-сочинения:</p>
                <ul className="list-disc list-inside pl-1">
                    <li>введение</li>
                    <li>основная часть</li>
                    <li>заключение</li>
                </ul>
            </div>
            <p className="mt-3">
                Кнопка «микрофон» — начать/остановить голосовой ввод
            </p>
        </div>
    );
}

export default function ExercisePage() {
    // Для предпросмотра поменяйте значения ниже
    const answerState: AnswerStatus = "neutral"; // "error" | "success"
    const essayState: EssayState = "empty"; // "progress" | "rules" | "result"
    const wordsCurrent =
        essayState === "progress"
            ? 70
            : essayState === "result"
            ? 106
            : 0;

    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto max-w-5xl w-full px-6 py-10 flex-1 space-y-12">
                <div className="space-y-8">
                    <h1 className="text-xl font-medium">
                        Упражнение 1. Прочитай текст и ответь на вопросы
                    </h1>

                    <div className="rounded-xl border border-[#2e3b4f] bg-white text-center text-lg font-medium py-10 px-4 shadow-sm">
                        ТЕКСТ
                    </div>

                    <div className="space-y-6">
                        <h2 className="text-lg font-semibold uppercase tracking-wide">
                            ВОПРОСЫ:
                        </h2>

                        {[1, 2, 3].map((item) => {
                            const status: AnswerStatus =
                                item === 1 ? answerState : "neutral";
                            return (
                                <div key={item} className="space-y-2">
                                    <input
                                        type="text"
                                        className="w-full rounded-none border border-[#c3d2f1] bg-white/80 px-2 py-1 text-base text-slate-800 focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                                    />
                                    <div className="flex items-center gap-3">
                                        <span className="text-base">
                                            Ответ:{" "}
                                            {status === "neutral" &&
                                                "___________"}
                                        </span>
                                        <AnswerBadge
                                            status={status}
                                            text="Ответответ ответ"
                                        />
                                        <div>{micIcon}</div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>

                    <div className="flex justify-end">
                        <Button className="bg-[#4c87ff] hover:bg-[#3a6fde] text-lg text-slate-900 px-6 py-3 rounded-2xl shadow">
                            Проверить
                        </Button>
                    </div>
                </div>

                <div className="border-t border-slate-200 pt-8 space-y-6">
                    <div className="space-y-2">
                        <h2 className="text-xl font-medium">
                            Упражнение 2. Мини-сочинение
                        </h2>
                        <p className="text-lg text-slate-700">
                            Тема мини сочинения
                        </p>
                        {essayState !== "result" && (
                            <button className="text-sm text-slate-700 underline underline-offset-2">
                                Правила для упражнения
                            </button>
                        )}
                        {essayState === "rules" && <EssayRules />}
                    </div>

                    {essayState === "result" ? (
                        <Exercise2Result />
                    ) : (
                        <div className="space-y-6">
                            <div className="rounded-xl border border-[#2e3b4f] bg-white text-center text-xl font-medium py-12 px-4 shadow-sm">
                                Текст
                            </div>
                            <div className="grid grid-cols-[1fr_auto] items-center gap-4">
                                <WordProgress current={wordsCurrent} total={100} />
                                <Button className="bg-[#4c87ff] hover:bg-[#3a6fde] text-slate-900">
                                    Проверить
                                </Button>
                            </div>
                        </div>
                    )}

                    <div className="pt-4">
                        <Button className="w-full bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800 text-lg rounded-2xl shadow">
                            Закончить тренировку
                        </Button>
                    </div>
                </div>
            </section>
        </main>
    );
}

function Exercise2Result() {
    return (
        <div className="space-y-6">
            <div className="grid grid-cols-1 sm:grid-cols-[1fr_auto] gap-4 items-start">
                <div className="space-y-2 text-slate-800 text-base">
                    <p className="text-lg font-medium">Тема мини сочинения</p>
                    <p>Набрано слов: 106</p>
                    <p className="text-red-600">Ошибки: Всего 8</p>
                    <p className="text-indigo-600 underline underline-offset-2">
                        Грамматические ошибки: 4
                    </p>
                    <p className="text-[#e38d00] underline underline-offset-2">
                        Лексические ошибки: 2
                    </p>
                    <p className="text-red-500 underline underline-offset-2">
                        Орфографические ошибки: 2
                    </p>
                </div>
                <div className="relative flex justify-center">
                    <div className="absolute -top-6 right-4 bg-white border border-[#4c87ff] rounded-2xl px-4 py-3 text-sm text-slate-700 shadow-sm">
                        Очень хорошо! Помни, ошибки — часть обучения, поэтому не
                        расстраивайся.
                    </div>
                    <Image
                        src="/fifi-robot.svg"
                        alt="Помощник Фифи"
                        width={140}
                        height={160}
                        className="drop-shadow"
                    />
                </div>
            </div>

            <div className="rounded-lg border border-[#2e3b4f] bg-white/90 p-4 text-sm text-slate-800 leading-6">
                <p>
                    Hi Alex! My name is Anna and I study at a language school. I
                    really like art and museums. I didn&apos;t went to the museum
                    last weekend, however I am loving the paintings there.{" "}
                    <span className="text-purple-700">[Грамм]</span> Also yesterday
                    I visited a new exibition with my classmates, and it was very{" "}
                    <span className="text-red-600">interesting</span>.{" "}
                    <span className="text-[#e38d00]">[Орф]</span>{" "}
                    <span className="text-purple-700">[Лекс]</span> We saw many
                    pictures, but one of them was extremely beautiful, it really
                    impressed me. <span className="text-[#e38d00]">[Орф]</span>{" "}
                    <span className="text-purple-700">[Грамм]</span> The guide told
                    us about artists, but some facts were pretty{" "}
                    <span className="text-red-600">boring</span>ful, so we didn&apos;t{" "}
                    <span className="text-purple-700">listened</span> carefully.{" "}
                    <span className="text-purple-700">[Лекс]</span>{" "}
                    <span className="text-purple-700">[Грамм]</span> Next month I
                    plan to visit another museum, because I want to learn more
                    about modern art.
                </p>
            </div>

            <div className="space-y-4 text-sm leading-6">
                <div className="text-indigo-600">
                    <p className="font-medium">Грамматические ошибки</p>
                    <p>
                        didn&apos;t went — После didn&apos;t всегда ставим глагол в
                        начальной форме.
                    </p>
                    <p>Правильно будет didn’t go, а не didn’t went.</p>
                    <p className="mt-2">I am loving — пояснения</p>
                    <p>Правильно будет ...</p>
                    <p className="mt-2">didn’t listened — пояснения</p>
                    <p>Правильно будет ..</p>
                </div>

                <div className="text-[#e38d00]">
                    <p className="font-medium">Лексические ошибки</p>
                    <hr className="my-2 border-slate-300" />
                </div>

                <div className="text-red-600">
                    <p className="font-medium">Орфографические ошибки</p>
                    <hr className="my-2 border-slate-300" />
                </div>
            </div>

            <div>
                <Button className="w-full bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800 text-lg rounded-2xl shadow">
                    Закончить тренировку
                </Button>
            </div>
        </div>
    );
}
