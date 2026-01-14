"use client";

import Image from "next/image";
import { useRouter } from "next/navigation";
import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";

export default function HomePage() {
    const router = useRouter();

    return (
        <main className="min-h-screen bg-[#eef4fb] text-[#1F2937] flex flex-col">
            <Header showLogout />
            <section className="flex-1 mx-auto w-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] py-12 flex flex-col lg:flex-row gap-12 items-center">
                <div className="flex-1 space-y-10 max-w-[720px] w-full">
                    <h1 className="text-[32px] lg:text-[36px] font-medium leading-tight">
                        Добро пожаловать в тренажёр английского!
                    </h1>
                    <p className="text-[22px] lg:text-[28px] leading-relaxed text-[#1F2937]">
                        Здесь в двух упражнениях ты потренируешь понимание текста и
                        научишься писать мини-сочинения.
                    </p>
                    <div className="space-y-6 text-[18px] lg:text-[20px] leading-relaxed text-[#1F2937] max-w-[720px]">
                        <div className="space-y-2">
                            <p className="font-semibold text-[20px] lg:text-[22px]">
                                Упражнение 1
                            </p>
                            <p>
                                Прочитай текст и ответь на вопросы. Фифи сразу подскажет,
                                что правильно, а что нет.
                            </p>
                        </div>
                        <div className="space-y-2">
                            <p className="font-semibold text-[20px] lg:text-[22px]">
                                Упражнение 2
                            </p>
                            <p>
                                Продиктуй мини-сочинение по теме. Фифи выделит ошибки,
                                покажет их количество и предложит улучшенные
                                формулировки.
                            </p>
                        </div>
                    </div>
                </div>
                <div className="flex-none ml-auto">
                    <div className="relative flex items-end justify-center min-h-[260px]">
                        <div className="absolute -top-20 right-0 sm:-top-20 sm:right-2 lg:-top-16 lg:right-4 bg-white border border-[#4c87ff] text-[#1F2937] rounded-[111px] w-[324px] h-[103px] px-6 py-3 text-[24px] leading-[32px] shadow-sm flex items-center justify-center text-center">
                            Привет, я твой помощник, Фифи
                        </div>
                        <Image
                            src="/fifi-robot.svg"
                            width={300}
                            height={300}
                            alt="Милый робот Фифи"
                            priority
                            className="drop-shadow-md -translate-x-10 md:-translate-x-14 lg:-translate-x-70 translate-y-10"
                        />
                    </div>
                </div>
            </section>
            <div className="w-full pb-12">
                <div className="mx-auto w-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] flex flex-col sm:flex-row gap-6 justify-between">
                    <Button
                        className="bg-[#4c87ff] hover:bg-[#3a6fde] text-[#1F2937] text-[28px] lg:text-[36px] font-medium px-8 rounded-[20px] shadow h-[70px]"
                        onClick={() => router.push("/attempts")}
                    >
                        История попыток
                    </Button>
                    <Button
                        className="bg-[#4c87ff] hover:bg-[#3a6fde] text-[#1F2937] text-[28px] lg:text-[36px] font-medium px-8 rounded-[20px] shadow h-[70px]"
                        onClick={() => router.push("/exercise")}
                    >
                        Начать тренировку
                    </Button>
                </div>
            </div>
        </main>
    );
}
