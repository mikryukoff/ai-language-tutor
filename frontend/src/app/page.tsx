import Image from "next/image";
import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";

export default function HomePage() {
    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800 flex flex-col">
            <Header />
            <section className="flex-1 mx-auto max-w-5xl w-full px-6 py-12 flex flex-col lg:flex-row gap-10">
                <div className="flex-1 space-y-6 lg:space-y-8">
                    <h1 className="text-4xl lg:text-5xl font-semibold leading-tight">
                        Добро пожаловать в тренажёр английского!
                    </h1>
                    <p className="text-lg leading-relaxed text-slate-700">
                        Здесь в двух упражнениях ты потренируешь понимание текста и
                        научишься писать мини-сочинения.
                    </p>
                    <div className="space-y-5 text-lg leading-relaxed text-slate-700">
                        <div className="space-y-2">
                            <p className="font-semibold">Упражнение 1</p>
                            <p>
                                Прочитай текст и ответь на вопросы. Фифи сразу покажет, что
                                правильно, а что нет.
                            </p>
                        </div>
                        <div className="space-y-2">
                            <p className="font-semibold">Упражнение 2</p>
                            <p>
                                Продиктуй мини-сочинение по теме. Фифи выделит ошибки,
                                покажет их количество и предложит улучшенные формулировки.
                            </p>
                        </div>
                    </div>
                </div>
                <div className="flex justify-center lg:justify-end flex-1">
                    <div className="relative flex flex-col items-center">
                        <div className="absolute -top-6 right-10 lg:right-20 bg-white border border-[#4c87ff] text-slate-700 rounded-2xl px-4 py-3 text-sm shadow-sm">
                            Привет, я твой помощник, Фифи
                        </div>
                        <Image
                            src="/fifi-robot.svg"
                            width={200}
                            height={240}
                            alt="Робот-помощник Фифи"
                            priority
                            className="drop-shadow-md"
                        />
                    </div>
                </div>
            </section>
            <div className="w-full pb-12">
                <div className="mx-auto max-w-5xl w-full px-6 flex flex-col sm:flex-row gap-4 justify-between">
                    <Button className="bg-[#4c87ff] hover:bg-[#3a6fde] text-white text-lg px-6 py-3 rounded-xl shadow">
                        История попыток
                    </Button>
                    <Button className="bg-[#4c87ff] hover:bg-[#3a6fde] text-white text-lg px-6 py-3 rounded-xl shadow">
                        Начать тренировку
                    </Button>
                </div>
            </div>
        </main>
    );
}
