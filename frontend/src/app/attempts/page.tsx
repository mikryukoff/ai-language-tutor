import Link from "next/link";
import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";

const attempts = [
    { id: 1, title: "Попытка 1" },
    { id: 2, title: "Попытка 2" },
];

export default function AttemptsPage() {
    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />

            <section className="mx-auto max-w-5xl w-full px-6 py-10 space-y-10">
                <h1 className="text-2xl font-semibold">История попыток</h1>

                <div className="border border-[#2e3b4f] bg-white">
                    <div className="grid grid-cols-[2fr_1.5fr_1.5fr] border-b border-[#2e3b4f] bg-white/70 text-lg font-medium">
                        <div className="px-4 py-3 border-r border-[#2e3b4f]">
                            Попытка
                        </div>
                        <div className="px-4 py-3 border-r border-[#2e3b4f] text-center">
                            Повторить
                        </div>
                        <div className="px-4 py-3 text-center">Статистика</div>
                    </div>

                    {attempts.map((attempt, idx) => (
                        <div
                            key={attempt.id}
                            className="grid grid-cols-[2fr_1.5fr_1.5fr] border-b border-[#2e3b4f] last:border-b-0"
                        >
                            <div className="px-4 py-4 border-r border-[#2e3b4f] text-lg">
                                {attempt.title}
                            </div>
                            <div className="px-4 py-4 border-r border-[#2e3b4f] flex items-center justify-center">
                                <Button className="bg-transparent text-slate-800 hover:bg-slate-100 border border-[#2e3b4f] rounded-md px-4 py-2 shadow-none">
                                    Повторить
                                </Button>
                            </div>
                            <div className="px-4 py-4 flex items-center justify-center">
                                <Link
                                    href="#stats"
                                    className="text-slate-800 underline underline-offset-2"
                                >
                                    Статистика
                                </Link>
                            </div>
                        </div>
                    ))}
                </div>

                <div id="stats" className="border-t-8 border-[#1f1f1f] pt-10 space-y-8">
                    <h2 className="text-xl font-semibold">
                        Статистика попытки №x
                    </h2>

                    <div className="border border-[#2e3b4f] divide-x divide-[#2e3b4f] bg-white">
                        <div className="grid grid-cols-2 text-center text-base font-medium">
                            <div className="px-4 py-3">
                                Упражнение 1
                                <div className="text-sm text-slate-700">
                                    (количество верных ответов)
                                </div>
                            </div>
                            <div className="px-4 py-3">
                                Упражнение 2
                                <div className="text-sm text-slate-700">
                                    (количество ошибок)
                                </div>
                            </div>
                        </div>
                        <div className="grid grid-cols-2 text-center text-2xl border-t border-[#2e3b4f]">
                            <div className="px-4 py-4">1 / 3</div>
                            <div className="px-4 py-4">10</div>
                        </div>
                    </div>
                </div>
            </section>
        </main>
    );
}
