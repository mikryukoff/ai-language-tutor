import Image from "next/image";
import { Button } from "@/components/ui/button";

export default function LoginPage() {
    return (
        <main className="min-h-screen bg-[#eef4fb] text-slate-800">
            <header className="w-full bg-[#4c87ff] text-white shadow-sm">
                <div className="mx-auto max-w-5xl px-6 py-4">
                    <div className="text-center text-lg font-medium">Вход</div>
                </div>
            </header>

            <section className="mx-auto max-w-5xl px-6 py-12 flex flex-col lg:flex-row gap-10 items-start">
                <div className="flex-1 space-y-8">
                    <div className="space-y-4">
                        <input
                            type="text"
                            placeholder="логин"
                            className="w-full rounded-xl border border-[#c3d2f1] bg-white/80 px-4 py-3 text-lg text-slate-700 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                        />
                        <input
                            type="password"
                            placeholder="пароль"
                            className="w-full rounded-xl border border-[#c3d2f1] bg-white/80 px-4 py-3 text-lg text-slate-700 placeholder:text-slate-400 shadow-sm focus:border-[#4c87ff] focus:outline-none focus:ring-2 focus:ring-[#4c87ff]/30"
                        />
                    </div>

                    <div className="flex flex-col gap-4">
                        <Button className="bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800 text-2xl font-medium px-8 py-3 rounded-2xl shadow">
                            Вход
                        </Button>
                        <Button className="bg-[#a9c2ff] hover:bg-[#8fb0ff] text-slate-800 text-2xl font-medium px-8 py-3 rounded-2xl shadow">
                            Зарегистрироваться
                        </Button>
                    </div>
                </div>

                <div className="flex-1 flex justify-center">
                    <Image
                        src="/login-hero.png"
                        alt="Иллюстрация для входа"
                        width={360}
                        height={320}
                        className="max-w-full h-auto"
                        priority
                    />
                </div>
            </section>
        </main>
    );
}
